"""Shared remote body for the E-MTAB-15433 one-library technical runs; no effect estimate.

Each emtab15433_*_remote.py entry point supplies its pinned contract module and,
optionally, its input transfer and roster check. Everything else is common.
"""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time

import emtab15433_counter as dual
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import replay_stmn2_minimal as replay
from stmn2_pilot_remote import download as pinned_download

WORK = Path("/root/ela-replay")
REPORT = WORK / "report"
INPUT = WORK / "input"


def run(args, **kw):
    return subprocess.run(args, check=True, **kw)


def prepare_reference():
    ref = replay.reference()
    idx = replay.read(ROOT / "reports/hisat2-index-inspection-20261031/verified_index.json")
    gcc = replay.read(ROOT / "reports/unc13a-minigenome-20261102/source.json")
    archive = INPUT / "hisat2-source.tar.gz"
    pinned_download(gcc["url"], archive, gcc["bytes"], gcc["sha256"])
    with tarfile.open(archive, "r:gz") as tar:
        tar.extractall(INPUT, filter="data")
    native = INPUT / f"hisat2-{gcc['source_commit']}"
    with (REPORT / "build.log").open("wb") as log:
        run(["make", "-C", str(native), "-j2", "USE_SRA=0", "hisat2-align-s"], stdout=log, stderr=subprocess.STDOUT)
    tools = {}
    for key, path, expected in (("fastp", Path("/usr/bin/fastp"), "fastp 0.23.4"),
                                ("aligner", native / "hisat2-align-s", "hisat2-align-s version 2.2.3")):
        ver = run([str(path), "--version"], capture_output=True, text=True)
        version = ver.stdout + ver.stderr
        if expected not in version:
            raise ValueError("Unexpected tool version")
        sha = replay.sha(path)
        tools[key] = {"path": str(path), "version": version, "sha256": sha,
                      "historical_build_match": sha == ref["historical_tools"][key]}
    replay.write_new(REPORT / "tools.json", tools)
    arc = INPUT / "index.tar.gz"
    pinned_download(idx["pinned_url"], arc, idx["size_bytes"], idx["archive_sha256"])
    index = INPUT / "index"
    index.mkdir()
    expected = {"hg38/" + r["name"]: r for r in ref["index_files"]}
    seen = set()
    with tarfile.open(arc, "r|gz") as tar:
        for member in tar:
            if member.name not in expected:
                continue
            r = expected[member.name]
            if member.name in seen or not member.isfile() or member.size != r["bytes"]:
                raise ValueError("Index archive member mismatch")
            dest = index / r["name"]
            with tar.extractfile(member) as src, dest.open("xb") as out:
                shutil.copyfileobj(src, out)
            if replay.sha(dest) != r["sha256"]:
                raise ValueError("Index digest mismatch")
            seen.add(member.name)
    if seen != set(expected):
        raise ValueError("Index shards missing")
    arc.unlink()
    return tools, index


def curl_transfer(url, file, size):
    run(["curl", "--fail", "--location", "--silent", "--show-error", "--connect-timeout", "20",
         "--max-time", "2400", "--max-filesize", str(size), "--output", str(file), url])


def staged_transfer(url, file, size):
    source=WORK/"staged"/file.name
    if not source.is_file(): raise ValueError("Missing staged FASTQ")
    source.replace(file)


def fetch_inputs(row, transfer=curl_transfer):
    inputs=[]
    for mate in row["mates"]:
        file=INPUT / f"{row['run']}_{mate['mate']}.fastq.gz"
        transfer(mate["url"], file, mate["bytes"])
        actual=replay.digest(file)
        if actual["bytes"] != mate["bytes"] or actual["md5"] != mate["md5"]:
            raise ValueError("Input identity mismatch")
        inputs.append({**mate, **actual, "path": str(file), "gsm": row["run"]})
    replay.write_new(REPORT/"input-receipts.json", inputs)
    return inputs


def measure(contract, plan, row, targets):
    import pysam
    run_id=row["run"]
    d=REPORT/run_id
    d.mkdir()
    cmd=plan["commands"][run_id]
    with (d/"fastp.log").open("xb") as log:
        run(cmd["fastp"], stdout=log, stderr=subprocess.STDOUT)
    if not all(Path(p).is_file() and Path(p).stat().st_size for p in cmd["plain_files"]):
        raise ValueError("Missing preprocessing outputs")
    replay.free_check(WORK)
    with (d/"hisat2.log").open("xb") as log:
        process=subprocess.Popen(cmd["align"], stdout=subprocess.PIPE, stderr=log)
        try:
            with pysam.AlignmentFile(process.stdout, "r") as sam:
                if sam.get_reference_length("chr19") != 58617616 or sam.get_reference_length("chr8") != 145138636:
                    raise ValueError("chr19 header mismatch")
                result=dual.count_records(sam, targets)
            if process.wait()!=0:
                raise ValueError("Alignment failed")
        finally:
            process.stdout.close()
            if process.poll() is None:
                process.terminate()
                try: process.wait(timeout=2)
                except subprocess.TimeoutExpired: process.kill(); process.wait()
    for key in ("sam_records","alignment_groups","eligible_groups","marked_duplicate_records","rejected_groups"):
        result["qc"].setdefault(key,0)
    result.update(run=run_id,label=row["label"],condition=row["condition"],
                  complete=True,scope="technical coverability only; not biological replication")
    replay.write_new(REPORT/"result.json",result)
    for p in cmd["plain_files"]:Path(p).unlink()
    return contract.validate_result(result,row)


def main(contract, transfer=curl_transfer, roster=None):
    if len(sys.argv)!=2:
        raise ValueError("Exact run required")
    if roster is not None and sys.argv[1] not in roster: raise ValueError("Outside staged roster")
    row=contract.select(sys.argv[1])
    start=time.monotonic()
    REPORT.mkdir(); INPUT.mkdir()
    replay.free_check(WORK, admission=True)
    if sys.version_info[:2]!=(3,12):
        raise ValueError("Python version mismatch")
    import pysam
    if pysam.__version__!="0.23.3":
        raise ValueError("PySAM version mismatch")
    targets={}; reference_hashes={}
    for gene,chrom,strand in (("UNC13A","chr19","-"),("STMN2","chr8","+")):
        target_file=ROOT/f"research/references/{gene.lower()}_targets_sealed.json"
        target=replay.read(target_file)
        if (target["assembly"],target["chromosome"],target["strand"])!=("GRCh38/hg38",chrom,strand) or set(target["junctions"])!=contract.EVENTS[gene]:
            raise ValueError("Unexpected reference contract")
        targets[gene]=target["junctions"]; reference_hashes[gene]=replay.sha(target_file)
    tools,index=prepare_reference()
    inputs=fetch_inputs(row, transfer)
    plan={"run_root":str(REPORT),"index_dir":str(index),"inputs":inputs,"tools":tools,
          "run":row["run"],"label":row["label"],"commit":os.environ["ELA_PILOT_COMMIT"],
          "manifest_sha256":contract.manifest_sha(),"reference_sha256":reference_hashes,
          "counter_sha256":{p:replay.sha(ROOT/p) for p in ("scripts/run_gse252892_local.py","scripts/stmn2_paired_control_counts.py","infrastructure/hetzner/emtab15433_counter.py")}}
    plan["commands"]={row["run"]:replay.commands(plan,row["run"])}
    replay.write_new(REPORT/"plan.json",plan)
    replay.limits()
    result=measure(contract,plan,row,targets)
    replay.write_new(REPORT/"timing.json",{"total_seconds":time.monotonic()-start})
    print("TECHNICAL_RESULT_VALID",flush=True)

