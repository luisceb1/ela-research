"""Gene-level readout of E-MTAB-15433 (WTC11 i3 lower motor neurons, 8 control vs 8 TDP-43 KD).
Pre-registered as an addendum on 2026-12-16 before the data were downloaded.
Gene-level only: this is NOT the frozen junction reporter."""
import hashlib, itertools, json, os, statistics as st

RAW = "/tmp/claude-0/s/718300352679/scratchpad/emtab15433_raw"
CONTROL = ["control_A1_S1", "control_A2_S2", "control_A3_S3", "control_A4_S4",
           "control_B1_S5", "control_B2_S6", "control_B3_S7", "control_B4_S8"]
KD = ["tdp43kd_C1_S9", "tdp43kd_C2_S10", "tdp43kd_C3_S11", "tdp43kd_C4_S12",
      "tdp43kd_D1_S13", "tdp43kd_D2_S14", "tdp43kd_D3_S15", "tdp43kd_D4_S16"]
# Ensembl gene ids, versionless match
GENES = {"TARDBP": "ENSG00000120948", "SRSF3": "ENSG00000112081", "SRSF7": "ENSG00000115875",
         "SRSF1": "ENSG00000136450", "SRSF2": "ENSG00000161547", "SRSF5": "ENSG00000100650",
         "SRSF6": "ENSG00000124193", "SRSF11": "ENSG00000116754",
         "STMN2": "ENSG00000104435", "UNC13A": "ENSG00000130477", "HDGFL2": "ENSG00000167671"}

def load(lib):
    tpm, path = {}, os.path.join(RAW, lib + "_quant.genes.sf")
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    with open(path) as fh:
        fh.readline()
        for ln in fh:
            f = ln.split("\t")
            tpm[f[0].split(".")[0]] = float(f[3])
    return tpm, h

def exact_perm_p(a, b):
    """Exact two-sided permutation test on |median(a)-median(b)|, all C(16,8) splits."""
    pool = a + b
    obs = abs(st.median(a) - st.median(b))
    n, hits, tot = len(a), 0, 0
    for idx in itertools.combinations(range(len(pool)), n):
        s = set(idx)
        x = [pool[i] for i in idx]
        y = [pool[i] for i in range(len(pool)) if i not in s]
        tot += 1
        if abs(st.median(x) - st.median(y)) >= obs - 1e-12:
            hits += 1
    return hits / tot, tot

data, hashes = {}, {}
for lib in CONTROL + KD:
    data[lib], hashes[lib] = load(lib)
json.dump(hashes, open("input_sha256.json", "w"), indent=1)

out = {}
print("%-8s %10s %10s %7s %10s %s" % ("gene", "ctrl med", "kd med", "ratio", "exact p", "per-library KD"))
for g, eid in GENES.items():
    c = [data[l].get(eid, 0.0) for l in CONTROL]
    k = [data[l].get(eid, 0.0) for l in KD]
    mc, mk = st.median(c), st.median(k)
    p, tot = exact_perm_p(c, k)
    ratio = (mk / mc) if mc > 0 else float("nan")
    out[g] = {"ensembl": eid, "control_tpm": [round(v, 3) for v in c], "kd_tpm": [round(v, 3) for v in k],
              "control_median": round(mc, 4), "kd_median": round(mk, 4),
              "ratio_kd_over_control": round(ratio, 4), "exact_two_sided_p": round(p, 6),
              "n_splits": tot, "kd_all_below_min_control": max(k) < min(c),
              "kd_all_above_max_control": min(k) > max(c)}
    print("%-8s %10.3f %10.3f %7.3f %10.5f  %s" % (g, mc, mk, ratio, p,
          "all below controls" if max(k) < min(c) else ("all above controls" if min(k) > max(c) else "overlapping")))
json.dump(out, open("gene_results.json", "w"), indent=1)
