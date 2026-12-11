"""Recount archived technical sample identifiers, not biological replicates."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[3]
path = root / "reports/prjdb19918-metadata-intake-20261126/metadata.json"
rows = json.loads(path.read_text(encoding="utf-8"))["records"]
runs = {r["run_accession"] for r in rows}
samples = {r["sample_accession"] for r in rows}
illumina = {r["sample_accession"] for r in rows if r["instrument_platform"] == "ILLUMINA"}
nano = {r["sample_accession"] for r in rows if r["instrument_platform"] == "OXFORD_NANOPORE"}
result = {"runs": len(runs), "biosamples": len(samples),
          "illumina_biosamples": len(illumina), "nanopore_biosamples": len(nano),
          "intersection": len(illumina & nano)}
assert result == {"runs": 26, "biosamples": 17, "illumina_biosamples": 17,
                  "nanopore_biosamples": 9, "intersection": 9}
print(json.dumps(result, indent=2))
