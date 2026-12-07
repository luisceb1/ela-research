"""Supervise one fixed technical pilot lease; reuse the independently verified lifecycle."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import time
import emtab15433_last_budget as budget
from emtab15433_last_stage import RUNS, verify

import smoke
import emtab15433_complete_contract as contract

ROOT = contract.ROOT


def workload(ssh, output, row, stage, receipts):
    start=time.monotonic()
    upload_deadline=start+20*60
    subprocess.run(ssh+['mkdir -p /root/ela-replay/staged'],check=True,timeout=30)
    for mate in row['mates']:
        name=f"{row['run']}_{mate['mate']}.fastq.gz"
        remaining=upload_deadline-time.monotonic()
        if remaining<=0: raise TimeoutError('Staged upload exceeded shared 20-minute limit')
        with (stage/name).open('rb') as f:
            subprocess.run(ssh+['cat > '+shlex.quote('/root/ela-replay/staged/'+name)],stdin=f,check=True,timeout=remaining)
    print('Both staged mates transferred to disposable host',flush=True)
    commit = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    source = subprocess.check_output(["git", "-C", str(ROOT), "archive", commit])
    subprocess.run(ssh + ["mkdir -p /root/ela-replay/code && tar -xf - -C /root/ela-replay/code"],
                   input=source, check=True, timeout=90)
    command = (
        "cloud-init status --wait >/dev/null && "
        "apt-get update -qq && DEBIAN_FRONTEND=noninteractive "
        "apt-get install -y -qq --no-install-recommends build-essential curl fastp python3-venv && "
        "python3 -m venv /root/ela-replay/venv && "
        "/root/ela-replay/venv/bin/pip install --disable-pip-version-check 'pysam==0.23.3' && "
        "ELA_PILOT_COMMIT=" + shlex.quote(commit) + " /root/ela-replay/venv/bin/python "
        "/root/ela-replay/code/infrastructure/hetzner/emtab15433_staged_remote.py "
        + shlex.quote(row["run"])
    )
    status = 1
    log_path=output/"execution.log"
    try:
        with log_path.open("wb") as log:
            remaining=int(138*60-(time.monotonic()-start))
            if remaining<=0: raise TimeoutError("Workload deadline exceeded before compute")
            result=subprocess.run(ssh + ["timeout --kill-after=30s "+str(remaining)+"s bash -lc " + shlex.quote(command)],
                                  stdout=log,stderr=subprocess.STDOUT,timeout=remaining+120)
            status=result.returncode
    finally:
        run_id=row["run"]
        for relative in ("tools.json","plan.json","input-receipts.json","result.json","timing.json","build.log",
                         f"{run_id}/fastp.json",f"{run_id}/fastp.log",f"{run_id}/hisat2.log",f"{run_id}/hisat2-summary.txt"):
            try:
                result=subprocess.run(ssh + ["f=/root/ela-replay/report/" + relative +
                    "; test -f \"$f\" && test $(wc -c < \"$f\") -le 5000000 && cat \"$f\""],
                    capture_output=True,timeout=15)
                if result.returncode==0:
                    (output/Path(relative).name).write_bytes(result.stdout)
            except (subprocess.TimeoutExpired, OSError):
                print("Result retrieval failed: "+relative,flush=True)
        if log_path.exists() and log_path.stat().st_size>5_000_000:
            with log_path.open("rb") as f:
                f.seek(-1_000_000,2);tail=f.read()
            log_path.write_bytes(b"[truncated execution log tail]\n"+tail)
    if status!=0 or not (output/"result.json").is_file():
        raise RuntimeError("Remote pilot failed or result missing")
    required=("result.json","timing.json","tools.json","plan.json","input-receipts.json",
              "fastp.json","hisat2-summary.txt")
    if not all((output/name).is_file() for name in required):
        raise RuntimeError("Technical evidence incomplete")
    contract.validate_result(json.loads((output/"result.json").read_text()),row)
    plan=json.loads((output/"plan.json").read_text())
    remote_receipts=json.loads((output/"input-receipts.json").read_text())
    if plan["commit"]!=commit or plan["manifest_sha256"]!=contract.manifest_sha():
        raise RuntimeError("Provenance mismatch")
    if len(remote_receipts)!=2 or any(r["md5"]!=m["md5"] or r["bytes"]!=m["bytes"] or r["sha256"]!=m["sha256"] for r,m in zip(remote_receipts,receipts)):
        raise RuntimeError("Input evidence mismatch")


def main():
    if len(sys.argv)!=6 or not smoke.NAME.fullmatch(sys.argv[1]):
        raise ValueError("Exact run name, library, and output directory required")
    if sys.argv[2] not in RUNS: raise ValueError('Outside final two roster')
    row=contract.select(sys.argv[2])
    output=Path(sys.argv[3]);output.mkdir(exist_ok=False)
    stage=Path(sys.argv[5])
    evidence=json.loads((stage/"stage.json").read_text())
    if evidence["run"]!=row["run"] or evidence["manifest_sha256"]!=contract.manifest_sha() or len(evidence["mates"])!=2:
        raise ValueError("Staging provenance mismatch")
    for mate,receipt in zip(row["mates"],evidence["mates"]):
        path=stage/f"{row['run']}_{mate['mate']}.fastq.gz"
        if receipt!={**mate,**verify(path,mate)}: raise ValueError("Staging receipt mismatch")
    (output/"stage.json").write_text(json.dumps(evidence,indent=2)+"\n")
    cloud=smoke.Cloud(os.environ.get("HCLOUD_TOKEN"))
    rate=contract.combined_rate(cloud)
    (output/"price.json").write_text(json.dumps(rate,indent=2)+"\n")
    print("Verified combined hourly price: EUR "+rate["combined_rate_gross"],flush=True)
    prior=sys.argv[4]
    budget.admit(prior,rate['combined_rate_gross'])
    start=time.monotonic()
    smoke.run(cloud,sys.argv[1],output,workload=lambda ssh,out:workload(ssh,out,row,stage,evidence['mates']),
              lease_seconds=contract.LEASE_SECONDS)
    ledger=budget.charge(prior,rate['combined_rate_gross'],time.monotonic()-start)
    (output/'budget.json').write_text(json.dumps(ledger,indent=2)+'\n')
    print('Cumulative conservative nominal EUR '+ledger['cumulative_estimate_eur'],flush=True)
    with open(os.environ['GITHUB_OUTPUT'],'a') as f:
        f.write('spent='+ledger['cumulative_estimate_eur']+'\n')


if __name__=="__main__":
    main()
