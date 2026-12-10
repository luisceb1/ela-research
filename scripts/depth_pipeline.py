"""Offline fastp/HISAT2 depth pilot with a frozen plan and Linux supervision."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import depth_pair_mask as pairs
GIB = 1024 ** 3
MAXIMUM = {"cpus": 2, "wall_seconds": 172800, "rss_bytes": 6 * GIB,
           "address_space_bytes": 8 * GIB, "output_bytes": 100 * GIB}
CODE = ["scripts/depth_pipeline.py", "scripts/depth_pair_mask.py",
        "infrastructure/hetzner/emtab15433_counter.py", "scripts/run_gse252892_local.py",
        "scripts/stmn2_paired_control_counts.py", "scripts/prepare_gse252892_local.py",
        *["scripts/gse252892_" + name + ".py" for name in (
            "range_transport", "retained_blocks", "after_sampler", "after_interop", "drvfs", "after_interrupt")],
        "research/references/unc13a_targets_sealed.json", "research/references/stmn2_targets_sealed.json"]


def save(path, data):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n")
    os.replace(temporary, path)


def limits_valid(caps):
    if set(caps) != set(MAXIMUM) | {"reserve_bytes"}:
        raise ValueError("Every resource limit and free-space reserve is required")
    for key, value in caps.items():
        if type(value) is not int or value <= 0 or value > MAXIMUM.get(key, 1024 * GIB):
            raise ValueError("Invalid or excessive resource limit: " + key)
    if caps["address_space_bytes"] < caps["rss_bytes"]:
        raise ValueError("Address-space limit must not be smaller than RSS guard")
    if len(os.sched_getaffinity(0)) < caps["cpus"]:
        raise ValueError("Insufficient available CPU affinity")


def binding(path):
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError("A regular local file is required")
    return {"path": str(path), "bytes": path.stat().st_size, "sha256": pairs.sha256(path)}


def check_binding(info, md5=None):
    path = Path(info["path"])
    if not path.is_file() or path.stat().st_size != info["bytes"] or pairs.sha256(path) != info["sha256"]:
        raise ValueError("File identity changed: " + str(path))
    if md5:
        with path.open("rb") as handle:
            if hashlib.file_digest(handle, "md5").hexdigest() != md5:
                raise ValueError("Public-source MD5 mismatch")


def historical_baseline(label):
    if label not in {"A1", "C1"}:
        raise ValueError("Only the two fixed pilot libraries are eligible")
    path = ROOT / "reports/emtab15433-metadata-intake-20261126/final_matrix.csv"
    with path.open() as handle:
        row = next(item for item in csv.DictReader(handle) if item["label"] == label)
    return {"counts": {gene: {event: int(row[gene + "_" + event]) for event in events}
                       for gene, events in {"UNC13A": ("canonical", "cryptic_left", "cryptic_right"),
                                            "STMN2": ("canonical", "cryptic")}.items()},
            "qc": {key: int(row[key]) for key in ("sam_records", "alignment_groups", "eligible_groups", "marked_duplicate_records", "rejected_groups")}}


def prepare(request_path, plan_path):
    """Freeze small descriptors/tools/code; large input checks run under supervision."""
    request_path = Path(request_path).resolve(strict=True)
    request = json.loads(request_path.read_text())
    if request.get("schema") != "ela-depth-request-v1" or request.get("mode") not in {"synthetic", "emtab15433"}:
        raise ValueError("Unexpected request schema/mode")
    limits_valid(request["limits"])
    for key in ("inputs", "fastp", "hisat2", "index_prefix"):
        request[key] = str(Path(request[key]).resolve())
    run_root = Path(request["run_root"])
    if not run_root.is_absolute() or run_root.exists() or run_root.is_symlink():
        raise ValueError("A new absolute run root is required")
    run_root = run_root.resolve()
    request["run_root"] = str(run_root)
    if ROOT == run_root or ROOT in run_root.parents or run_root in ROOT.parents:
        raise ValueError("Run root must be separate from the code checkout")
    if not run_root.parent.is_dir():
        raise ValueError("Run-root parent must already exist")
    if shutil.disk_usage(run_root.parent).free < request["limits"]["reserve_bytes"]:
        raise ValueError("Free-space reserve not available")
    inputs = json.loads(Path(request["inputs"]).read_text())
    if any(not Path(inputs[key]["path"]).is_absolute() for key in ("read1", "read2")):
        raise ValueError("Raw input paths must be absolute")
    pairs.validate_inputs(inputs)
    expected = request["expected_baseline"]
    counts = expected.get("counts", {})
    if set(counts) != {"STMN2", "UNC13A"} or set(counts["STMN2"]) != {"canonical", "cryptic"} or set(counts["UNC13A"]) != {"canonical", "cryptic_left", "cryptic_right"}:
        raise ValueError("All five baseline event counts are required")
    if set(expected.get("qc", {})) != {"sam_records", "alignment_groups", "eligible_groups", "marked_duplicate_records", "rejected_groups"}:
        raise ValueError("All five baseline QC fields are required")
    if any(type(value) is not int or value < 0 for value in [*expected["qc"].values(), *counts["STMN2"].values(), *counts["UNC13A"].values()]):
        raise ValueError("Baseline counts must be nonnegative integers")
    if request["mode"] == "emtab15433":
        label = inputs["library"]
        if expected != historical_baseline(label):
            raise ValueError("Pilot roster or historical baseline changed")
        source = json.loads((ROOT / "reports/emtab15433-metadata-intake-20261126/pilot_input_manifest.json").read_text())
        public = next(row for row in source["libraries"] if row["label"] == label)
        for mate, label_key in zip(public["mates"], ("read1", "read2")):
            if inputs[label_key]["bytes"] != mate["bytes"] or inputs[label_key].get("md5") != mate["md5"]:
                raise ValueError("Input differs from frozen public pilot manifest")
        frozen_index = json.loads((ROOT / "reports/hisat2-index-inspection-20261031/verified_index.json").read_text())
        index_expected = {Path(x["name"]).name: (x["bytes"], x["sha256"]) for x in frozen_index["verified_files"] if x["name"].endswith(".ht2")}
        observed = {Path(x["path"]).name: (x["bytes"], x["sha256"]) for x in request["index_files"]}
        if index_expected != observed:
            raise ValueError("Pilot reference identity differs from sealed hg38 index")
    elif inputs["library"] != "synthetic_only":
        raise ValueError("Synthetic mode requires the explicit synthetic-only label")
    prefix = Path(request["index_prefix"])
    required = {str(prefix) + f".{i}.ht2" for i in range(1, 9)}
    if {x["path"] for x in request["index_files"]} != required:
        raise ValueError("Exactly eight named index shards are required")
    for info in request["index_files"]:
        if type(info["bytes"]) is not int or info["bytes"] <= 0 or not re.fullmatch(r"[0-9a-f]{64}", info["sha256"]):
            raise ValueError("Index sizes and SHA-256 are required")
    paths = [Path(request["inputs"]), Path(plan_path), request_path,
             *[Path(inputs[k]["path"]) for k in ("read1", "read2")],
             *[Path(x["path"]) for x in request["index_files"]],
             Path(request["fastp"]), Path(request["hisat2"])]
    if any(run_root == p.resolve() or run_root in p.resolve().parents for p in paths):
        raise ValueError("Inputs, tools and descriptors must stay outside the run root")
    tool_paths = [Path(request["fastp"]), Path(request["hisat2"]),
                  Path(request["hisat2"]).parent / "hisat2-align-s"]
    plan = {"schema": "ela-depth-execution-v1", "request": request,
            "request_binding": binding(request_path), "inputs_binding": binding(request["inputs"]),
            "tools": [binding(p) for p in tool_paths], "code": [binding(ROOT / p) for p in CODE],
            "python": str(Path(sys.executable).resolve()), "seeds": [101, 102, 103, 104, 105]}
    if request["mode"] == "emtab15433":
        plan["source_bindings"] = [binding(ROOT / p) for p in (
            "reports/emtab15433-metadata-intake-20261126/pilot_input_manifest.json",
            "reports/hisat2-index-inspection-20261031/verified_index.json",
            "reports/emtab15433-metadata-intake-20261126/final_matrix.csv")]
    with Path(plan_path).open("x") as handle:
        handle.write(json.dumps(plan, indent=2) + "\n")
    return {"status": "prepared_not_executed", "plan_sha256": pairs.sha256(plan_path),
            "large_inputs_verified": False}


def group_members(group):
    found = []
    for path in Path("/proc").iterdir():
        if not path.name.isdigit():
            continue
        try:
            fields = (path / "stat").read_text().rsplit(")", 1)[1].split()
            if int(fields[2]) != group or fields[0] == "Z":
                continue
            rss = next((int(line.split()[1]) * 1024 for line in (path / "status").read_text().splitlines() if line.startswith("VmRSS:")), 0)
            found.append((int(path.name), rss))
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            continue
    return found


def stop_group(group):
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(group, sig)
        except ProcessLookupError:
            pass
        deadline = time.monotonic() + 2
        while group_members(group) and time.monotonic() < deadline:
            time.sleep(0.05)
        if not group_members(group):
            return
    if group_members(group):
        raise RuntimeError("Live process group remains after cleanup")


def supervise(command, root, caps):
    """Observe an entire process group, including the Python mask/count worker."""
    limits_valid(caps)
    root = Path(root)
    allowed = sorted(os.sched_getaffinity(0))[:caps["cpus"]]
    def restrict():
        os.sched_setaffinity(0, allowed)
        resource.setrlimit(resource.RLIMIT_AS, (caps["address_space_bytes"], caps["address_space_bytes"]))
    start = time.monotonic()
    peak_rss = peak_disk = 0
    process = None
    status, error, cleanup_error = "failed", None, None
    try:
        with (root / "worker.log").open("xb") as log:
            process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                                       start_new_session=True, preexec_fn=restrict)
            while True:
                members = group_members(process.pid)
                rss = sum(value for _, value in members)
                disk = 0
                for path in root.rglob("*"):
                    try:
                        if path.is_file():
                            disk += path.stat().st_size
                    except FileNotFoundError:
                        pass
                peak_rss, peak_disk = max(peak_rss, rss), max(peak_disk, disk)
                if time.monotonic() - start > caps["wall_seconds"]:
                    raise ValueError("Wall-time limit exceeded")
                if rss > caps["rss_bytes"]:
                    raise ValueError("Sampled process-group RSS exceeded")
                if disk > caps["output_bytes"]:
                    raise ValueError("Sampled run-root size exceeded")
                if shutil.disk_usage(root).free < caps["reserve_bytes"]:
                    raise ValueError("Free-space reserve breached")
                code = process.poll()
                if code is not None:
                    if code or group_members(process.pid):
                        raise ValueError("Worker failed or left live descendants")
                    status = "completed"
                    break
                time.sleep(0.1)
    except BaseException as exc:
        error = f"{type(exc).__name__}: {exc}"
    finally:
        if process:
            try:
                stop_group(process.pid)
                process.wait(timeout=3)
            except BaseException as exc:
                cleanup_error = str(exc)
                status = "failed"
    result = {"status": status, "error": error, "cleanup_error": cleanup_error,
              "wall_seconds": time.monotonic() - start,
              "sampled_peak_group_rss_bytes": peak_rss, "sampled_peak_root_bytes": peak_disk,
              "limits": caps, "cpu_affinity": allowed,
              "guards": "CPU affinity and per-process AS hard limits; RSS/disk/free-space sampled at 0.1s"}
    save(root / "supervision.json", result)
    return result


def pipeline(request, reads, directory):
    import pysam
    directory.mkdir()
    clean = [directory / f"trimmed_{i}.fq" for i in (1, 2)]
    fastp = [request["fastp"], "-i", str(reads[0]), "-I", str(reads[1]),
             "-o", str(clean[0]), "-O", str(clean[1]), "--detect_adapter_for_pe",
             "--dont_eval_duplication", "--thread", "2", "--json", str(directory / "fastp.json"),
             "--html", str(directory / "fastp.html")]
    align = [request["hisat2"], "-x", request["index_prefix"], "-1", str(clean[0]), "-2", str(clean[1]),
             "-S", "/dev/stdout", "--no-mixed", "--no-discordant", "--fr", "-p", "2",
             "--seed", "0", "-k", "2", "--reorder", "--no-unal", "--no-temp-splicesite",
             "--summary-file", str(directory / "hisat2-summary.txt")]
    save(directory / "commands.json", {"fastp": fastp, "hisat2": align})
    with (directory / "fastp.log").open("wb") as log:
        subprocess.run(fastp, stdout=log, stderr=subprocess.STDOUT, check=True)
    output = directory / "alignment.bam"
    with (directory / "hisat2.log").open("wb") as log:
        process = subprocess.Popen(align, stdout=subprocess.PIPE, stderr=log)
        try:
            with pysam.AlignmentFile(process.stdout, "r") as sam:
                with pysam.AlignmentFile(output, "wb", template=sam) as bam:
                    for record in sam:
                        bam.write(record)
            if process.wait() != 0:
                raise ValueError("HISAT2 failed")
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
            process.stdout.close()
    return output


def worker(plan_path, expected_sha):
    if pairs.sha256(plan_path) != expected_sha:
        raise ValueError("Plan identity changed")
    plan = json.loads(Path(plan_path).read_text())
    request = plan["request"]
    root = Path(request["run_root"])
    if os.getpgrp() != os.getpid() or os.getsid(0) != os.getpid():
        raise ValueError("Internal worker requires its supervised process session")
    if len(os.sched_getaffinity(0)) > request["limits"]["cpus"] or resource.getrlimit(resource.RLIMIT_AS)[0] != request["limits"]["address_space_bytes"]:
        raise ValueError("Internal worker resource restrictions are absent")
    temporary_root = root / "temporary"
    temporary_root.mkdir()
    os.environ["TMPDIR"] = str(temporary_root)
    tempfile.tempdir = str(temporary_root)
    for info in [plan["request_binding"], plan["inputs_binding"], *plan["tools"], *plan["code"],
                 *plan.get("source_bindings", []), *request["index_files"]]:
        check_binding(info)
    inputs = json.loads(Path(request["inputs"]).read_text())
    for label in ("read1", "read2"):
        check_binding(inputs[label], inputs[label].get("md5"))
    versions = {}
    for name, token in (("fastp", "0.23.4"), ("hisat2", "2.2.3")):
        check = subprocess.run([request[name], "--version"], capture_output=True, text=True, timeout=10, check=True)
        versions[name] = check.stdout + check.stderr
        if not re.search(r"\b" + re.escape(token) + r"\b", versions[name]):
            raise ValueError("Unexpected tool version")
    import pysam
    if pysam.__version__ != "0.23.3":
        raise ValueError("Expected PySAM 0.23.3")
    save(root / "versions.json", versions)
    sys.path.insert(0, str(ROOT))
    from infrastructure.hetzner.emtab15433_counter import count_records
    targets = {gene: json.loads((ROOT / "research/references" / f"{gene.lower()}_targets_sealed.json").read_text())["junctions"] for gene in ("UNC13A", "STMN2")}
    save(root / "progress.json", {"stage": "full_pipeline"})
    baseline_bam = pipeline(request, [inputs[k]["path"] for k in ("read1", "read2")], root / "full")
    with pysam.AlignmentFile(baseline_bam, "rb") as bam:
        for chromosome, length in (("chr8", 145138636), ("chr19", 58617616)):
            if chromosome not in bam.references or bam.get_reference_length(chromosome) != length:
                raise ValueError("Unexpected alignment reference header")
        baseline = count_records(bam.fetch(until_eof=True), targets)
    save(root / "baseline.json", baseline)
    expected = request["expected_baseline"]
    if baseline["counts"] != expected["counts"] or baseline["qc"] != expected["qc"]:
        raise ValueError("Full-depth baseline mismatch; reduced analysis blocked")
    counter_sha = pairs.sha256(ROOT / "infrastructure/hetzner/emtab15433_counter.py")
    results = []
    for seed in plan["seeds"]:
        save(root / "progress.json", {"stage": "reduced_pipeline", "seed": seed})
        directory = root / f"seed{seed}"
        directory.mkdir()
        pairs.build_mask(request["inputs"], directory / "mask", seed, "1/2")
        reduced_bam = pipeline(request, [directory / "mask" / f"selected_{i}.fastq.gz" for i in (1, 2)], directory / "reduced")
        full = pairs.count_alignment(baseline_bam, directory / "mask", "full", counter_sha)
        reduced = pairs.count_alignment(reduced_bam, directory / "mask", "reduced", counter_sha)
        save(directory / "masked-full.json", full)
        save(directory / "reduced.json", reduced)
        comparison = pairs.compare_counts(full, reduced)
        comparison["seed"] = seed
        save(directory / "comparison.json", comparison)
        results.append(comparison)
    save(root / "result.json", {"schema": "ela-depth-pipeline-result-v1", "mode": request["mode"],
                               "plan_sha256": expected_sha, "library": inputs["library"],
                               "comparisons": results, "interpretation": "Technical pipeline comparison only"})


def execute(plan_path, expected_sha):
    plan_path = Path(plan_path).resolve(strict=True)
    if pairs.sha256(plan_path) != expected_sha:
        raise ValueError("Plan SHA-256 mismatch")
    plan = json.loads(plan_path.read_text())
    if plan.get("schema") != "ela-depth-execution-v1" or plan["python"] != str(Path(sys.executable).resolve()) or plan["seeds"] != [101, 102, 103, 104, 105]:
        raise ValueError("Execution identity changed")
    request = plan["request"]
    limits_valid(request["limits"])
    if shutil.disk_usage(Path(request["run_root"]).parent).free < request["limits"]["reserve_bytes"]:
        raise ValueError("Free-space reserve not available at launch")
    with Path(str(plan_path) + ".claimed").open("x") as claim:
        claim.write(expected_sha + "\n")
    root = Path(request["run_root"])
    root.mkdir(exist_ok=False)
    save(root / "accepted-plan.json", plan)
    result = supervise([sys.executable, str(Path(__file__).resolve()), "_worker", str(plan_path), expected_sha], root, request["limits"])
    if result["status"] == "completed" and not (root / "result.json").is_file():
        result.update(status="failed", error="Missing completed result")
        save(root / "supervision.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("prepare")
    prep.add_argument("request", type=Path)
    prep.add_argument("plan", type=Path)
    run = sub.add_parser("run")
    run.add_argument("plan", type=Path)
    run.add_argument("sha256")
    internal = sub.add_parser("_worker")
    internal.add_argument("plan", type=Path)
    internal.add_argument("sha256")
    args = parser.parse_args()
    if args.command == "prepare":
        print(json.dumps(prepare(args.request, args.plan)))
    elif args.command == "run":
        result = execute(args.plan, args.sha256)
        print(json.dumps(result))
        return int(result["status"] != "completed")
    else:
        worker(args.plan, args.sha256)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
