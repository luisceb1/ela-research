import collections
import csv
import hmac
import json
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path


def select(canonical, folder):
    pins = json.loads(Path("cohort_pins.json").read_text())
    if not (len(pins) == len(set(pins)) == 20):
        raise ValueError("Cohort contract violated")
    pilots = {line.split()[0] for line in canonical.splitlines()}
    found = {}
    donors = set()
    groups = collections.Counter()
    for f in folder.glob("set*.xml"):
        for x in ET.parse(f).iter("EXPERIMENT_PACKAGE"):
            attrs = {
                a.findtext("TAG"): a.findtext("VALUE")
                for a in x.iter("SAMPLE_ATTRIBUTE")
            }
            for run in x.iter("RUN"):
                k = run.get("accession")
                if k in pilots:
                    donors.add(attrs["isolate"])
                for v in run.iter("SRAFile"):
                    if v.get("semantic_name") != "SRA Normalized":
                        continue
                    row = (k, run.get("total_spots"), v.get("size"), v.get("md5"))
                    pin = hmac.digest(
                        canonical.encode(), ":".join(row).encode(), "sha256"
                    ).hex()
                    if pin not in pins:
                        continue
                    if not (
                        pin not in found
                        and k not in pilots
                        and re.fullmatch("SRR[0-9]{8}", k)
                    ):
                        raise ValueError("Cohort contract violated")
                    if not (int(run.get("total_bases")) == 200 * int(row[1])):
                        raise ValueError("Cohort contract violated")
                    groups[attrs["disease"], attrs["tissue"].split()[0]] += 1
                    found[pin] = (row, attrs["isolate"])
    if not (
        groups == {(g, r): 5 for g in ("ALS", "CTL") for r in ("lumbar", "cervical")}
    ):
        raise ValueError("Cohort contract violated")
    subjects = {s for _, s in found.values()}
    if not (len(donors) == 4 and len(subjects) == 16 and subjects.isdisjoint(donors)):
        raise ValueError("Cohort contract violated")
    return [found[p][0] for p in pins]


def prepare(canonical):
    import roster

    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        roster.fetch(canonical, folder)
        rows = select(canonical, folder)
    if shutil.disk_usage(".").free < sum(int(r[2]) for r in rows) + 5000000000:
        raise RuntimeError("disk")
    with open("pilot.csv", "w") as stream:
        csv.writer(stream).writerows(
            [["run_accession", "read_count", "size", "md5"], *rows]
        )
