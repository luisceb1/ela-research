"""Check archived arithmetic with SciPy; no statistical model or resampling fit."""
import csv
import json
import math
import statistics
from pathlib import Path
from scipy.stats import t as student_t

ROOT = Path(__file__).resolve().parents[3]
K = ROOT / "reports/k26-conditional-replay-20261111"
TOL = 1e-10

def read(name):
    with (K / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def close(a, b):
    if not math.isclose(float(a), float(b), rel_tol=0, abs_tol=TOL):
        raise ValueError(f"Mismatch: {a} versus {b}")

def main():
    files = ("primary_contrasts.csv", "raw_scale_contrasts.csv",
             "leave_one_batch_out.csv", "review_posthoc_ASO_Control.csv")
    n = 0
    holm = 0
    for name in files:
        rows = read(name)
        for r in rows:
            est, se, df = (float(r[k]) for k in ("estimate", "se", "df"))
            stat = est / se
            close(stat, r["t"])
            close(2 * student_t.sf(abs(stat), df),
                  r.get("p_nominal", r.get("p_nominal_exploratory")))
            delta = se * student_t.ppf(.975, df)
            close(est - delta, r.get("ci95_low", r.get("ci95_low_pointwise")))
            close(est + delta, r.get("ci95_high", r.get("ci95_high_pointwise")))
            n += 1
        if name in files[:2]:
            if len(rows) != 2:
                raise ValueError("Unexpected Holm family size")
            prev = 0
            for i, r in enumerate(sorted(rows, key=lambda x: float(x["p_nominal"]))):
                prev = min(1, max(prev, (2-i)*float(r["p_nominal"])))
                close(prev, r["p_holm_two_contrasts"])
                holm += 1
    obs = read("observations.csv")
    groups = read("batch_condition_summaries.csv")
    if len(obs) != 89 or len({r["source_cell"] for r in obs}) != 89 or len(groups) != 9:
        raise ValueError("Unexpected observation roster")
    for r in groups:
        a = [float(o["value_nA"]) for o in obs if o["source_batch"] == r["source_batch"]
             and o["condition"] == r["condition"]]
        for x, key in [(len(a), "n"), (statistics.mean(a), "mean_nA"),
                       (statistics.median(a), "median_nA"), (statistics.stdev(a), "sd_nA")]:
            close(x, r[key])
    br = read("review_block_recovery.csv")
    a = [float(r["ASO_minus_KD_nA"]) for r in br]
    d = [float(r["Control_minus_KD_nA"]) for r in br]
    ratio = sum(a)/sum(d)
    close(ratio, read("review_ratio_summary.csv")[0]["prespecified_ratio_of_equal_block_aggregates"])
    for r, x, y in zip(br, a, d):
        close(x/y, r["block_recovery_ratio"])
        close(y/sum(d), r["weight_in_prespecified_aggregate"])
    i = json.loads((ROOT / "reports/ikegami-subtype-conditioning-20261110/results.json").read_text())
    perm = i["primary_permutation"]
    p = (perm["extreme"]+1)/(perm["iterations"]+1)
    close(p, perm["p_two_sided"])
    close(math.sqrt(p*(1-p)/(perm["iterations"]+1)), perm["monte_carlo_se"])
    close(i["estimates"]["adjusted"]-i["estimates"]["pooled"], i["adjusted_minus_pooled"])
    if sum(i["group_sizes"].values()) != 35 or (i["estimates"]["adjusted"]>0 and p<.05) != i["prediction_supported_at_alpha_0_05"]:
        raise ValueError("Ikegami decision mismatch")
    if (n, holm) != (9, 4):
        raise ValueError("Unexpected contrast roster")
    print(json.dumps({"contrasts":n, "interval_endpoints":2*n, "holm_values":holm,
                      "descriptive_groups":len(groups), "ratio":ratio,
                      "ikegami_p":p, "model_refits":0}, indent=2))

if __name__ == "__main__":
    main()
