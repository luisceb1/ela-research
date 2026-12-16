import json
import os
import signal
import subprocess
import sys
import time
from functools import partial
from pathlib import Path

import cloud
import diagnostics
import package
import worker
from profiles import Profile, verify_stage


STATUS = []  # whitelisted public-safe lines; written to safe-status.txt by main()


def workload(ssh, out, *, profile, rows, recipient):
    try:
        execute(ssh, out, profile, rows, recipient)
    finally:
        # Only bounded worker logs, never the controller environment or credentials.
        cmd = "cd /root/pilot || exit 1; for f in install.log log index/Log.out Log.out align.Log.out align.Log.progress.out; do if test -f $f; then echo $f; tail -c 32768 $f; fi; done; echo ==safe; grep -aE '^(STAGE |CANARY |FAILURE |Download mate)' log | tail -n 60; df -h /; free -m"
        try:
            result = subprocess.run(
                ssh + [cmd], capture_output=True, timeout=15, check=True
            )
            (out / "worker.log").write_bytes(result.stdout)
            # Parse only the dedicated section: the log tails above may repeat its lines.
            STATUS.extend(diagnostics.safe_lines(result.stdout.rsplit(b"==safe", 1)[-1]))
        except (OSError, subprocess.SubprocessError):
            (out / "unavailable.txt").write_text("Remote log unavailable")
            STATUS.append("CONTROLLER LogUnavailable")


def execute(ssh, out, profile, rows, recipient):
    def call(cmd, **kw):
        return subprocess.run(
            ssh + [cmd], check=True, timeout=kw.pop("timeout", 180), **kw
        )

    call("cloud-init status --wait >/dev/null && mkdir /root/pilot")

    command = f"cd /root/pilot || exit 1; nohup timeout 13800 python3 -u worker.py {profile.command} >log 2>&1 </dev/null & sleep 2"
    names = ["worker.py", "profiles.py", "pilot.csv"]
    if profile.paired:
        names.append("paired.py")
    if profile.staged:
        names.append("sra_stage.py")
        if profile.remote:
            names.append("archive.py")
        call(
            "export DEBIAN_FRONTEND=noninteractive; apt-get -o Acquire::Retries=3 update -qq && apt-get -o Acquire::Retries=3 install -y --no-install-recommends sra-toolkit > /root/pilot/install.log && command -v fastq-dump",
            timeout=480,
        )

    for name in names:
        call("cat > /root/pilot/" + name, input=Path(name).read_bytes())
    if not profile.staged or profile.remote:
        call(command, capture_output=True)
    else:
        transfer(call, rows, command)
    for row in rows:
        k = row["run_accession"]
        while True:
            for attempt in range(3):
                try:
                    state = call(
                        "cd /root/pilot && if test -f "
                        + k
                        + "/summary.json; then echo ready; elif pgrep -f '^python3 -u worker[.]py (four|three|three-sra|cohort-sra|expand|paired|paired-remote)$' >/dev/null; then echo busy; else tail -10 log; echo failed; fi",
                        capture_output=True,
                        text=True,
                    ).stdout.strip()
                    break
                except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                    if attempt == 2:
                        raise
                    time.sleep(5)
            if state == "ready":
                break
            if state != "busy":
                raise RuntimeError("Worker stopped")
            time.sleep(30)
        dest = out / k
        dest.mkdir()
        for f in ["summary.json", "SJ.out.tab.gz", "Log.final.out"]:
            with open(dest / f, "wb") as stream:
                call("cat /root/pilot/" + k + "/" + f, stdout=stream)
        meta = json.loads((dest / "summary.json").read_text())

        if (
            meta["run"] != k
            or meta["pairs"] != int(row["read_count"])
            or meta["sha256"] != worker.digest(dest / "SJ.out.tab.gz")
        ):
            raise ValueError("Mismatched worker result")
        package.save(out, recipient)
        Path("sealed.bin").replace("checkpoint.bin")


def transfer(call, rows, command):
    for i, row in enumerate(rows):
        k = row["run_accession"]
        f = k + ".sra"
        for attempt in range(2):
            try:
                with open(f, "rb") as src:
                    call(
                        "cat > /root/pilot/"
                        + f
                        + ".part && mv /root/pilot/"
                        + f
                        + ".part /root/pilot/"
                        + f,
                        stdin=src,
                        timeout=900,
                    )
                break
            except subprocess.SubprocessError:
                if attempt:
                    raise
        if i == 0:
            call(command, capture_output=True)


def write_status(path="safe-status.txt"):
    """Write only whitelisted stage and error-class lines; safe to print publicly."""
    lines = diagnostics.safe_lines("\n".join(STATUS))
    Path(path).write_text("\n".join(lines) + ("\n" if lines else ""))


def main():
    os.chdir(Path(__file__).resolve().parent)
    os.umask(0o077)
    name = "ela-four-" + os.environ["GITHUB_RUN_ID"] + "-1"
    if not cloud.NAME.fullmatch(name):
        raise ValueError("Invalid run")
    api = cloud.Cloud(os.environ.pop("HCLOUD_TOKEN"))
    if sys.argv[1] == "cleanup":
        cloud.cleanup(api, name=name)
        return
    if sys.argv[1] == "expire":
        # Safety net for the scheduled sweep: any pilot resource past its lease label.
        cloud.cleanup(api, name=None)
        return

    if len(sys.argv) != 2 or os.environ["GITHUB_RUN_ATTEMPT"] != "1":
        raise ValueError("Manual first attempt only")
    profile = {"run": Profile.FOUR, "three": Profile.THREE, "expand": Profile.EXPANSION, "paired": Profile.PAIRED,
        "paired-remote": Profile.PAIRED_REMOTE, "three-sra": Profile.THREE_SRA,
        "cohort-sra": Profile.COHORT_SRA,
    }[sys.argv[1]]
    recipient = package.X25519PublicKey.from_public_bytes(
        bytes.fromhex(os.environ.pop("RECIPIENT"))
    )
    package.seal(b"check", recipient)
    if profile is Profile.THREE:
        from profiles import THREE_MANIFEST_SHA256, THREE_MAX_FASTQ_BYTES

        package.prepare(os.environ.pop("PRIVATE_MANIFEST"), 3, THREE_MANIFEST_SHA256,
                        THREE_MAX_FASTQ_BYTES)
    elif profile is Profile.FOUR:
        package.prepare(os.environ.pop("PRIVATE_MANIFEST"))
    elif profile is Profile.THREE_SRA:
        from profiles import prepare_three_sra

        prepare_three_sra()
    elif profile is Profile.COHORT_SRA:
        from profiles import COHORT_SRA_MANIFEST_SHA256, prepare_cohort_sra

        prepare_cohort_sra(
            os.environ.pop("PRIVATE_MANIFEST"),
            COHORT_SRA_MANIFEST_SHA256 or os.environ.pop("COHORT_MANIFEST_SHA256"),
        )
    elif profile.remote:
        import paired
        from profiles import PAIRED_MANIFEST_SHA256

        manifest = os.environ.pop("PRIVATE_MANIFEST")
        paired.prepare(
            "\n".join(" ".join(x.split()) for x in manifest.strip().splitlines()),
            PAIRED_MANIFEST_SHA256,
            check_disk=False,  # the host, not this controller, holds the archives
        )
    rows = profile.rows()
    out = Path("output")
    if profile.staged and not profile.remote:
        verify_stage(rows)
    else:
        out.mkdir()
    callback = partial(workload, profile=profile, rows=rows, recipient=recipient)

    def stop(*args):
        signal.alarm(0)
        raise TimeoutError("Pilot interrupted")

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGALRM, stop)
    signal.alarm(profile.seconds)
    try:
        cloud.run(api, name, out, callback, lease_seconds=profile.seconds)
    except BaseException as exc:
        STATUS.append("CONTROLLER " + type(exc).__name__)
        raise
    finally:
        signal.alarm(0)
        write_status()
        package.save(out, recipient)


if __name__ == "__main__":
    main()
