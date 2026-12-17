"""Pre-registered test (17 Dec 2026): are the STMN2-zero calls behind the
AARS_2 18/47 vs 0/44 observation informative enough to call AARS1 signal
'STMN2-independent'?

Runs locally on the private Newton/Genentech TSV, which must never be
committed. Prints AGGREGATE counts only; no per-sample value is written.

Columns are passed explicitly because the private schema is not in this
repository:  --group COL --als VALUE --stmn2-cryptic COL --stmn2-canonical COL
             --aars-j1 COL --aars-j2 COL --aars-skip COL
"""
import argparse, csv, statistics, sys

ALPHA = 0.05

def ub_zero(n):
    """One-sided 95% upper bound on a fraction after 0 of n informative reads."""
    return 1.0 if n == 0 else 1 - ALPHA ** (1 / n)

def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("tsv")
    if "--list-columns" in (argv if argv is not None else sys.argv[1:]):
        with open(sys.argv[1] if argv is None else argv[0]) as f:
            print("\n".join(f.readline().rstrip("\n").split("\t")))  # header only, no values
        return
    for k in ("group", "als", "stmn2_cryptic", "stmn2_canonical", "aars_j1", "aars_j2", "aars_skip"):
        p.add_argument("--" + k.replace("_", "-"), required=True)
    a = p.parse_args(argv)
    rows = list(csv.DictReader(open(a.tsv), delimiter="\t"))
    for c in (a.group, a.stmn2_cryptic, a.stmn2_canonical, a.aars_j1, a.aars_j2, a.aars_skip):
        if c not in rows[0]:
            sys.exit(f"missing column {c!r}")
    groups = {}
    for r in rows:
        groups[r[a.group]] = groups.get(r[a.group], 0) + 1
    if a.als not in groups:
        sys.exit("no rows with that ALS label; group values and counts: " + repr(groups))
    num = lambda v: int(round(float(v)))  # counts may be written as 3 or 3.0
    als = []
    for r in rows:
        if r[a.group] != a.als:
            continue
        sc, sn = num(r[a.stmn2_cryptic]), num(r[a.stmn2_canonical])
        am = (num(r[a.aars_j1]) + num(r[a.aars_j2])) / 2
        ak = num(r[a.aars_skip])
        als.append(dict(s_frac=sc / (sc + sn) if sc + sn else None, s_n=sc + sn, s_zero=sc == 0,
                        a_frac=am / (am + ak) if am + ak else 0.0))
    # Calibration: STMN2/AARS1 fraction ratio in ALS profiles where both are detected.
    both = [r["s_frac"] / r["a_frac"] for r in als if not r["s_zero"] and r["s_frac"] and r["a_frac"] > 0]
    if len(both) < 10:
        sys.exit(f"only {len(both)} co-detected ALS profiles: calibration not admissible (pre-registered minimum 10)")
    k = statistics.median(both)
    target = [r for r in als if r["s_zero"] and r["a_frac"] > 0]
    informative = sum(ub_zero(r["s_n"]) < k * r["a_frac"] for r in target)
    print(f"group_counts\t{groups}")
    print(f"co_detected_ALS_for_calibration\t{len(both)}")
    print(f"median_STMN2_over_AARS1_fraction_ratio\t{k:.3f}")
    print(f"ALS_STMN2_zero_AARS1_positive\t{len(target)}")
    print(f"of_which_STMN2_zero_informative\t{informative}")
    if not target:
        verdict = "no target profiles"
    elif informative * 2 > len(target):
        verdict = "STMN2 zeros mostly informative: 'AARS1 signal where STMN2 is absent' survives this test"
    else:
        verdict = "STMN2 zeros mostly uninformative: the 18/47 is compatible with STMN2 under-sampling; drop the complementarity reading"
    print(f"verdict\t{verdict}")

if __name__ == "__main__":
    main()
