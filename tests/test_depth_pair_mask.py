"""Synthetic pair-integrity and unchanged-counter integration controls."""
from fractions import Fraction
import copy
import gzip
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest

import pysam
from scripts import depth_pair_mask as mask

ROOT = Path(__file__).resolve().parents[1]


class PairMaskTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def fixture(self, names=None, gzip_input=True, change=None):
        names = names if names is not None else [f"read{i}" for i in range(120)]
        manifest = {"schema": "ela-depth-inputs-v1", "library": "synthetic_only"}
        for mate in (1, 2):
            data = b"".join(f"@{name}/{mate}\nACGT\n+\nIIII\n".encode() for name in names)
            if change:
                data = change(mate, data)
            path = self.root / f"r{mate}.fq"
            path.write_bytes(gzip.compress(data, mtime=0) if gzip_input else data)
            manifest[f"read{mate}"] = {"path": str(path), "bytes": path.stat().st_size, "sha256": mask.sha256(path)}
        path = self.root / "inputs.json"
        path.write_text(json.dumps(manifest))
        return path

    def build(self, manifest=None, name="bundle", fraction=Fraction(1, 2), seed=101):
        return mask.build_mask(manifest or self.fixture(), self.root / name, seed, fraction)

    def names(self, bundle="bundle"):
        with sqlite3.connect(self.root / bundle / "mask.sqlite") as connection:
            return {name for name, kept in connection.execute("SELECT name,kept FROM pairs") if kept}

    def test_hash_golden_vector_and_boundaries(self):
        # Independently recorded SHA-256 vector: ddba5dbb...9447b3 (> midpoint).
        self.assertFalse(mask.selected("read0", 101, Fraction(1, 2)))
        self.assertFalse(mask.selected("read0", 101, 0))
        self.assertTrue(mask.selected("read0", 101, 1))
        with self.assertRaises(ValueError):
            mask.selected("read0", 101, Fraction(3, 2))
        with self.assertRaises(ValueError):
            mask.selected("read0", -1, Fraction(1, 2))

    def test_plain_and_gzip_keep_same_pair_names(self):
        first = self.build()
        original_names = self.names()
        second = self.build(self.fixture(gzip_input=False), "plain")
        self.assertEqual(original_names, self.names("plain"))
        self.assertEqual(first["selected_name_stream_sha256"], second["selected_name_stream_sha256"])

    def test_reproducibility_and_exact_mates_order_and_qualities(self):
        manifest = self.fixture()
        first = self.build(manifest)
        second = self.build(manifest, "again")
        self.assertEqual(first, second)
        kept = self.names()
        self.assertGreater(len(kept), 0)
        self.assertLess(len(kept), first["input_pairs"])
        for mate in (1, 2):
            expected = b"".join(f"@read{i}/{mate}\nACGT\n+\nIIII\n".encode() for i in range(120) if f"read{i}" in kept)
            self.assertEqual(expected, gzip.decompress((self.root / "bundle" / f"selected_{mate}.fastq.gz").read_bytes()))
        self.assertEqual(first, mask.verify_bundle(self.root / "bundle"))

    def test_fraction_subsets_and_seed_changes(self):
        names = [f"name{i}" for i in range(100)]
        lower = {n for n in names if mask.selected(n, 101, Fraction(1, 4))}
        upper = {n for n in names if mask.selected(n, 101, Fraction(1, 2))}
        self.assertLessEqual(lower, upper)
        other_seed = {n for n in names if mask.selected(n, 102, Fraction(1, 2))}
        self.assertNotEqual(upper, other_seed)

    def test_header_conventions_and_wrong_mate(self):
        self.assertEqual(mask.pair_key(b"@name 1:N:0:ACGT\n", 1), "name")
        self.assertEqual(mask.pair_key(b"@name/2\r\n", 2), "name")
        self.assertEqual(mask.pair_key(b"@name\n", 1), "name")
        for header in (b"@name/2\n", b"@name 2:N:0:A\n", b"@\n", b"name\n"):
            with self.assertRaises(ValueError):
                mask.pair_key(header, 1)

    def assert_rejected_fixture(self, manifest, message):
        with self.assertRaisesRegex(ValueError, message):
            self.build(manifest)
        self.assertFalse((self.root / "bundle").exists())

    def test_desynchronized_mates_leave_no_bundle(self):
        self.assert_rejected_fixture(self.fixture(change=lambda m, b: b.replace(b"read1/2", b"other/2") if m == 2 else b), "desynchronized")

    def test_missing_mate_record_leaves_no_bundle(self):
        self.assert_rejected_fixture(self.fixture(change=lambda m, b: b.split(b"@read119/2")[0] if m == 2 else b), "desynchronized")

    def test_duplicate_normalized_identifiers(self):
        self.assert_rejected_fixture(self.fixture(names=["same", "same"]), "Duplicate")

    def test_bad_quality_and_truncation(self):
        for replacement, message in ((b"III\n", "length"), (b"II I\n", "quality"), (b"", "Truncated")):
            with self.subTest(replacement=replacement):
                manifest = self.fixture(names=["only"], change=lambda m, b: b.replace(b"IIII\n", replacement) if m == 2 else b)
                self.assert_rejected_fixture(manifest, message)

    def test_plus_identifier_and_sequence_alphabet(self):
        for changed, message in ((b"+different\n", "plus identifier"), (b"!\n", "plus line")):
            with self.subTest(changed=changed):
                manifest = self.fixture(change=lambda m, b: b.replace(b"+\n", changed))
                self.assert_rejected_fixture(manifest, message)
        self.assert_rejected_fixture(self.fixture(change=lambda m, b: b.replace(b"ACGT", b"ACGX")), "alphabet")

    def test_empty_inputs_rejected(self):
        self.assert_rejected_fixture(self.fixture(names=[]), "Empty")

    def test_truncated_gzip_rejected(self):
        manifest_path = self.fixture()
        data = json.loads(manifest_path.read_text())
        path = Path(data["read2"]["path"])
        path.write_bytes(path.read_bytes()[:-6])
        data["read2"].update(bytes=path.stat().st_size, sha256=mask.sha256(path))
        manifest_path.write_text(json.dumps(data))
        with self.assertRaises((EOFError, OSError)):
            self.build(manifest_path)
        self.assertFalse((self.root / "bundle").exists())

    def test_hash_mismatch_cleans_new_output(self):
        path = self.fixture()
        data = json.loads(path.read_text())
        data["read2"]["sha256"] = "0" * 64
        path.write_text(json.dumps(data))
        self.assert_rejected_fixture(path, "SHA-256")

    def test_size_mismatch_and_samefile_rejected(self):
        path = self.fixture()
        data = json.loads(path.read_text())
        data["read2"]["bytes"] += 1
        path.write_text(json.dumps(data))
        self.assert_rejected_fixture(path, "byte count")
        data["read2"] = data["read1"].copy()
        path.write_text(json.dumps(data))
        self.assert_rejected_fixture(path, "distinct")

    def test_existing_directory_preserved(self):
        path = self.fixture()
        output = self.root / "bundle"
        output.mkdir()
        marker = output / "preserve.txt"
        marker.write_text("existing")
        with self.assertRaises(FileExistsError):
            self.build(path)
        self.assertEqual(marker.read_text(), "existing")

    def test_tampered_bundle_rejected(self):
        self.build()
        with (self.root / "bundle" / "selected_1.fastq.gz").open("ab") as handle:
            handle.write(b"tamper")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            mask.verify_bundle(self.root / "bundle")

    def test_mask_whole_groups_and_allow_absent_raw_pairs(self):
        self.build()
        kept = next(iter(self.names()))
        dropped = next(f"read{i}" for i in range(120) if f"read{i}" not in self.names())
        records = [SimpleNamespace(query_name=n) for n in (kept, kept, dropped, dropped)]
        stats = {}
        result = list(mask.masked_records(records, self.root / "bundle/mask.sqlite", stats))
        self.assertEqual(result, records[:2])
        self.assertEqual(stats, {"input_groups": 2, "selected_groups": 1})

    def test_unknown_and_recurring_alignment_names_rejected(self):
        self.build()
        database = self.root / "bundle/mask.sqlite"
        for names, message in ((["absent"], "absent"), (["read0", "read1", "read0"], "Noncontiguous"), (["read0/1"], "normalized"), (["read0"] * 9, ">8")):
            with self.subTest(names=names):
                with self.assertRaisesRegex(ValueError, message):
                    list(mask.masked_records((SimpleNamespace(query_name=n) for n in names), database, {}))

    def test_reduced_alignment_cannot_contain_dropped_pair(self):
        self.build()
        dropped = next(f"read{i}" for i in range(120) if f"read{i}" not in self.names())
        with self.assertRaisesRegex(ValueError, "unselected"):
            list(mask.masked_records([SimpleNamespace(query_name=dropped)], self.root / "bundle/mask.sqlite", {}, True))

    def write_bam(self, path, names, degrade=None):
        header = {"HD": {"VN": "1.6", "SO": "unsorted"}, "SQ": [{"SN": "chr8", "LN": 145138636}, {"SN": "chr19", "LN": 58617616}]}
        intervals = [(0, 79611214, 79636801, "+"), (0, 79611214, 79616821, "+"),
                     (1, 17641556, 17642844, "-"), (1, 17641556, 17642413, "-"), (1, 17642541, 17642844, "-")]
        with pysam.AlignmentFile(path, "wb", header=header) as out:
            for name in names:
                chromosome, start, end, strand = intervals[int(name[4:]) % 5]
                for mate in (1, 2):
                    read = pysam.AlignedSegment(out.header)
                    read.query_name = name
                    read.query_sequence = "A" * 40
                    read.query_qualities = pysam.qualitystring_to_array("I" * 40)
                    read.flag = 99 if mate == 1 else 147
                    read.reference_id = read.next_reference_id = chromosome
                    read.reference_start = start - 20 if mate == 1 else end + 100
                    read.next_reference_start = end + 100 if mate == 1 else start - 20
                    read.mapping_quality = 60
                    read.cigartuples = [(0, 20), (3, end - start), (0, 20)] if mate == 1 else [(0, 40)]
                    read.set_tag("NH", 1)
                    read.set_tag("XS", strand)
                    if degrade == name and mate == 1:
                        read.mapping_quality = 19
                    out.write(read)

    def test_real_bam_adapter_preserves_all_five_event_definitions(self):
        receipt = self.build()
        names = [f"read{i}" for i in range(120)]
        kept = self.names()
        self.write_bam(self.root / "full.bam", names)
        self.write_bam(self.root / "reduced.bam", [n for n in names if n in kept])
        counter_hash = mask.sha256(ROOT / "infrastructure/hetzner/emtab15433_counter.py")
        full = mask.count_alignment(self.root / "full.bam", self.root / "bundle", "full", counter_hash)
        reduced = mask.count_alignment(self.root / "reduced.bam", self.root / "bundle", "reduced", counter_hash)
        expected = [sum(int(n[4:]) % 5 == event for n in kept) for event in range(5)]
        self.assertEqual(full["result"], reduced["result"])
        self.assertEqual(full["result"]["counts"], {"STMN2": {"canonical": expected[0], "cryptic": expected[1]}, "UNC13A": {"canonical": expected[2], "cryptic_left": expected[3], "cryptic_right": expected[4]}})
        self.assertEqual(full["mask_qc"]["input_groups"], 120)
        self.assertEqual(full["result"]["qc"]["eligible_groups"], receipt["selected_pairs"])

    def test_original_mapq_filter_and_counter_identity_unchanged(self):
        self.build()
        kept = sorted(self.names())
        self.write_bam(self.root / "reduced.bam", kept, degrade=kept[0])
        counter_hash = mask.sha256(ROOT / "infrastructure/hetzner/emtab15433_counter.py")
        result = mask.count_alignment(self.root / "reduced.bam", self.root / "bundle", "reduced", counter_hash)
        self.assertEqual(result["result"]["qc"]["rejected_groups"], 1)
        self.assertEqual(result["result"]["qc"]["eligible_groups"], len(kept) - 1)
        with self.assertRaisesRegex(ValueError, "Counter SHA-256"):
            mask.count_alignment(self.root / "reduced.bam", self.root / "bundle", "reduced", "0" * 64)

    def comparison_fixture(self):
        common = {"schema": "ela-depth-masked-count-v1", "library": "synthetic_only",
                  "mask_receipt_sha256": "a" * 64, "counter_sha256": "b" * 64,
                  "target_sha256": {"STMN2": "c" * 64, "UNC13A": "d" * 64},
                  "counter_helper_sha256": {"helper": "e" * 64}, "selector_sha256": "f" * 64,
                  "pysam_version": "0.23.3",
                  "result": {"qc": {"eligible_groups": 100},
                             "counts": {"STMN2": {"canonical": 30, "cryptic": 40},
                                        "UNC13A": {"canonical": 10, "cryptic_left": 20, "cryptic_right": 25}}}}
        full = dict(copy.deepcopy(common), alignment_kind="full")
        reduced = dict(copy.deepcopy(common), alignment_kind="reduced")
        return full, reduced

    def test_comparison_exact_and_directional_threshold_difference(self):
        full, reduced = self.comparison_fixture()
        self.assertEqual(mask.compare_counts(full, reduced)["status"], "exact_event_agreement")
        reduced["result"]["counts"]["UNC13A"]["cryptic_left"] = 19
        data = mask.compare_counts(full, reduced)
        self.assertEqual(data["status"], "event_discrepancy_requires_review")
        row = next(r for r in data["events"] if r["event"] == "cryptic_left")
        self.assertEqual(row["reduced_minus_masked_full"], -1)
        self.assertTrue(row["threshold_discordant"])

    def test_comparison_rejects_mixed_mask_targets_counter_and_kind(self):
        for key in ("library", "mask_receipt_sha256", "target_sha256", "counter_sha256", "selector_sha256", "counter_helper_sha256", "pysam_version", "alignment_kind"):
            with self.subTest(key=key):
                full, reduced = self.comparison_fixture()
                reduced[key] = "different"
                with self.assertRaises(ValueError):
                    mask.compare_counts(full, reduced)

    def test_comparison_rejects_invalid_count_shapes_and_values(self):
        for value in (-1, True, 101, 2.5):
            with self.subTest(value=value):
                full, reduced = self.comparison_fixture()
                reduced["result"]["counts"]["STMN2"]["cryptic"] = value
                with self.assertRaisesRegex(ValueError, "support"):
                    mask.compare_counts(full, reduced)
        full, reduced = self.comparison_fixture()
        reduced["result"]["counts"]["UNC13A"]["combined"] = 20
        with self.assertRaisesRegex(ValueError, "event set"):
            mask.compare_counts(full, reduced)

    def test_wrong_assembly_header_rejected(self):
        self.build()
        path = self.root / "wrong.bam"
        with pysam.AlignmentFile(path, "wb", header={"SQ": [{"SN": "chr8", "LN": 100}]}) as handle:
            pass
        with self.assertRaisesRegex(ValueError, "hg38"):
            mask.count_alignment(path, self.root / "bundle", "full", mask.sha256(ROOT / "infrastructure/hetzner/emtab15433_counter.py"))

    def test_cli_writes_new_results_and_preserves_existing_output(self):
        path = self.fixture()
        script = str(ROOT / "scripts/depth_pair_mask.py")
        run = subprocess.run([sys.executable, script, "sample", "--inputs", str(path), "--output", str(self.root / "bundle"), "--seed", "101"], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        kept = self.names()
        self.write_bam(self.root / "full.bam", [f"read{i}" for i in range(120)])
        self.write_bam(self.root / "reduced.bam", sorted(kept))
        for kind in ("full", "reduced"):
            run = subprocess.run([sys.executable, script, "count", "--alignment", str(self.root / f"{kind}.bam"), "--bundle", str(self.root / "bundle"), "--kind", kind, "--counter-sha256", mask.sha256(ROOT / "infrastructure/hetzner/emtab15433_counter.py"), "--output", str(self.root / f"{kind}.json")], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
        arguments = [sys.executable, script, "compare", "--full", str(self.root / "full.json"), "--reduced", str(self.root / "reduced.json"), "--output", str(self.root / "comparison.json")]
        run = subprocess.run(arguments, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        output = self.root / "comparison.json"
        saved = output.read_bytes()
        self.assertEqual(json.loads(saved)["status"], "exact_event_agreement")
        self.assertNotEqual(subprocess.run(arguments, capture_output=True).returncode, 0)
        self.assertEqual(saved, output.read_bytes())


if __name__ == "__main__":
    unittest.main()
