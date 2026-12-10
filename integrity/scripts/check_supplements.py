"""Retrieve only three predeclared small public spreadsheet candidates."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from datetime import datetime, timezone
from openpyxl import load_workbook

CAP = 10 * 1024 * 1024
SOURCES = {
    "aly": "https://static-content.springer.com/esm/art%3A10.1007%2Fs00401-023-02630-9/MediaObjects/401_2023_2630_MOESM2_ESM.xlsx",
    "guise6": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10926001/bin/media-6.xlsx",
    "guise7": "https://pmc.ncbi.nlm.nih.gov/articles/PMC10926001/bin/media-7.xlsx",
}
ALY_HASH = "e62a5e1eef95393a31bb78413b49cc929d1d72e8629a3782b3f7398295285bbe"
TARGET = {"Q01813", "P52815", "Q93045", "Q9UPW8", "PFKP", "PFKAP", "STMN2", "UNC13A", "MBP"}

def cell_values(row):
    return {c.column_letter: c.value for c in row if c.value is not None}

def fetch(url, path, evidence):
    with urlopen(Request(url, headers={"User-Agent": "ELA-Research-SIA/0.1"}), timeout=30) as resp:
        evidence["http_status"] = resp.status
        evidence["final_url"] = resp.url
        if urlparse(resp.url).scheme != "https":
            raise ValueError("Non-HTTPS redirect")
        length = resp.headers.get("Content-Length")
        if length and int(length) > CAP:
            raise ValueError("Declared length exceeds cap")
        data = resp.read(CAP + 1)
    if len(data) > CAP:
        raise ValueError("Response exceeds cap")
    evidence.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    if not data.startswith(b"PK"):
        raise ValueError("Not XLSX ZIP")
    path.write_bytes(data)
    with zipfile.ZipFile(path) as z:
        if sum(x.file_size for x in z.infolist()) > 100 * 1024 * 1024:
            raise ValueError("Uncompressed cap exceeded")
        if "[Content_Types].xml" not in z.namelist():
            raise ValueError("Not OOXML")

def inspect(path, key):
    wb = load_workbook(path, read_only=False, data_only=True)
    evidence = {"sheet_names": wb.sheetnames, "sheets": {}}
    for ws in wb:
        name = ws.title.strip().casefold()
        if key == "aly":
            if name in {"raw", "normalized"}:
                rows = (3431, 4747, 5270)
            elif name == "vulcano plot":
                rows = (2498, 2575, 1588, 2014, 5247, 4992)
            else:
                continue
        else:
            if not any(x in name for x in ("foldchange", "correl", "spearman", "pseudotime")):
                continue
            rows = (758, 1826)
        # Limit to summary worksheets and 30 columns, never individual donor-level intensity sheets.
        if ws.max_column > 30 or ws.max_row > 30000:
            evidence["sheets"][ws.title] = {"status": "schema_cap_or_non_summary"}
            continue
        matches = {}
        for row in ws.iter_rows():
            vals = cell_values(row)
            exact = any(str(v).strip().upper() in TARGET for v in vals.values())
            if row[0].row in rows or exact:
                if len(matches) >= 60:
                    raise ValueError("Too many target candidates; stop")
                matches[str(row[0].row)] = vals
        evidence["sheets"][ws.title] = {"dimensions": [ws.max_row, ws.max_column],
                                        "headers": [cell_values(row) for row in ws.iter_rows(min_row=1, max_row=3)],
                                        "selected_rows": matches}
    wb.close()
    return evidence

def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    report = {}
    for key, url in SOURCES.items():
        rec = {"url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
        path = out / (key + ".xlsx")
        try:
            fetch(url, path, rec)
            if key == "aly":
                rec["expected_hash_matches"] = rec["sha256"] == ALY_HASH
                if not rec["expected_hash_matches"]:
                    raise ValueError("Corrected workbook hash differs; no inspection")
            rec.update(inspect(path, key))
            rec["status"] = "target_rows_extracted_for_review"
        except Exception as exc:
            rec.update(status="unresolved", error_type=type(exc).__name__, error=str(exc))
        finally:
            path.unlink(missing_ok=True)
        report[key] = rec
    (out / "report.json").write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, default=str))
    return int(any(r["status"] != "target_rows_extracted_for_review" for r in report.values()))

if __name__ == "__main__":
    raise SystemExit(main())
