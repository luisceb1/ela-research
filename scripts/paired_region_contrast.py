"""Paired cervical-vs-lumbar contrast for STMN2 S0 and AARS1 cryptic junctions.

Offline analysis only, standard library only. Inputs are per-library junction
counts taken from verified STAR SJ.out.tab tables; the private inventory
(donor/region/run/batch) is passed by path and must never be committed.

Stages are deliberately separate so cryptic counts stay hidden during selection:
  qc     columns id,region,run,SB,AB only (canonical junctions); returns evaluable pairs
  final  adds S0,AL,AR; one primary definition plus labelled sensitivities
"""

import argparse
import csv
import math

SB_MIN, AB_MIN = 30, 100
QC_PAIR_THRESHOLD = 7
REGIONS = ("cervical", "lumbar")
KEYS = ("id", "region", "run")
PRIMARY = (1, 1)
SENSITIVITY = [(2, 1), (1, 2), (2, 2)]


def _count(value):
    try:
        x = float(value)
    except (TypeError, ValueError):
        raise ValueError("missing or invalid count") from None
    if not math.isfinite(x) or x < 0 or x != int(x):
        raise ValueError("missing or invalid count")
    return int(x)


def _load(counts, inventory, batches, cols):
    inv = [r for r in inventory if str(r["batch"]) in {str(b) for b in batches}]
    if any(set(r) != set(KEYS) | set(cols) for r in counts):
        raise ValueError("columns")
    index = {}
    for r in counts:
        key = tuple(r[k] for k in KEYS)
        if key in index:
            raise ValueError("size")
        index[key] = r
    if len(counts) != len(inv) or len(index) != len(inv):
        raise ValueError("size")
    rows = []
    for r in inv:
        key = tuple(r[k] for k in KEYS)
        if key not in index:
            raise ValueError("identity")
        row = dict(zip(KEYS, key))
        row.update({c: _count(index[key][c]) for c in cols})
        rows.append(row)
    by_donor = {}
    for r in rows:
        by_donor.setdefault(r["id"], []).append(r["region"])
    if any(sorted(v) != sorted(REGIONS) for v in by_donor.values()):
        raise ValueError("each donor needs exactly one library per region")
    return rows


def evaluable(rows):
    donors = {}
    for r in rows:
        donors[r["id"]] = donors.get(r["id"], True) and r["SB"] >= SB_MIN and r["AB"] >= AB_MIN
    return donors


def qc(counts, inventory):
    ok = evaluable(_load(counts, inventory, [1], ["SB", "AB"]))
    n = sum(ok.values())
    return {"evaluable": n, "pairs": len(ok), "proceed": n >= QC_PAIR_THRESHOLD}


def _tail_le(k, n, p):
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))


def exact_p(l, n):
    """Two-sided exact binomial p at 0.5 (symmetric): 2 * P(X <= min(l, n - l))."""
    return min(1.0, 2 * _tail_le(min(l, n - l), n, 0.5))


def clopper_pearson(k, n, alpha=0.05):
    return _cp_lower(k, n, alpha), _cp_upper(k, n, alpha)


def _bisect(f, target, increasing):
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if (f(mid) < target) == increasing:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _cp_lower(k, n, alpha):
    if k == 0:
        return 0.0
    # P(X >= k | p) increases with p; solve P(X >= k) = alpha / 2.
    return _bisect(lambda p: 1 - _tail_le(k - 1, n, p), alpha / 2, True)


def _cp_upper(k, n, alpha):
    if k == n:
        return 1.0
    # P(X <= k | p) decreases with p; solve P(X <= k) = alpha / 2.
    return _bisect(lambda p: _tail_le(k, n, p), alpha / 2, False)


def contrast(rows, s, a):
    positive = {}
    for r in rows:
        positive[(r["id"], r["region"])] = r["S0"] >= s and r["AL"] >= a and r["AR"] >= a
    donors = sorted({r["id"] for r in rows})
    c = sum(positive[(d, "cervical")] and not positive[(d, "lumbar")] for d in donors)
    l = sum(positive[(d, "lumbar")] and not positive[(d, "cervical")] for d in donors)
    both = sum(positive[(d, "cervical")] and positive[(d, "lumbar")] for d in donors)
    out = dict(
        s0_min=s, arm_min=a, n=len(donors), only_cervical=c, only_lumbar=l, both=both,
        neither=len(donors) - c - l - both,
        diff_lumbar_minus_cervical=(l - c) / len(donors) if donors else float("nan"),
        p_exact=None, ci95=None,
    )
    if c + l:
        out["p_exact"] = exact_p(l, c + l)
        out["ci95"] = clopper_pearson(l, c + l)
    return out


def _median(values):
    v = sorted(values)
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2


def final(counts, inventory):
    rows = _load(counts, inventory, [1, 2, 3, 4], ["SB", "AB", "S0", "AL", "AR"])
    ok = evaluable(rows)
    kept = [r for r in rows if ok[r["id"]]]
    depth = {
        g: {c: _median([r[c] for r in kept if r["region"] == g]) for c in ("SB", "AB")}
        for g in REGIONS
        if any(r["region"] == g for r in kept)
    }
    return {
        "evaluable": sum(ok.values()),
        "pairs": len(ok),
        "primary": contrast(kept, *PRIMARY),
        "sensitivity": [contrast(kept, s, a) for s, a in SENSITIVITY],
        "median_canonical_depth_by_region": depth,
    }


def _read(path):
    with open(path, newline="") as stream:
        return list(csv.DictReader(stream))


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["qc", "final"])
    p.add_argument("counts")
    p.add_argument("--inventory", required=True)
    a = p.parse_args(argv)
    inv, cnt = _read(a.inventory), _read(a.counts)
    res = qc(cnt, inv) if a.mode == "qc" else final(cnt, inv)
    print(res)
    return res


if __name__ == "__main__":
    main()
