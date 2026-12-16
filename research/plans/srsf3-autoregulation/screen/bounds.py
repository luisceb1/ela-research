"""Where the knockdown libraries sit in the control distribution, and what size of shift this
design could have excluded. Reported because a null needs a bound, not just a p-value."""
import json, statistics as st, sys
sys.path.insert(0, ".")
import snap, roles

ev = json.load(open("events.json"))["SRSF3_poison"]
txt = snap.fetch("encode1159", ev["chr"], min(ev["up"][0], ev["skip"][0]) - 60, max(ev["dn"][1], ev["skip"][1]) + 60)
L = roles.load()
P = snap.psi(snap.exact(txt, *ev["up"]), snap.exact(txt, *ev["dn"]), snap.exact(txt, *ev["skip"]), L.keys())

def pct(vals, x):
    v = sorted(vals)
    return 100.0 * sum(1 for y in v if y <= x) / len(v)

out = {}
for cell, arms in (("HepG2", (("SRSF3", None), ("TARDBP", None), ("SRSF7", None))),
                   ("K562", (("TARDBP", None), ("SRSF7", None)))):
    ctrl = [P[r] for r in roles.controls(L, cell) if P.get(r) is not None]
    med = st.median(ctrl)
    print("\n=== %s  control median %.4f  n=%d" % (cell, med, len(ctrl)))
    out[cell] = {"control_median": round(med, 4), "n_control": len(ctrl), "libs": {}}
    for target, _ in arms:
        for r in roles.arm(L, target, cell):
            v = P.get(r)
            if v is None:
                continue
            print("  %-7s %d  PSI %.4f  ratio to control median %.2fx  control percentile %.1f"
                  % (target, r, v, v / med, pct(ctrl, v)))
            out[cell]["libs"][str(r)] = {"target": target, "psi": round(v, 4),
                                         "ratio_to_median": round(v / med, 3),
                                         "control_percentile": round(pct(ctrl, v), 1)}
    lo, hi = sorted(ctrl)[int(0.025 * len(ctrl))], sorted(ctrl)[int(0.975 * len(ctrl))]
    out[cell]["excluded_shift"] = {"below_ratio": round(lo / med, 3), "above_ratio": round(hi / med, 3)}
    print("  -> a single library is called shifted only below %.2fx or above %.2fx the control median"
          % (lo / med, hi / med))
json.dump(out, open("bounds.json", "w"), indent=1)
