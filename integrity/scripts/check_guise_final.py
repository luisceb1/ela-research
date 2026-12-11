"""Check the exact final-manuscript PMC attachments; preserve failure."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from check_supplements import fetch, inspect

BASE = "https://pmc.ncbi.nlm.nih.gov/articles/instance/10926001/bin/"
SOURCES = {f"guise{n}": BASE + f"NIHMS1961509-supplement-{n}.xlsx" for n in (6, 7)}

def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    report = {}
    for key, url in SOURCES.items():
        rec = {"url": url, "retrieved_utc": datetime.now(timezone.utc).isoformat()}
        path = out / (key + ".xlsx")
        try:
            fetch(url, path, rec)
            rec.update(inspect(path, key))
            rec["status"] = ("target_rows_extracted_for_review"
                             if any(s.get("selected_rows") for s in rec["sheets"].values())
                             else "unresolved_schema")
        except Exception as exc:
            rec.update(status="unresolved", error_type=type(exc).__name__, error=str(exc))
            if hasattr(exc, "code"):
                rec["http_status"] = exc.code
        finally:
            path.unlink(missing_ok=True)
        report[key] = rec
    rendered = json.dumps(report, indent=2, default=str)
    (out / "report.json").write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return int(any(r["status"] != "target_rows_extracted_for_review" for r in report.values()))

if __name__ == "__main__":
    raise SystemExit(main())
