"""Frozen-plan admission and process-group failure controls; no study inputs."""
import copy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

from scripts import depth_pair_mask as pairs
from scripts import depth_pipeline as pipeline


class DepthPipelineTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.caps = {"cpus": 1, "wall_seconds": 4, "rss_bytes": 64 * 1024 ** 2,
                     "address_space_bytes": 512 * 1024 ** 2, "output_bytes": 4 * 1024 ** 2,
                     "reserve_bytes": 1}

    def supervise(self, script, caps=None):
        out = self.root / "supervised"
        out.mkdir()
        return pipeline.supervise([sys.executable, "-c", script, str(out)], out, caps or self.caps)

    def request(self):
        for name in ("fastp", "hisat2", "hisat2-align-s"):
            path = self.root / name
            path.write_text("fake tool for preflight failure controls\n")
            path.chmod(0o755)
        manifest = {"schema": "ela-depth-inputs-v1", "library": "synthetic_only"}
        for mate in (1, 2):
            path = self.root / f"r{mate}.fq"
            path.write_text(f"@only/{mate}\nACGT\n+\nIIII\n")
            manifest[f"read{mate}"] = pipeline.binding(path)
        inputs = self.root / "inputs.json"
        pipeline.save(inputs, manifest)
        shards = []
        for i in range(1, 9):
            path = self.root / f"index.{i}.ht2"
            path.write_bytes(b"not a real index; preflight control only")
            shards.append(pipeline.binding(path))
        baseline = {"counts": {"STMN2": {"canonical": 0, "cryptic": 0},
                               "UNC13A": {"canonical": 0, "cryptic_left": 0, "cryptic_right": 0}},
                    "qc": {"sam_records": 0, "alignment_groups": 0, "eligible_groups": 0,
                           "marked_duplicate_records": 0, "rejected_groups": 0}}
        data = {"schema": "ela-depth-request-v1", "mode": "synthetic", "inputs": str(inputs),
                "fastp": str(self.root / "fastp"), "hisat2": str(self.root / "hisat2"),
                "index_prefix": str(self.root / "index"), "index_files": shards,
                "run_root": str(self.root / "run"), "expected_baseline": baseline,
                "limits": copy.deepcopy(self.caps)}
        path = self.root / "request.json"
        pipeline.save(path, data)
        return path, data

    def test_limit_types_and_maxima(self):
        for field, value in (("cpus", True), ("cpus", 3), ("wall_seconds", 0), ("output_bytes", 101 * pipeline.GIB)):
            with self.subTest(field=field):
                caps = dict(self.caps, **{field: value})
                with self.assertRaises(ValueError):
                    pipeline.limits_valid(caps)

    def test_success_and_affinity(self):
        result = self.supervise("import os; print(sorted(os.sched_getaffinity(0)))")
        self.assertEqual(result["status"], "completed")
        self.assertIsNone(result["cleanup_error"])
        self.assertEqual(len(result["cpu_affinity"]), 1)

    def test_worker_failure_is_not_completion(self):
        result = self.supervise("raise SystemExit(7)")
        self.assertEqual(result["status"], "failed")
        self.assertIn("Worker failed", result["error"])

    def test_wall_limit_kills_worker_and_child(self):
        result = self.supervise("import subprocess,sys,time; subprocess.Popen([sys.executable,'-c','import time; time.sleep(20)']); time.sleep(20)", dict(self.caps, wall_seconds=1))
        self.assertEqual(result["status"], "failed")
        self.assertIn("Wall-time", result["error"])
        self.assertIsNone(result["cleanup_error"])
        self.assertLess(result["wall_seconds"], 6)

    def test_leftover_child_blocks_success(self):
        result = self.supervise("import subprocess,sys; subprocess.Popen([sys.executable,'-c','import time; time.sleep(20)'])")
        self.assertEqual(result["status"], "failed")
        self.assertIn("descendants", result["error"])
        self.assertIsNone(result["cleanup_error"])

    def test_disk_guard(self):
        result = self.supervise("from pathlib import Path; import sys,time; (Path(sys.argv[1])/'large').write_bytes(b'x'*2000000); time.sleep(20)", dict(self.caps, output_bytes=1000000))
        self.assertEqual(result["status"], "failed")
        self.assertIn("root size", result["error"])
        self.assertIsNone(result["cleanup_error"])

    def test_rss_guard(self):
        result = self.supervise("import time; data=bytearray(100*1024*1024); time.sleep(20)")
        self.assertEqual(result["status"], "failed")
        self.assertIn("RSS", result["error"])
        self.assertIsNone(result["cleanup_error"])

    def test_prepare_freezes_but_does_not_run_tools(self):
        path, data = self.request()
        output = self.root / "plan.json"
        prepared = pipeline.prepare(path, output)
        self.assertEqual(prepared["status"], "prepared_not_executed")
        self.assertFalse(prepared["large_inputs_verified"])
        self.assertFalse(Path(data["run_root"]).exists())
        plan = json.loads(output.read_text())
        self.assertEqual(plan["seeds"], [101, 102, 103, 104, 105])
        self.assertEqual(len(plan["tools"]), 3)
        with self.assertRaises(FileExistsError):
            pipeline.prepare(path, output)

    def test_partial_index_and_missing_baseline_qc_block_preparation(self):
        path, data = self.request()
        broken = copy.deepcopy(data)
        broken["index_files"].pop()
        pipeline.save(path, broken)
        with self.assertRaisesRegex(ValueError, "eight"):
            pipeline.prepare(path, self.root / "plan.json")
        data["expected_baseline"]["qc"].pop("sam_records")
        pipeline.save(path, data)
        with self.assertRaisesRegex(ValueError, "QC"):
            pipeline.prepare(path, self.root / "plan.json")

    def test_code_or_input_changes_stop_before_pipeline(self):
        path, data = self.request()
        plan_path = self.root / "plan.json"
        prepared = pipeline.prepare(path, plan_path)
        raw = self.root / "r1.fq"
        raw.write_text(raw.read_text().replace("ACGT", "TGCA"))
        result = pipeline.execute(plan_path, prepared["plan_sha256"])
        self.assertEqual(result["status"], "failed")
        out = Path(data["run_root"])
        self.assertIn("File identity changed", (out / "worker.log").read_text())
        self.assertFalse((out / "full").exists())
        self.assertFalse((out / "result.json").exists())
        with self.assertRaises(FileExistsError):
            pipeline.execute(plan_path, prepared["plan_sha256"])

    def test_wrong_plan_digest_does_not_claim(self):
        path, data = self.request()
        plan_path = self.root / "plan.json"
        pipeline.prepare(path, plan_path)
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            pipeline.execute(plan_path, "0" * 64)
        self.assertFalse(Path(str(plan_path) + ".claimed").exists())
        self.assertFalse(Path(data["run_root"]).exists())

    def test_internal_worker_refuses_unsupervised_call(self):
        path, data = self.request()
        plan_path = self.root / "plan.json"
        prepared = pipeline.prepare(path, plan_path)
        with self.assertRaisesRegex(ValueError, "Internal worker"):
            pipeline.worker(plan_path, prepared["plan_sha256"])

    def test_historical_baseline_includes_all_qc_fields(self):
        result = pipeline.historical_baseline("A1")
        self.assertEqual(result["qc"]["sam_records"], 113874844)
        self.assertEqual(result["qc"]["eligible_groups"], 49343358)
        self.assertEqual(result["counts"]["STMN2"]["canonical"], 8029)
        with self.assertRaisesRegex(ValueError, "fixed"):
            pipeline.historical_baseline("A2")


if __name__ == "__main__":
    unittest.main()
