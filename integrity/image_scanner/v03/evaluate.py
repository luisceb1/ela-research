"""Offline, admission-gated BioFors pilot; no download or accusation."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT = 4 * 1024 * 1024

def panel_keys(pairs):
    keys = set()
    for r in pairs:
        if not re.fullmatch(r"[0-9]+", r["document"]):
            raise ValueError("Invalid document ID")
        for field in ("panel_a", "panel_b"):
            if not re.fullmatch(r"[0-9]{6}\.png", r[field]):
                raise ValueError("Invalid panel filename")
            keys.add(r["document"] + "/" + r[field])
    if len(pairs) != 24 or len(keys) != 36 or len({r["id"] for r in pairs}) != 24:
        raise ValueError("Frozen roster mismatch")
    if len({r["document"] for r in pairs}) != 12:
        raise ValueError("Frozen document count mismatch")
    for cat in ("Microscopy", "Blot/Gel"):
        for label in ("annotated_positive", "unannotated_control"):
            if sum(r["category"] == cat and r["label"] == label for r in pairs) != 6:
                raise ValueError("Frozen category/label roster mismatch")
    return keys

def admit(root, pairs, receipts):
    keys = panel_keys(pairs)
    if set(receipts) != keys:
        raise ValueError("Receipt roster must exactly match all 36 panels")
    root = root.resolve(strict=True)
    data = {}
    for key in sorted(keys):
        r = receipts[key]
        if (r.get("rights_reviewed") is not True or r.get("original_benchmark_bytes") is not True
                or r.get("no_personal_identifiers") is not True):
            raise ValueError("Admission review missing for " + key)
        for k in ("source_url", "rights_url"):
            if not isinstance(r.get(k), str) or not r[k].startswith("https://"):
                raise ValueError("Missing source or rights reference for " + key)
        path = root / key
        resolved = path.resolve(strict=True)
        if resolved != path or not resolved.is_file():
            raise ValueError("Unexpected file or symlink: " + key)
        if resolved.stat().st_size > LIMIT:
            raise ValueError("File cap exceeded: " + key)
        with resolved.open("rb") as f:
            raw = f.read(LIMIT+1)
        if len(raw) > LIMIT or hashlib.sha256(raw).hexdigest() != r.get("sha256"):
            raise ValueError("File identity mismatch: " + key)
        if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("Not original PNG format: " + key)
        data[key] = raw
    return data

def evaluate(pairs, data):
    sys.path.insert(0, str(HERE.parent))
    from scanner import compare as v01
    from scanner_v02 import verify
    from PIL import UnidentifiedImageError
    import cv2
    results = []
    for r in pairs:
        a, b = [data[r["document"]+"/"+r[k]] for k in ("panel_a", "panel_b")]
        try:
            first = v01(a, b)
            second = verify(a, b, first)
        except (ValueError, OSError, UnidentifiedImageError, cv2.error) as exc:
            first = second = {"status":"abstain", "method":"unsupported_input", "error":str(exc)}
        results.append({"id":r["id"], "category":r["category"], "label":r["label"],
                        "v01":first, "v02":second})
    def summary(key):
        p = [r for r in results if r["label"]=="annotated_positive"]
        n = [r for r in results if r["label"]=="unannotated_control"]
        return {"annotated_detected":sum(r[key]["status"]=="candidate" for r in p),
                "unannotated_alerts":sum(r[key]["status"]=="candidate" for r in n),
                "abstentions":sum(r[key]["status"]=="abstain" for r in results),
                "positive_abstentions":sum(r[key]["status"]=="abstain" for r in p),
                "negative_abstentions":sum(r[key]["status"]=="abstain" for r in n)}
    scores = {k:summary(k) for k in ("v01","v02")}
    s=scores["v02"]
    return {"results":results,"summary":scores,"passes_exploratory_gate":s["annotated_detected"]>=9
            and s["unannotated_alerts"]<=1 and s["abstentions"]<=4,
            "misconduct_inference":False}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--images", type=Path, required=True)
    parser.add_argument("--receipts", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    pairs = json.loads((HERE/"pairs.json").read_text())
    receipts = json.loads(args.receipts.read_text())
    data = admit(args.images, pairs, receipts)
    result = evaluate(pairs, data)
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(result,f,indent=2)
    return 0 if result["passes_exploratory_gate"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
