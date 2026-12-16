"""Per-library support for the HDGFL2 cryptic-exon candidate pair, with the annotated skipping
junction, and the SRSF3 reporter PSI alongside it."""
import json, statistics as st, sys
sys.path.insert(0, ".")
import snap, roles

CHROM = "chr19"
txt = snap.fetch("encode1159", CHROM, 4472297 - 60, 4502207 + 60)
L = roles.load()
# candidate cryptic exon chr19:4492015-4492152 (138 bp) implied by the two junctions below
UP, DN = (4491836, 4492014), (4492153, 4493702)
up = snap.exact(txt, *UP); dn = snap.exact(txt, *DN)
# find the annotated junction spanning the same flanks (skipping)
sk = {}
skcoord = None
for s, e, strand, ann, motif, smp in snap.records(txt):
    if s == UP[0] and e == DN[1]:
        sk, skcoord, skann = smp, (s, e), ann
print("skipping junction chr19:%d-%d annotated=%s, libraries=%d"
      % (skcoord[0], skcoord[1], bool(skann), len(sk)) if skcoord else "no skipping junction found")

ev = json.load(open("events.json"))["SRSF3_poison"]
stxt = snap.fetch("encode1159", ev["chr"], min(ev["up"][0], ev["skip"][0]) - 60, max(ev["dn"][1], ev["skip"][1]) + 60)
SP = snap.psi(snap.exact(stxt, *ev["up"]), snap.exact(stxt, *ev["dn"]), snap.exact(stxt, *ev["skip"]), L.keys())

rows = []
for cell in ("HepG2", "K562"):
    print("\n=== %s" % cell)
    for label, libs in (("TARDBP-KD", roles.arm(L, "TARDBP", cell)), ("control", roles.controls(L, cell))):
        tot_u = tot_d = tot_s = npos = 0
        for r in libs:
            u, d, s = up.get(r, 0), dn.get(r, 0), sk.get(r, 0)
            tot_u += u; tot_d += d; tot_s += s
            if u + d > 0: npos += 1
            if label == "TARDBP-KD":
                rows.append({"cell": cell, "rail": r, "cryptic_up": u, "cryptic_dn": d,
                             "skip": s, "srsf3_psi": SP.get(r)})
                print("  %d  cryptic up=%-4d dn=%-4d skip=%-5d  SRSF3 poison PSI=%s"
                      % (r, u, d, s, ("%.4f" % SP[r]) if SP.get(r) is not None else "NA"))
        print("  [%s] n=%d, libraries with any cryptic read: %d, summed up/dn/skip = %d/%d/%d"
              % (label, len(libs), npos, tot_u, tot_d, tot_s))
json.dump(rows, open("efficacy_detail.json", "w"), indent=1)
