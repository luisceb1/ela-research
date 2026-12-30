"""Audit sample means and labelled rows in the open Trautwig v2 workbook."""
import argparse
import csv
import hashlib
from itertools import product
from pathlib import Path
from statistics import mean, median
import openpyxl
import numpy as np
from scipy import stats

SHA = "2378b8446268e0b8240eaec03c2813ab66f49473877aad08a1cabc2580635522"
IDS = dict(AARS1="AARS|P49588", WARS1="WARS|P23381", DNM1="DNM1|Q05193",
           HDGFL2="HDGFL2|Q7Z4V5", AKAP12="AKAP12|Q02952",
           TUBB4B="TUBB4B|P68371", TARDBP="TARDBP|Q13148")
ROLES = {"AARS1": "index", "WARS1": "comparator", "DNM1": "example",
         "HDGFL2": "example", "TARDBP": "control"}
FAMILY = "AARS CARS DARS EPRS FARSA FARSB GARS HARS IARS KARS LARS MARS NARS QARS RARS SARS TARS VARS WARS YARS".split()
LABELS = {
    "DNM1": "|crypticDNM1_1",
    "HDGFL2": "|crypticHDGFL2_10;crypticHDGFL2_3;crypticHDGFL2_9",
}
PANEL = list(ROLES)[:4]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def change(d):
    return 100 * (2**d - 1)


def evaluate(vals):
    require(len(vals) == 8 and np.isfinite(vals).all(), "Expected eight finite means")
    kd, ctl = list(vals[:4]), list(vals[4:])
    diff = mean(kd) - mean(ctl)
    loo = [mean(kd[:i] + kd[i+1:]) - mean(ctl[:j] + ctl[j+1:])
           for i, j in product(range(4), repeat=2)]
    sep = "KD>CTL" if min(kd) > max(ctl) else "KD<CTL" if max(kd) < min(ctl) else "overlap"
    return diff, min(loo), max(loo), sep


def read(sheet, minutes):
    rows = iter(sheet.values)
    next(rows)
    header = next(rows)
    expected = [f"{g}0{i}" + (".AVG" if minutes == 5 else "")
                for g in ("KD", "CTL") for i in range(1, 5)]
    require(list(header) == ["GENE|Uniprot", *expected], "Column mismatch")
    data = {}
    for key, *v in rows:
        require(key and key not in data, "Missing or duplicate key")
        require(all(isinstance(x, (int, float)) and np.isfinite(x) for x in v), "Invalid abundance")
        data[key] = v
    require(len(data) == {5: 5408, 30: 7392}[minutes], "Unexpected row count")
    require(evaluate(data[IDS["TARDBP"]])[0] < 0, "Control failed")
    return data


def write(folder, name, headers, rows):
    with (folder / name).open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(headers.split())
        out.writerows(rows)


def run(file, output):
    require(hashlib.sha256(file.read_bytes()).hexdigest() == SHA, "Wrong workbook version")
    book = openpyxl.load_workbook(file, read_only=True, data_only=True)
    data = {n: read(book[f"{i}-{n} min iNeurons"], n) for n, i in [(30, 11), (5, 10)]}
    keys = {row[0] for row in book["6-List of CE harboring genes"].iter_rows(min_row=3, values_only=True) if row[0]}
    book.close()
    keys.discard(IDS["AARS1"])
    shared = keys.intersection(*data.values())
    ordinary, labelled, context, family = [], [], [], []
    stable = {g: True for g in PANEL}
    for n, tab in data.items():
        values = np.asarray(list(tab.values()), dtype=float)
        effects = {k: mean(v[:4]) - mean(v[4:]) for k, v in tab.items()}
        p = stats.ttest_ind(values[:, :4], values[:, 4:], axis=1, equal_var=True).pvalue
        require(np.isfinite(p).all(), "Undefined t test")
        q = dict(zip(tab, stats.false_discovery_control(p, method="bh")))
        for g, k in IDS.items():
            d, low, high, sep = evaluate(tab[k])
            ordinary.append([g, ROLES.get(g,"context"), n, k, f"{d:.6f}", f"{change(d):.2f}",
                             f"{change(low):.2f}", f"{change(high):.2f}", sep, f"{q[k]:.6g}"])
            if g in PANEL:
                stable[g] &= bool(d < 0 and high < 0)
                alias = k.split("|")[0]
                hits = [key for key in tab if any("cryptic"+s+"_" in key for s in {alias, g})]
                require(not hits or hits == [LABELS.get(g)], "Unexpected cryptic key")
                labelled.append([g, n, hits[0] if hits else "NA",
                                 evaluate(tab[hits[0]])[3] if hits else "unassessed"])
        for kind, pool in [("available", keys.intersection(tab)), ("common", shared)]:
            v = [effects[k] for k in pool]
            count = sum(x <= effects[IDS["AARS1"]] for x in v)
            context.append([n, kind, len(v), count, f"{100*count/len(v):.2f}", f"{change(median(v)):.2f}"])
        fam = sorted((d, k) for k,d in effects.items() if k.split("|")[0] in FAMILY)
        require(len(fam) == len({k.split("|")[0] for _,k in fam}) == 20, "Family mismatch")
        for i, (d,k) in enumerate(fam, 1):
            family.append([n, i, k, f"{change(d):.2f}"])
    output.mkdir(exist_ok=True, parents=True)
    write(output,"ordinary.tsv","gene role min key log2KD_CTL pct omit_min_pct omit_max_pct separation BH",ordinary)
    write(output,"labels.tsv","gene min grouped_key separation",labelled)
    write(output,"context.tsv","min population n at_least_as_low pct median_change_pct",context)
    write(output,"family.tsv","min rank key pct",family)
    write(output,"decision.tsv","gene consistent_decrease",[(g, int(v)) for g,v in stable.items()])
    print("Reject abundance requirement" if not all(stable[g] for g in ("DNM1","HDGFL2"))
          else "Rule unvalidated")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("workbook", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    run(args.workbook, args.output)
