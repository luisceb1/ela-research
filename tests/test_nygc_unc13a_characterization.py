"""Characterization tests: stdout of the nygc_unc13a_* scripts on a synthetic fixture.

Goldens were generated from the scripts BEFORE refactoring (UPDATE_GOLDEN=1 regenerates).
Synthetic data only.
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
except ImportError:
    pa = None

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
GOLDEN = Path(__file__).resolve().parent / "golden"
sys.path.insert(0, str(SCRIPTS))

EVENTS = [(17641556, 17642845), (17641556, 17642414), (17642541, 17642845), (17642591, 17642845)]
TISSUES = ["Cortex_Motor"] * 3 + ["Cortex_Frontal"]
PATH = ["ALS-TDP", "Control"]


def build(root):
    rng = random.Random(11)
    meta = ["sample,external_subject_id,tdp_proteinopathy,rna_tissue_source_simplified,rin,disease_primary"]
    rows = []
    for i in range(40):
        sid = f"N{i:02d}"
        donor = "" if i % 13 == 0 else f"D{i // 2:02d}"   # pairs share donors; some missing
        meta.append(f"{sid},{donor},{PATH[(i // 2) % 2]},{TISSUES[i % 4]},"
                    f"{(5.0 + (i % 9) * 0.5) if i % 11 else 'NA'},ALS")
        if i % 6 == 0:
            meta.append(meta[-1])  # redundant identical row
        depth = float(rng.choice([20, 60, 120, 300]))
        for k, (s, e) in enumerate(EVENTS):
            j = depth if k == 0 else float(rng.randint(0, 8))
            rows.append(dict(chrom="chr19", sample=sid, start=s, end=e, strand="-",
                             junction_count=min(j, depth), cluster_count=depth,
                             cluster="clu_1", psi=min(j, depth) / depth))
        rows.append(dict(chrom="chr19", sample=sid, start=17641600, end=17642800, strand="-",
                         junction_count=1.0, cluster_count=3.0, cluster="clu_2", psi=1 / 3))
        rows.append(dict(chrom="chr19", sample=sid, start=17641556, end=17642845, strand="+",
                         junction_count=1.0, cluster_count=1.0, cluster="clu_3", psi=1.0))
        rows.append(dict(chrom="chr1", sample=sid, start=17641556, end=17642845, strand="-",
                         junction_count=1.0, cluster_count=1.0, cluster="clu_4", psi=1.0))
    rows.append(dict(chrom="chr19", sample="UNMATCHED", start=17641556, end=17642845, strand="-",
                     junction_count=1.0, cluster_count=1.0, cluster="clu_5", psi=1.0))
    (root / "metadta_nygc.csv").write_text("\n".join(meta) + "\n", encoding="utf-8")
    with zipfile.ZipFile(root / "nygc_parquets.zip", "w") as z:
        for k in range(4):
            buf = io.BytesIO()
            pq.write_table(pa.Table.from_pylist(rows[k::4]), buf, row_group_size=17)
            z.writestr(f"parquets/part{k}.parquet", buf.getvalue())
        z.writestr("parquets/._junk.parquet", b"x")


def run_script(name, root):
    mod = importlib.import_module(name)
    patches = {
        "nygc_unc13a_scan": dict(ZIP=root / "nygc_parquets.zip"),
        "nygc_unc13a_donor_qc": dict(DATA=root),
        "nygc_unc13a_metadata_audit": dict(DATA=root, META=root / "metadta_nygc.csv"),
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

    def test_scan(self):
        self.check("nygc_unc13a_scan")

    def test_donor_qc(self):
        self.check("nygc_unc13a_donor_qc")

    def test_metadata_audit(self):
        self.check("nygc_unc13a_metadata_audit")


if __name__ == "__main__":
    unittest.main()
