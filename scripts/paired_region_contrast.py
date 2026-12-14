"""Paired cervical-vs-lumbar contrast for STMN2 S0 and AARS1 cryptic junctions.

Offline analysis only. Inputs are per-library junction counts taken from verified
STAR SJ.out.tab tables; the private inventory (donor/region/run) is passed by path
and must never be committed.

Stages are deliberately separate so cryptic counts stay hidden during selection:
  qc     columns id,region,run,SB,AB only (canonical junctions); returns evaluable pairs
  final  adds S0,AL,AR; one primary definition plus labelled sensitivities
"""

import argparse
import sys

import numpy as np
import pandas as pd
from scipy.stats import binomtest

SB_MIN, AB_MIN = 30, 100
QC_PAIR_THRESHOLD = 7
REGIONS = ("cervical", "lumbar")
KEYS = ["id", "region", "run"]
PRIMARY = (1, 1)
SENSITIVITY = [(2, 1), (1, 2), (2, 2)]


def _load(counts, inventory, batches, cols):
    inv = inventory[inventory.batch.isin(batches)]
    if set(counts.columns) != set(KEYS + cols):
        raise ValueError("columns")
    if len(counts) != len(inv) or counts.duplicated(KEYS).any():
        raise ValueError("size")
    m = inv[KEYS].merge(counts, on=KEYS, validate="one_to_one")
    if len(m) != len(inv):
        raise ValueError("identity")
    if (m.groupby("id").region.apply(lambda s: set(s) != set(REGIONS))).any():
        raise ValueError("each donor needs exactly one library per region")
    for c in cols:
        v = pd.to_numeric(m[c], errors="raise")
        if v.isna().any() or ((v < 0) | (v % 1 != 0)).any():
            raise ValueError("missing or invalid count")
        m[c] = v.astype(int)
    return m


def evaluable(m):
    ok = ((m.SB >= SB_MIN) & (m.AB >= AB_MIN)).groupby(m.id).all()
    return ok


def qc(counts, inventory):
    m = _load(counts, inventory, [1], ["SB", "AB"])
    ok = evaluable(m)
    n, total = int(ok.sum()), len(ok)
    return {"evaluable": n, "pairs": total, "proceed": n >= QC_PAIR_THRESHOLD}


def contrast(m, s, a):
    co = (m.S0 >= s) & (m.AL >= a) & (m.AR >= a)
    z = (
        m.assign(co=co)
        .pivot(index="id", columns="region", values="co")
        .reindex(columns=list(REGIONS))
        .astype(bool)
    )
    c = int((z.cervical & ~z.lumbar).sum())
    l = int((~z.cervical & z.lumbar).sum())
    out = dict(
        s0_min=s, arm_min=a, n=len(z), only_cervical=c, only_lumbar=l,
        both=int((z.cervical & z.lumbar).sum()),
        neither=int((~z.cervical & ~z.lumbar).sum()),
        diff_lumbar_minus_cervical=(l - c) / len(z) if len(z) else float("nan"),
        p_exact=None, ci95=None,
    )
    if c + l:
        t = binomtest(l, c + l, 0.5)
        out["p_exact"] = t.pvalue
        out["ci95"] = tuple(t.proportion_ci())
    return out


def final(counts, inventory):
    m = _load(counts, inventory, [1, 2, 3, 4], ["SB", "AB", "S0", "AL", "AR"])
    ok = evaluable(m)
    m = m[m.id.isin(ok[ok].index)]
    depth = (
        m.groupby("region")[["SB", "AB"]].median().to_dict("index")
    )
    return {
        "evaluable": int(ok.sum()),
        "pairs": len(ok),
        "primary": contrast(m, *PRIMARY),
        "sensitivity": [contrast(m, s, a) for s, a in SENSITIVITY],
        "median_canonical_depth_by_region": depth,
    }


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["qc", "final"])
    p.add_argument("counts")
    p.add_argument("--inventory", required=True)
    a = p.parse_args(argv)
    inv, cnt = pd.read_csv(a.inventory), pd.read_csv(a.counts)
    res = qc(cnt, inv) if a.mode == "qc" else final(cnt, inv)
    print(res)
    return res


if __name__ == "__main__":
    main()
