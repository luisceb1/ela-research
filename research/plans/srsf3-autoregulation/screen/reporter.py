"""P1/P2: SRSF3 poison-exon PSI in ENCODE shRNA libraries, placed against the
cell-line-matched non-specific-target control distribution (pre-registered 2026-12-16)."""
import json, statistics as st, sys
sys.path.insert(0, ".")
import snap, roles

ev = json.load(open("events.json"))["SRSF3_poison"]
txt = snap.fetch("encode1159", ev["chr"],
                 min(ev["up"][0], ev["skip"][0]) - 60, max(ev["dn"][1], ev["skip"][1]) + 60)
U, D, S = snap.exact(txt, *ev["up"]), snap.exact(txt, *ev["dn"]), snap.exact(txt, *ev["skip"])
L = roles.load()
P = snap.psi(U, D, S, L.keys())

def central95(vals):
    v = sorted(vals); n = len(v)
    return v[int(0.025 * n)], v[int(0.975 * n)]

out = {}
for cell in ("HepG2", "K562"):
    ctrl = [P[r] for r in roles.controls(L, cell) if P.get(r) is not None]
    lo, hi = central95(ctrl)
    out[cell] = {"n_control": len(ctrl), "control_median": round(st.median(ctrl), 4),
                 "control_p2.5": round(lo, 4), "control_p97.5": round(hi, 4), "arms": {}}
    print("\n=== %s: %d controls, median PSI %.4f, central 95%% [%.4f, %.4f]"
          % (cell, len(ctrl), st.median(ctrl), lo, hi))
    for target in ("SRSF3", "TARDBP", "SRSF7"):
        a = roles.arm(L, target, cell)
        if not a:
            continue
        rec = []
        for r in a:
            v = P.get(r)
            if v is None:
                rec.append({"rail": r, "psi": None, "outside": None})
                print("  %-7s %d  PSI not measurable (denominator < 20)" % (target, r))
            else:
                outside = v < lo or v > hi
                rec.append({"rail": r, "psi": round(v, 4), "outside": outside})
                print("  %-7s %d  PSI %.4f  %s" % (target, r, v, "OUTSIDE central 95%" if outside else "inside"))
        out[cell]["arms"][target] = rec
json.dump(out, open("reporter_results.json", "w"), indent=1)
