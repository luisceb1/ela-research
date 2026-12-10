"""Bounded Crossref metadata triage; never certifies scientific validity."""
import argparse
import csv
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://api.crossref.org/works/"
MAX_BYTES = 2_000_000

def rows(name):
    with (ROOT / "registry" / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def norm(value):
    return str(value or "").strip().casefold()

def validate_doi(doi):
    if not re.fullmatch(r"10\.\d{4,9}/[^\s]+", doi):
        raise ValueError("Invalid DOI: " + doi)
    return doi

def links(record, field):
    value = record.get(field, [])
    if not isinstance(value, list) or any(not isinstance(x, dict) for x in value):
        raise ValueError("Malformed " + field)
    return value

def matches_link(record, field, target, expected_type):
    return any(norm(x.get("DOI")) == norm(target) and
               norm(x.get("type")) == norm(expected_type)
               for x in links(record, field))

def identity(record, expected_doi, author):
    authors = record.get("author") or []
    return (norm(record.get("DOI")) == norm(expected_doi) and
            bool(authors) and norm(authors[0].get("family")) == norm(author))

def triage(record, expected_doi, author):
    updates = links(record, "updated-by")
    return {"identity_matches": identity(record, expected_doi, author),
            "title": record.get("title"), "published": record.get("published"),
            "updated_by": updates, "update_to": links(record, "update-to"),
            "status": "manual_review_required"}

def control(original, notice, original_doi, notice_doi, expected_type):
    if original is None or notice is None:
        return "unresolved_retrieval"
    if (norm(original.get("DOI")) != norm(original_doi) or
        norm(notice.get("DOI")) != norm(notice_doi)):
        return "identity_mismatch"
    if matches_link(original, "updated-by", notice_doi, expected_type) or matches_link(
        notice, "update-to", original_doi, expected_type
    ):
        return "metadata_link_detected"
    return "known_link_not_detected"

def retrieve(doi, out, index):
    url = BASE + quote(validate_doi(doi), safe="/")
    evidence = {"doi": doi, "url": url,
                "retrieved_utc": datetime.now(timezone.utc).isoformat()}
    try:
        req = Request(url, headers={"User-Agent": "ELA-Research-SIA/0.1 (public metadata audit)"})
        with urlopen(req, timeout=15) as response:
            evidence["http_status"] = response.status
            raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("Response exceeds cap")
        file = f"{index:02d}.json"
        (out / file).write_bytes(raw)
        evidence.update(file=file, sha256=hashlib.sha256(raw).hexdigest())
        record = json.loads(raw)["message"]
        if not isinstance(record, dict):
            raise ValueError("Unexpected record shape")
        return record, evidence
    except Exception as exc:
        evidence.update(error_type=type(exc).__name__, error=str(exc))
        if hasattr(exc, "code"):
            evidence["http_status"] = exc.code
        return None, evidence

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    pubs, notices = rows("publications.csv"), rows("corrections.csv")
    by_id = {p["id"]: p for p in pubs}
    dois = [p["doi"] for p in pubs] + [n["notice_doi"] for n in notices]
    if len(pubs) != 10 or len(notices) != 2 or len(set(map(norm, dois))) != 12 or len(by_id) != 10:
        raise ValueError("Frozen corpus size or uniqueness violated")
    for doi in dois:
        validate_doi(doi)
    args.output.mkdir(parents=True, exist_ok=False)
    records, retrievals = {}, []
    for index, doi in enumerate(dois, 1):
        records[doi], log = retrieve(doi, args.output, index)
        retrievals.append(log)
        if index < len(dois):
            time.sleep(1)
    results, controls = [], []
    for p in pubs:
        try:
            record = records[p["doi"]]
            result = triage(record, p["doi"], p["expected_first_author"]) if record is not None else {"status": "unresolved_retrieval"}
        except (ValueError, TypeError, AttributeError) as exc:
            result = {"status": "unresolved_schema", "error": str(exc)}
        results.append({"id": p["id"], "doi": p["doi"], **result})
    for n in notices:
        p = by_id[n["publication_id"]]
        try:
            status = control(records[p["doi"]], records[n["notice_doi"]], p["doi"], n["notice_doi"], n["expected_type"])
        except (ValueError, TypeError, AttributeError):
            status = "unresolved_schema"
        controls.append({"publication_id": p["id"], "notice_doi": n["notice_doi"], "status": status})
    report = {"scope": "Crossref only; manual publisher and PubMed review pending",
              "scientific_clearance": False, "retrievals": retrievals,
              "publications": results, "positive_controls": controls}
    (args.output / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return int(any(x.get("error") for x in retrievals) or
               any(not x.get("identity_matches") for x in results) or
               any(x["status"] != "metadata_link_detected" for x in controls))

if __name__ == "__main__":
    raise SystemExit(main())
