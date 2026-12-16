"""Role table for the encode1159 libraries used by this screen (fixed by the pre-registration)."""
import csv

def load(path="encode_samples.tsv"):
    rows = list(csv.reader(open(path), delimiter="\t"))
    h = rows[0]
    ti, bi, ai = h.index("Experiment target"), h.index("Biosample term name"), h.index("Assay")
    libs = {}
    for r in rows[1:]:
        if len(r) <= max(ti, bi, ai):
            continue
        if "shRNA knockdown" not in r[ai]:
            continue
        target = r[ti].replace("-human", "")
        libs[int(r[0])] = {"target": target, "cell": r[bi]}
    return libs

def arm(libs, target, cell):
    return sorted(k for k, v in libs.items() if v["target"] == target and v["cell"] == cell)

def controls(libs, cell):
    return sorted(k for k, v in libs.items()
                  if v["target"] == "Non-specific target control" and v["cell"] == cell)
