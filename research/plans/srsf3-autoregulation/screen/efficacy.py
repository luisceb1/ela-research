"""Pre-registered knockdown-efficacy control: identify the HDGFL2 cryptic junction data-driven as the
unannotated junction with the largest control -> TARDBP-knockdown increase, then report its support."""
import json, statistics as st, sys
sys.path.insert(0, ".")
import snap, roles

CHROM, A, B = "chr19", 4472297, 4502207  # NCBI Gene 84717, GRCh38.p14 NC_000019.10
txt = snap.fetch("encode1159", CHROM, A - 60, B + 60)
L = roles.load()
kd = {c: roles.arm(L, "TARDBP", c) for c in ("HepG2", "K562")}
ct = {c: roles.controls(L, c) for c in ("HepG2", "K562")}

cands = []
for s, e, strand, ann, motif, smp in snap.records(txt):
    if ann:                      # unannotated only, as pre-specified
        continue
    row = {"start": s, "end": e, "strand": strand, "motif": motif}
    for c in ("HepG2", "K562"):
        row[c + "_kd_mean"] = st.mean([smp.get(r, 0) for r in kd[c]])
        row[c + "_ct_mean"] = st.mean([smp.get(r, 0) for r in ct[c]])
        row[c + "_kd_pos"] = sum(smp.get(r, 0) > 0 for r in kd[c])
        row[c + "_ct_pos"] = sum(smp.get(r, 0) > 0 for r in ct[c])
    row["gain"] = ((row["HepG2_kd_mean"] - row["HepG2_ct_mean"])
                   + (row["K562_kd_mean"] - row["K562_ct_mean"]))
    cands.append(row)

cands.sort(key=lambda r: -r["gain"])
print("unannotated junctions in HDGFL2 locus:", len(cands))
print("\ntop 5 by combined control->knockdown gain:")
for r in cands[:5]:
    print("  chr19:%d-%d %s %s gain=%.1f | HepG2 kd %.1f (%d/2 pos) vs ctrl %.2f (%d/49) "
          "| K562 kd %.1f (%d/6) vs ctrl %.2f (%d/58)"
          % (r["start"], r["end"], r["strand"], r["motif"], r["gain"],
             r["HepG2_kd_mean"], r["HepG2_kd_pos"], r["HepG2_ct_mean"], r["HepG2_ct_pos"],
             r["K562_kd_mean"], r["K562_kd_pos"], r["K562_ct_mean"], r["K562_ct_pos"]))
json.dump(cands[:20], open("efficacy_candidates.json", "w"), indent=1)
