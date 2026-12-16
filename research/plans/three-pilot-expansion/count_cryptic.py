"""Offline counter for STMN2/UNC13A cryptic and canonical splice junctions.

Reads a STAR SJ.out.tab (optionally gzipped) and the frozen junction coordinates
in junctions.json, and reports uniquely-mapping (and multimapping) read support at
each target junction. No network, no private data: it operates on a STAR output file
that the pilot worker already produces. Intended to replace the manual grep used in
the first three-library run so the expansion counts STMN2 and UNC13A identically for
every library.

Usage:
    python count_cryptic.py SJ.out.tab[.gz] [junctions.json]

STAR SJ.out.tab columns (1-based): 1 chrom, 2 intron_start, 3 intron_end,
4 strand(0/1/2), 5 motif, 6 annotated(0/1), 7 uniq_reads, 8 multi_reads, 9 max_overhang.
"""
import sys, gzip, json, os


def _open(path):
    return gzip.open(path, "rt") if path.endswith(".gz") else open(path)


def load_targets(path):
    with open(path) as fh:
        return json.load(fh)["targets"]


def index_sj(path):
    """Map (chrom, start, end) -> dict with uniq, multi, motif, annotated, overhang."""
    idx = {}
    with _open(path) as fh:
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if len(f) < 9:
                continue
            try:
                key = (f[0], int(f[1]), int(f[2]))
            except ValueError:
                continue
            idx[key] = {
                "uniq": int(f[6]), "multi": int(f[7]),
                "motif": int(f[4]), "annotated": int(f[5]), "overhang": int(f[8]),
            }
    return idx


def _get(idx, j):
    hit = idx.get((j["chrom"], j["start"], j["end"]))
    return hit or {"uniq": 0, "multi": 0, "motif": None, "annotated": None, "overhang": 0}


def count(sj_path, targets):
    idx = index_sj(sj_path)
    out = {}
    for gene, spec in targets.items():
        g = {}
        if "cryptic" in spec:                      # STMN2-style single cryptic junction
            g["cryptic"] = _get(idx, spec["cryptic"])
        for side in ("cryptic_up", "cryptic_down"):  # UNC13A-style flanking junctions
            if side in spec:
                g[side] = _get(idx, spec[side])
        if "canonical" in spec:
            g["canonical"] = _get(idx, spec["canonical"])
        # a single scalar cryptic support per gene: the cryptic junction (STMN2) or the
        # weaker of the two flanking cryptic junctions (UNC13A inclusion needs both)
        if "cryptic" in g:
            g["cryptic_uniq"] = g["cryptic"]["uniq"]
        elif "cryptic_up" in g and "cryptic_down" in g:
            g["cryptic_uniq"] = min(g["cryptic_up"]["uniq"], g["cryptic_down"]["uniq"])
        out[gene] = g
    return out


def main(argv):
    if not argv:
        print(__doc__); return 2
    sj = argv[0]
    jp = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(__file__), "junctions.json")
    res = count(sj, load_targets(jp))
    for gene, g in res.items():
        parts = []
        for k in ("cryptic", "cryptic_up", "cryptic_down", "canonical"):
            if k in g:
                parts.append(f"{k}={g[k]['uniq']}/{g[k]['multi']}")
        print(f"{gene}\tcryptic_uniq={g.get('cryptic_uniq')}\t" + "  ".join(parts))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
