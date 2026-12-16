"""Pre-test 2: compare this project's frozen STMN2/UNC13A junction contract with the coordinates
published in Brown et al. 2025's possible_junctions.csv (frattalab/junction_explorer).
Zero cost. Public data only."""
import csv, hashlib, json

OURS = json.load(open("../../research/plans/three-pilot-expansion/junctions.json"))
SRC = "brown_possible_junctions.csv"
print("our contract convention:", OURS["convention"])
print("brown file sha256:", hashlib.sha256(open(SRC, "rb").read()).hexdigest()[:16], "\n")

brown = {}
for r in csv.DictReader(open(SRC)):
    g = r["gene_name"]
    if g not in ("STMN2", "UNC13A"):
        continue
    c = r["junction_coords"]
    chrom, rng = c.split(":")
    s, e = (int(x) for x in rng.split("-"))
    brown.setdefault(g, {}).setdefault((chrom, s, e), set()).add(r["group"])

ours = []
for gene, d in OURS["targets"].items():
    for key, v in d.items():
        if isinstance(v, dict) and "start" in v:
            ours.append((gene, key, v["chrom"], v["start"], v["end"]))

print("%-8s %-14s %-26s %-26s %s" % ("gene", "event", "ours (STAR intron)", "closest in Brown", "offset"))
rows = []
for gene, key, chrom, s, e in ours:
    best, bestd = None, None
    for (bc, bs, be) in brown.get(gene, {}):
        if bc != chrom:
            continue
        d = abs(bs - s) + abs(be - e)
        if bestd is None or d < bestd:
            best, bestd = (bc, bs, be), d
    if best is None:
        print("%-8s %-14s %-26s %-26s %s" % (gene, key, "%s:%d-%d" % (chrom, s, e), "none", "-"))
        continue
    off = "start %+d, end %+d" % (best[1] - s, best[2] - e)
    print("%-8s %-14s %-26s %-26s %s" % (gene, key, "%s:%d-%d" % (chrom, s, e),
                                         "%s:%d-%d" % best, off))
    rows.append({"gene": gene, "event": key, "ours": "%s:%d-%d" % (chrom, s, e),
                 "brown": "%s:%d-%d" % best, "start_offset": best[1] - s,
                 "end_offset": best[2] - e, "brown_groups": sorted(brown[gene][best])})
json.dump(rows, open("coordinate_comparison.json", "w"), indent=1)

offs = {(r["start_offset"], r["end_offset"]) for r in rows}
print("\ndistinct (start,end) offsets across all compared events:", sorted(offs))
print("interpretation: a single systematic convention difference, not a disagreement about which"
      "\njunction the event is, if that set has exactly one member.")
