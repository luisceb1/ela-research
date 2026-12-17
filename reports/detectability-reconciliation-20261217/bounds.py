"""Per-library one-sided 95% upper bounds on a junction-usage fraction when
zero (or few) informative reads support it. Exact Clopper-Pearson; no data
beyond the in-repository count tables are read.

Informative reads for a fraction = cryptic + competing (canonical/skip) reads.
For x = 0 the bound reduces to 1 - alpha**(1/n). Reads are treated as
independent draws, which real libraries (PCR duplicates, degradation,
mapping) violate, so these are optimistic lower limits on uncertainty.
"""
import csv, sys
from math import comb

ALPHA = 0.05
src = sys.argv[1]
rows = list(csv.DictReader(open(src), delimiter="\t"))
by = {}
for r in rows:
    by.setdefault((r["run"], r["gene"]), {})[r["junction"]] = int(r["unique_reads"])

def binom_cdf(x, n, p):
    return sum(comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(x + 1))

def ub(x, n):
    """Exact one-sided Clopper-Pearson upper bound: p with P(X<=x | n,p) = alpha."""
    if n == 0:
        return 1.0
    if x == 0:
        return 1 - ALPHA ** (1 / n)
    lo, hi = x / n, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if binom_cdf(x, n, mid) > ALPHA else (lo, mid)
    return hi

print("run\tgene\tsignal_reads\tcompeting_reads\tobserved_fraction\tupper95_one_sided")
for (run, gene), j in sorted(by.items()):
    if gene == "STMN2":
        x, comp = j["cryptic"], j["canonical"]
    elif gene == "AARS1":  # floor of mean of the two cryptic edges vs skip (Newton VF form)
        x, comp = (j["cryptic_j1"] + j["cryptic_j2"]) // 2, j["skip_j3"]
    else:  # UNC13A: floor of mean of the two cryptic edges vs canonical skip
        x, comp = (j["cryptic_up"] + j["cryptic_down"]) // 2, j["canonical_skip"]
    n = x + comp
    print(f"{run}\t{gene}\t{x}\t{comp}\t{x/n:.4f}\t{ub(x, n):.4f}")
