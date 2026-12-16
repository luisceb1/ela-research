"""POST-HOC, NOT PRE-REGISTERED. Quantifies the directional tendency noticed after the
pre-registered test had already failed. Reported as exploratory only."""
import json, random, statistics as st, sys
sys.path.insert(0, ".")
import snap, roles

ev = json.load(open("events.json"))["SRSF3_poison"]
txt = snap.fetch("encode1159", ev["chr"], min(ev["up"][0], ev["skip"][0]) - 60, max(ev["dn"][1], ev["skip"][1]) + 60)
L = roles.load()
P = snap.psi(snap.exact(txt, *ev["up"]), snap.exact(txt, *ev["dn"]), snap.exact(txt, *ev["skip"]), L.keys())

def perm_p(a, b, iters=200000, seed=20261216):
    """Two-sided permutation test on the difference of medians."""
    rng = random.Random(seed)
    pool = a + b
    obs = abs(st.median(a) - st.median(b))
    hits = 0
    for _ in range(iters):
        rng.shuffle(pool)
        if abs(st.median(pool[:len(a)]) - st.median(pool[len(a):])) >= obs:
            hits += 1
    return (hits + 1) / (iters + 1)

out = {}
for cell in ("K562", "HepG2"):
    ctrl = [P[r] for r in roles.controls(L, cell) if P.get(r) is not None]
    med = st.median(ctrl)
    for target in ("TARDBP", "SRSF7"):
        arm = [P[r] for r in roles.arm(L, target, cell) if P.get(r) is not None]
        if not arm:
            continue
        below = sum(v < med for v in arm)
        p = perm_p(list(arm), list(ctrl))
        out["%s_%s" % (cell, target)] = {"n": len(arm), "median_arm": round(st.median(arm), 4),
                                         "median_control": round(med, 4),
                                         "below_control_median": "%d/%d" % (below, len(arm)),
                                         "permutation_p_two_sided": round(p, 5)}
        print("%-6s %-7s n=%d  arm median %.4f vs control %.4f  below median %d/%d  perm p=%.4f"
              % (cell, target, len(arm), st.median(arm), med, below, len(arm), p))
json.dump(out, open("posthoc.json", "w"), indent=1)
print("\nNOTE: post-hoc. Not pre-registered, no multiple-testing control, libraries within a cell")
print("line are not independent preparations. Does not change the pre-registered verdict.")
