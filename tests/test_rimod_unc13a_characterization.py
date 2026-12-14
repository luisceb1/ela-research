"""Characterization tests: stdout of the four rimod_unc13a_* scripts on a synthetic fixture.

Goldens were generated from the scripts BEFORE any refactor (UPDATE_GOLDEN=1 regenerates
them; do that only deliberately). Synthetic data, no real RiMOD content.
"""
import contextlib
import importlib
import io
import os
import random
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

try:
    import pyarrow as pa
    import pyarrow.parquet as pq
except ImportError:  # CI installs pyarrow; runner reports the skip explicitly
    pa = None

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
GOLDEN = Path(__file__).resolve().parent / "golden"
sys.path.insert(0, str(SCRIPTS))

EVENTS = {"canonical": (17641556, 17642845), "cryptic_1": (17641556, 17642414),
          "cryptic_2": (17642541, 17642845), "cryptic_long": (17642591, 17642845)}
GENOTYPES = ["control", "MAPT", "C9orf72", "GRN"]


def build(root):
    rng = random.Random(7)
    meta = ["sample,genotype,RIN,PMD,Age,RNAseq"]
    rows = []
    for i in range(24):
        sid, g = f"S{i:02d}", GENOTYPES[i % 4]
        meta.append(f"{sid},{g},{4 + (i % 7) * 0.7:.1f},{10 + i},{60 + i},yes")
        depth = float(rng.choice([8, 12, 30, 60, 120, 200]) if i % 5 else 80)
        for name, (s, e) in EVENTS.items():
            count = float(rng.randint(0, 6)) if name != "canonical" else depth
            count = min(count, depth)
            rows.append(dict(sample=sid, start=s, end=e, strand="-", junction_count=count,
                             cluster_count=depth, cluster="clu_46643_-"))
        rows.append(dict(sample=sid, start=17641556, end=17642845, strand="+", junction_count=1.0,
                         cluster_count=1.0, cluster="clu_x"))
        rows.append(dict(sample=sid, start=17640000, end=17642845, strand="-", junction_count=1.0,
                         cluster_count=1.0, cluster="clu_y"))
        rows.append(dict(sample=sid, start=17641600, end=17642800, strand="-", junction_count=2.0,
                         cluster_count=2.0, cluster="clu_z"))
    (root / "metadata_rimod.csv").write_text("\n".join(meta) + "\n", encoding="utf-8")
    with zipfile.ZipFile(root / "full_rimod_parquets.zip", "w") as z:
        for k in range(3):
            part = rows[k::3]
            buf = io.BytesIO()
            pq.write_table(pa.Table.from_pylist(part), buf)
            z.writestr(f"full_rimod_parquets/chrom=chr19/part{k}.parquet", buf.getvalue())
        z.writestr("full_rimod_parquets/chrom=chr19/._junk.parquet", b"not parquet")
        z.writestr("full_rimod_parquets/chrom=chr1/other.parquet", b"ignored")


def run_script(name, root):
    mod = importlib.import_module(name)
    zip_path, meta = root / "full_rimod_parquets.zip", root / "metadata_rimod.csv"
    patches = {
        "rimod_unc13a_depth_qc": dict(ZIP=zip_path, META=meta),
        "rimod_unc13a_group_summary": dict(ZIP=zip_path, OUTSIDE_GIT=root, METADATA=meta),
        "rimod_unc13a_rin_strata": dict(DATA=root),
        "rimod_unc13a_threshold_qc": dict(ARCHIVE=zip_path, META=meta),
    }[name]
    old = {k: getattr(mod, k) for k in patches}
    for k, v in patches.items():
        setattr(mod, k, v)
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            mod.main()
    finally:
        for k, v in old.items():
            setattr(mod, k, v)
    return out.getvalue()


@unittest.skipIf(pa is None, "pyarrow not installed")
class Characterization(unittest.TestCase):
    def check(self, name):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            build(root)
            text = run_script(name, root)
        golden = GOLDEN / f"{name}.txt"
        if os.environ.get("UPDATE_GOLDEN"):
            golden.write_text(text, encoding="utf-8")
        self.assertEqual(text, golden.read_text(encoding="utf-8"))

    def test_depth_qc(self):
        self.check("rimod_unc13a_depth_qc")

    def test_group_summary(self):
        self.check("rimod_unc13a_group_summary")

    def test_rin_strata(self):
        self.check("rimod_unc13a_rin_strata")

    def test_threshold_qc(self):
        self.check("rimod_unc13a_threshold_qc")


if __name__ == "__main__":
    unittest.main()
