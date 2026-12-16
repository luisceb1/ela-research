"""Shared ST3 metadata checks for paired STMN2 analyses."""

import hashlib
import math
from pathlib import Path
import xml.etree.ElementTree as E
import zipfile

from stmn2_paired_design import DESIGN

HASH = "c1bf21493c4a2773e27ff787e60267fc2e1304ce11e84e644c03c700cc68f048"
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def read_qc(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != HASH:
        raise ValueError("metadata hash differs from fixed input")
    with zipfile.ZipFile(path) as z:
        strings = [
            "".join(el.itertext())
            for el in E.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS)
        ]
        relationships = {
            r.attrib["Id"]: r.attrib["Target"]
            for r in E.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        }
        sheet = next(
            s
            for s in E.fromstring(z.read("xl/workbook.xml")).findall(
                "m:sheets/m:sheet", NS
            )
            if s.attrib["name"] == "ST3"
        )
        target = relationships[
            sheet.attrib[
                "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
            ]
        ]
        target = target.lstrip("/") if target.startswith("/") else "xl/" + target
        rows = E.fromstring(z.read(target)).findall("m:sheetData/m:row", NS)

        def value(c):
            v = c.find("m:v", NS)
            text = v.text if v is not None else ""
            return strings[int(text)] if c.attrib.get("t") == "s" and text else text

        header = {
            "".join(x for x in c.attrib["r"] if x.isalpha()): value(c)
            for c in rows[1].findall("m:c", NS)
        }
        allowed = {"rna_id", "donor_id", "tissue_full", "rin", "rna_prep"}
        out = []
        for row in rows[2:]:
            d = {
                header[col]: value(c)
                for c in row.findall("m:c", NS)
                if (col := "".join(x for x in c.attrib["r"] if x.isalpha())) in header
                and header[col] in allowed
            }
            out.append(d)
        return out


def compatibility(record, candidates, region):
    if len(candidates) != 1:
        return None, "missing_or_duplicate_metadata"
    q = candidates[0]
    if q.get("donor_id") != record["donor"]:
        return None, "donor_mismatch"
    if q.get("tissue_full") != region:
        return None, "region_mismatch"
    # No fuzzy recoding of preparation labels.
    if q.get("rna_prep") != record["prep"]:
        return None, "preparation_mismatch"
    try:
        r = float(q.get("rin", ""))
    except (ValueError, TypeError):
        return None, "invalid_rin"
    if not math.isfinite(r) or not 1 <= r <= 10:
        return None, "invalid_rin"
    return r, None


def qc_pass(pair, minimum):
    a, b = pair
    return (
        min(a["rin"], b["rin"]) >= minimum
        and abs(a["rin"] - b["rin"]) <= DESIGN.max_rin_difference
    )
