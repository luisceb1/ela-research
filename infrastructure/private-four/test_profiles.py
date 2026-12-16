"""Offline regression tests. No credentials, real samples or network."""

import csv
import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import launch
import package
import sra_stage
import worker
from profiles import Profile, verify_stage


class PilotTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        self.spec = "\n".join(
            f"SRR{10000000 + i} 1 1;1 {'a' * 32};{'b' * 32}" for i in range(4)
        )
        self.key = package.X25519PrivateKey.generate()
        self.digest = hashlib.md5(b"x").hexdigest()

    def stage(self):
        runs = [f"SRR{20000000 + i}" for i in range(20)]
        with open("pilot.csv", "w") as stream:
            writer = csv.writer(stream)
            writer.writerow(["run_accession", "read_count", "size", "md5"])
            for k in runs:
                writer.writerow([k, 1, 1, self.digest])
                Path(k + ".sra").write_bytes(b"x")
        Path("verified.json").write_text(json.dumps(dict.fromkeys(runs, self.digest)))
        Path("output").mkdir()
        Path("output/conversion.json").write_text(
            json.dumps(dict(run=runs[0], md5=self.digest, pairs=1, bases=200))
        )
        return Profile.EXPANSION.rows()

    def paired_rows(self):
        return [
            dict(run=f"SRR{30000000 + 2 * d + j}", pairs=1, size=1, md5=self.digest,
                 id=f"D{d}", region=r)
            for d in range(10)
            for j, r in enumerate(("cervical", "lumbar"))
        ]

    def stage_paired(self):
        import paired

        runs = [r["run"] for r in self.paired_rows()]
        with open("pilot.csv", "w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=paired.FIELDS)
            writer.writeheader()
            for r in self.paired_rows():
                writer.writerow(dict(run_accession=r["run"], read_count=1, size=1,
                                     md5=self.digest, id=r["id"], region=r["region"]))
                Path(r["run"] + ".sra").write_bytes(b"x")
        Path("verified.json").write_text(json.dumps(dict.fromkeys(runs, self.digest)))
        Path("output").mkdir()
        Path("output/conversion.json").write_text(
            json.dumps(dict(run=runs[0], md5=self.digest, pairs=1, bases=200))
        )
        return Profile.PAIRED.rows()

    def controller(self, command, invalid=False, manifest=None):
        env = dict(
            GITHUB_RUN_ID="12345",
            GITHUB_RUN_ATTEMPT="1",
            HCLOUD_TOKEN="dummy",
            RECIPIENT=self.key.public_key()
            .public_bytes(package.Encoding.Raw, package.PublicFormat.Raw)
            .hex(),
        )
        if command == "run":
            env["PRIVATE_MANIFEST"] = self.spec
        if command in ("paired-remote", "three"):
            env["PRIVATE_MANIFEST"] = manifest
        if command == "cohort-sra":
            env["PRIVATE_MANIFEST"] = manifest
            env["COHORT_MANIFEST_SHA256"] = hashlib.sha256(
                "\n".join(" ".join(x.split()) for x in manifest.strip().splitlines()).encode()
            ).hexdigest()
        with (
            patch.dict(os.environ, env, clear=True),
            patch.object(sys, "argv", ["launch.py", command]),
            patch.object(launch.os, "chdir"),
            patch.object(launch.os, "umask"),
            patch.object(launch.signal, "signal"),
            patch.object(launch.signal, "alarm"),
            patch.object(launch.cloud, "run") as provision,
        ):
            if invalid:
                with self.assertRaises((ValueError, FileNotFoundError)):
                    launch.main()
                provision.assert_not_called()
                return
            launch.main()
            provision.assert_called_once()
            self.assertEqual(
                provision.call_args.kwargs["lease_seconds"],
                14400 if command in ("run", "three", "three-sra", "cohort-sra") else 14100,
            )
            self.assertTrue(package.unseal(Path("sealed.bin").read_bytes(), self.key))

    def test_four(self):
        self.controller("run")
        self.simulate(Profile.FOUR)

    def test_three(self):
        import hashlib
        import profiles

        text = "\n".join(
            f"SRR{12165000 + i} 1 {5 * 10**9};{4 * 10**9} {'a' * 32};{'b' * 32}" for i in range(3)
        )
        pin = hashlib.sha256(text.encode()).hexdigest()
        with patch.object(profiles, "THREE_MANIFEST_SHA256", pin):
            self.controller("three", manifest=text)
            rows = Profile.THREE.rows()
            self.assertEqual([r["run_accession"] for r in rows],
                             [f"SRR{12165000 + i}" for i in range(3)])
            self.simulate(Profile.THREE)
            # a changed accession, order, size or count is rejected before provisioning
            self.controller("three", True, manifest=text.replace("SRR12165001", "SRR12165009"))
            self.controller("three", True, manifest="\n".join(reversed(text.splitlines())))
            self.controller("three", True, manifest=text.replace(" 1 ", " 2 ", 1))
            self.controller("three", True, manifest="\n".join(text.splitlines()[:2]))

    def three_sra_text(self):
        return "\n".join(f"SRR{12165000 + i} 1 {6763193107 - i} {self.digest} 125" for i in range(3))

    def test_three_sra(self):
        import profiles

        text = self.three_sra_text()
        pin = hashlib.sha256(text.encode()).hexdigest()
        Path("three-sra-manifest.txt").write_text(text + "\n")
        with patch.object(profiles, "THREE_SRA_MANIFEST_SHA256", pin):
            self.controller("three-sra")
            rows = Profile.THREE_SRA.rows()
            self.assertEqual([r["read_length"] for r in rows], ["125"] * 3)
            self.assertFalse(Path("verified.json").exists())  # the host fetches the archives
            self.simulate(Profile.THREE_SRA)
            # any change to the committed manifest is rejected before provisioning
            Path("three-sra-manifest.txt").write_text(text.replace(" 125", " 100", 1))
            self.controller("three-sra", True)

    def test_three_sra_rejects_oversize_or_bad_read_length(self):
        import profiles

        for text in (self.three_sra_text().replace("6763193107", "7000000001"),
                     self.three_sra_text().replace(" 125", " 999", 1)):
            Path("three-sra-manifest.txt").write_text(text)
            with patch.object(profiles, "THREE_SRA_MANIFEST_SHA256", hashlib.sha256(text.encode()).hexdigest()):
                with self.assertRaises(ValueError):
                    profiles.prepare_three_sra()

    def test_three_sra_pinned_real_manifest(self):
        import profiles

        real = Path(__file__).with_name("three-sra-manifest.txt")
        rows = profiles.prepare_three_sra(real)
        self.assertEqual([r["run_accession"] for r in rows], ["SRR12165711", "SRR12165782", "SRR12167460"])
        # same libraries and pair counts as the pinned ENA manifest
        ena = [l.split()[:2] for l in Path(__file__).with_name("three-manifest.txt").read_text().split("\n") if l]
        self.assertEqual([[r["run_accession"], r["read_count"]] for r in rows], ena)

    def test_three_pinned_real_manifest(self):
        import hashlib
        import profiles

        text = Path(__file__).with_name("three-manifest.txt").read_text().strip()
        self.assertEqual(hashlib.sha256(text.encode()).hexdigest(), profiles.THREE_MANIFEST_SHA256)
        package.prepare(text, 3, profiles.THREE_MANIFEST_SHA256, profiles.THREE_MAX_FASTQ_BYTES)
        with self.assertRaises(ValueError):  # the four-library size cap would reject these files
            package.prepare(text, 3, profiles.THREE_MANIFEST_SHA256)

    def cohort_rows(self, n_cohort=4):
        rows = [
            dict(run_accession="SRR12167460", read_count=1, size=6763193107,
                 md5=self.digest, read_length=125, role="anchor_pos"),
            dict(run_accession="SRR12165782", read_count=1, size=6710531366,
                 md5=self.digest, read_length=125, role="anchor_neg"),
        ]
        for i in range(n_cohort):
            rows.append(dict(run_accession=f"SRR{14000000 + i}", read_count=1, size=5 * 10**9,
                             md5=self.digest, read_length=125, role="cohort"))
        return rows

    def test_cohort_sra(self):
        import profiles

        text = profiles.cohort_canonical(self.cohort_rows())
        with patch.object(profiles, "COHORT_SRA_MANIFEST_SHA256", None):
            self.controller("cohort-sra", manifest=text)
            rows = Profile.COHORT_SRA.rows()
            self.assertEqual(len(rows), 6)
            # anchors come first, in fixed order, so the host fetches the positive first
            self.assertEqual([r["role"] for r in rows[:2]], ["anchor_pos", "anchor_neg"])
            self.assertFalse(Path("verified.json").exists())  # the host fetches the archives
            self.simulate(Profile.COHORT_SRA)

    def test_cohort_sra_committed_pin_overrides_env(self):
        import profiles

        text = profiles.cohort_canonical(self.cohort_rows())
        pin = hashlib.sha256(text.encode()).hexdigest()
        # once the owner freezes the selection the constant is set and no env pin is needed
        with patch.object(profiles, "COHORT_SRA_MANIFEST_SHA256", pin):
            rows = profiles.prepare_cohort_sra(text, profiles.COHORT_SRA_MANIFEST_SHA256)
            self.assertEqual(len(rows), 6)

    def test_cohort_sra_rejections(self):
        import profiles

        good = profiles.cohort_canonical(self.cohort_rows())

        def pin(t):
            return hashlib.sha256(t.encode()).hexdigest()

        # too few libraries (2 anchors only), and too many (> COHORT_MAX_LIBRARIES)
        few = profiles.cohort_canonical(self.cohort_rows(0))
        many = profiles.cohort_canonical(self.cohort_rows(profiles.COHORT_MAX_LIBRARIES))
        for bad in (few, many):
            with self.assertRaises(ValueError):
                profiles.prepare_cohort_sra(bad, pin(bad))
        # a missing anchor (second anchor relabelled to cohort)
        no_neg = profiles.cohort_canonical(
            [{**r, "role": "cohort"} if r["role"] == "anchor_neg" else r
             for r in self.cohort_rows()]
        )
        with self.assertRaises(ValueError):
            profiles.prepare_cohort_sra(no_neg, pin(no_neg))
        # non-canonical order, tampered line, and a mismatched pin are all rejected
        reordered = "\n".join(reversed(good.splitlines()))
        with self.assertRaises(ValueError):
            profiles.prepare_cohort_sra(reordered, pin(reordered))
        # an unknown role is rejected
        reroled = good.replace(" cohort", " bogus", 1)
        with self.assertRaises(ValueError):
            profiles.prepare_cohort_sra(reroled, pin(reroled))
        with self.assertRaises(ValueError):
            profiles.prepare_cohort_sra(good, pin(good).replace("a", "b"))
        # an oversize archive is rejected by rows()
        big = good.replace("6763193107", "7000000001")
        with self.assertRaises(ValueError):
            profiles.prepare_cohort_sra(big, pin(big))

    def test_expansion(self):
        self.stage()
        self.controller("expand")
        self.simulate(Profile.EXPANSION)

    def test_paired(self):
        self.stage_paired()
        self.controller("paired")
        self.simulate(Profile.PAIRED)

    def test_paired_remote(self):
        import paired
        import profiles

        text = paired.canonical_from_rows(self.paired_rows())
        with patch.object(profiles, "PAIRED_MANIFEST_SHA256", paired.digest(text)):
            self.controller("paired-remote", manifest=text)
            self.assertFalse(Path("SRR30000000.sra").exists())
            self.assertFalse(Path("verified.json").exists())  # nothing staged locally
            self.simulate(Profile.PAIRED_REMOTE)
            tampered = text.replace("D3", "D9", 1)
            self.controller("paired-remote", True, manifest=tampered)

    def test_paired_requires_complete_balanced_donors(self):
        import paired

        text = paired.canonical_from_rows(self.paired_rows())
        self.assertEqual(len(paired.parse(text)), 20)
        rows = self.paired_rows()
        rows[1]["region"] = "cervical"  # D0 has two cervical libraries
        with self.assertRaises(ValueError):
            paired.parse(paired.canonical_from_rows(rows))
        with self.assertRaises(ValueError):
            paired.parse("\n".join(reversed(text.splitlines())))  # not canonical
        with self.assertRaises(ValueError):
            paired.parse(text.replace("SRR30000001", "SRR30000000"))  # duplicate run
        with self.assertRaises(ValueError):
            paired.parse("\n".join(text.splitlines()[:-2]))  # nine donors

    def test_paired_manifest_pin_and_injection(self):
        import paired
        import profiles

        text = paired.canonical_from_rows(self.paired_rows())
        pin = paired.digest(text)
        self.assertEqual(len(paired.prepare(text, pin)), 20)
        self.assertEqual(len(Profile.PAIRED.rows()), 20)
        with self.assertRaises(ValueError):
            paired.prepare(text.replace("D3", "D9", 1), pin)
        with self.assertRaises(ValueError):
            paired.prepare(text.replace("SRR30000000", "../arbitrary"), paired.digest(
                text.replace("SRR30000000", "../arbitrary")))
        self.assertRegex(profiles.PAIRED_MANIFEST_SHA256, "^[a-f0-9]{64}$")

    def test_paired_stage_download_uses_pinned_manifest(self):
        import paired
        import profiles

        text = paired.canonical_from_rows(self.paired_rows())
        env = dict(RECIPIENT=self.key.public_key()
                   .public_bytes(package.Encoding.Raw, package.PublicFormat.Raw).hex(),
                   PRIVATE_MANIFEST=text)
        for manifest, ok in ((text, True), (text.replace("D3", "D9", 1), False)):
            env["PRIVATE_MANIFEST"] = manifest
            with (
                patch.dict(os.environ, env),
                patch.object(sys, "argv", ["sra_stage.py", "download", "paired"]),
                patch.object(sra_stage.os, "chdir"),
                patch.object(sra_stage.os, "umask"),
                patch.object(profiles, "PAIRED_MANIFEST_SHA256", paired.digest(text)),
                patch.object(sra_stage, "acquire", side_effect=lambda r: self.digest),
                patch.object(sra_stage.package if hasattr(sra_stage, "package") else package,
                             "save"),
            ):
                Path("output").mkdir(exist_ok=True)
                Path("checkpoint.bin").unlink(missing_ok=True)
                Path("sealed.bin").write_bytes(b"x")
                if ok:
                    sra_stage.main()
                    self.assertEqual(len(json.loads(Path("verified.json").read_text())), 20)
                else:
                    with self.assertRaises(ValueError):
                        sra_stage.main()

    def test_paired_incomplete_stage(self):
        self.stage_paired()
        Path("SRR30000001.sra").unlink()
        self.controller("paired", True)

    def simulate(self, profile):
        order = []

        def download(url, name, *args, **kwargs):
            order.append(name)
            Path(name).write_bytes(b"x")

        def convert(row, save, prefix):
            for i in (1, 2):
                Path(prefix + f"mate{i}.fq").write_bytes(b"x")
            return dict(pairs=1, bases=200)

        acquired = []

        def acquire(row):
            acquired.append(row["run_accession"])
            order.append("acquire " + row["run_accession"])
            Path(row["run_accession"] + ".sra").write_bytes(b"x")
            return self.digest

        def run(*cmd, **kwargs):
            if "genomeGenerate" in cmd:
                order.append("index")
            if "--readFilesIn" in cmd:
                self.assertEqual("zcat" in cmd, not profile.staged)
                self.assertIn("--outSJfilterReads", cmd)
                Path("align.Log.final.out").write_text("Number of input reads | 1")
                Path("align.SJ.out.tab").write_text("synthetic")

        with (
            patch.object(worker.shutil, "disk_usage") as disk,
            patch.object(worker, "run", side_effect=run),
            patch.object(worker, "download", side_effect=download),
            patch.object(worker, "canary", side_effect=lambda *a, **k: order.append("canary")),
            patch.object(sra_stage, "convert", side_effect=convert),
            patch.object(sra_stage, "acquire", side_effect=acquire),
            patch.object(sra_stage, "canary", side_effect=lambda row: order.append("canary-sra")),
        ):
            disk.return_value.free = 200 * 10**9
            worker.main(profile)
        for row in profile.rows():
            folder = Path(row["run_accession"])
            summary = json.loads((folder / "summary.json").read_text())
            self.assertEqual(summary["run"], folder.name)
            self.assertEqual(summary["pairs"], 1)
            self.assertEqual(summary["sha256"], worker.digest(folder / "SJ.out.tab.gz"))
            self.assertEqual("conversion" in summary, profile.staged)
        self.assertEqual(len(acquired), len(profile.rows()) if profile.remote else 0)
        if profile.remote:
            # S3 is probed and the first archive fetched before the index build
            self.assertLess(order.index("canary-sra"), order.index("acquire " + acquired[0]))
            self.assertLess(order.index("acquire " + acquired[0]), order.index("index"))
        if not profile.staged:
            # the first library is fetched and verified before the index build
            self.assertLess(order.index("canary"), order.index("mate1.gz"))
            self.assertLess(order.index("mate1.gz"), order.index("index"))
            self.assertLess(order.index("mate2.gz"), order.index("index"))
            first = json.loads((Path(profile.rows()[0]["run_accession"]) / "summary.json").read_text())
            self.assertIn("prefetch_s", first)

    def test_encrypted_checkpoints(self):
        import shutil
        from types import SimpleNamespace

        root = Path(__file__).resolve().parent
        for file in ("worker.py", "profiles.py", "sra_stage.py"):
            shutil.copy(root / file, file)
        rows = self.stage()
        sent = []

        def remote(args, **kw):
            cmd = args[-1]
            if "stdin" in kw:
                sent.append(kw["stdin"].name)
            if "pgrep" in cmd:
                return SimpleNamespace(stdout="ready")
            if "stdout" in kw:
                accession, name = cmd.split("/")[-2:]
                content = b"junctions"
                if name == "summary.json":
                    content = json.dumps(
                        dict(
                            run=accession,
                            pairs=1,
                            sha256=hashlib.sha256(content).hexdigest(),
                        )
                    ).encode()
                kw["stdout"].write(content)

        with patch.object(launch.subprocess, "run", side_effect=remote):
            launch.execute(
                ["ssh"], Path("output"), Profile.EXPANSION, rows, self.key.public_key()
            )
        self.assertEqual(sent, [row["run_accession"] + ".sra" for row in rows])
        self.assertEqual(len(list(Path("output").glob("*/summary.json"))), 20)
        sealed = Path("checkpoint.bin").read_bytes()
        self.assertNotIn(b"junctions", sealed)
        self.assertTrue(package.unseal(sealed, self.key))

    def test_import_has_no_network_or_directory_change(self):
        import importlib

        before = Path.cwd()
        with patch(
            "subprocess.run", side_effect=AssertionError("network during import")
        ):
            for module in ("roster", "archive", "expand"):
                importlib.reload(importlib.import_module(module))
        self.assertEqual(Path.cwd(), before)
        self.assertFalse(Path("output").exists())

    def test_cohort_balance_and_donor_overlap(self):
        import hmac
        import expand

        canonical = self.spec
        pins = []
        records = []
        for i in range(24):
            k = f"SRR{10000000 + i}"
            donor = i if i < 20 else i - 5
            disease = "CTL" if i >= 14 else "ALS"
            tissue = "lumbar" if (i - 4) % 10 < 5 else "cervical"
            attrs = {"disease": disease, "tissue": tissue, "isolate": f"D{donor}"}
            tags = "".join(
                f"<SAMPLE_ATTRIBUTE><TAG>{name}</TAG><VALUE>{value}</VALUE></SAMPLE_ATTRIBUTE>"
                for name, value in attrs.items()
            )
            records.append(
                f'<EXPERIMENT_PACKAGE>{tags}<RUN accession="{k}" total_spots="1" total_bases="200"><SRAFile semantic_name="SRA Normalized" size="1" md5="{self.digest}"/></RUN></EXPERIMENT_PACKAGE>'
            )
            if i >= 4:
                pins.append(
                    hmac.digest(
                        canonical.encode(), f"{k}:1:1:{self.digest}".encode(), "sha256"
                    ).hex()
                )
        Path("cohort_pins.json").write_text(json.dumps(pins))
        xml = "<root>" + "".join(records) + "</root>"
        path = Path("set0.xml")
        path.write_text(xml)
        self.assertEqual(len(expand.select(canonical, Path.cwd())), 20)
        for invalid in [xml.replace("D4<", "D0<"), xml.replace("CTL", "ALS")]:
            path.write_text(invalid)
            with self.assertRaises(ValueError):
                expand.select(canonical, Path.cwd())

    def test_incomplete(self):
        self.stage()
        Path("SRR20000001.sra").unlink()
        self.controller("expand", True)

    def test_same_size_corruption(self):
        self.stage()
        Path("SRR20000001.sra").write_bytes(b"y")
        self.controller("expand", True)

    def test_wrong_ledger(self):
        self.stage()
        Path("verified.json").write_text("{}")
        self.controller("expand", True)

    def test_manifest_injection(self):
        self.stage()
        path = Path("pilot.csv")
        path.write_text(path.read_text().replace("SRR20000000", "../arbitrary"))
        self.controller("expand", True)

    def test_conversion(self):
        rows = self.stage()
        path = Path("output/conversion.json")
        path.write_text(path.read_text().replace("SRR20000000", "SRR20000001"))
        with self.assertRaises(ValueError):
            verify_stage(rows)

    def test_wrong_profile(self):
        package.prepare(self.spec)
        self.controller("expand", True)

    def test_duplicate(self):
        self.stage()
        path = Path("pilot.csv")
        path.write_text(path.read_text().replace("SRR20000000", "SRR20000001"))
        self.controller("expand", True)


if __name__ == "__main__":
    unittest.main()
