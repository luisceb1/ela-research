"""Minimal Snaptron junction client with on-disk caching (SRSF3 autoregulation screen)."""
import os, time, urllib.parse, urllib.request

BASE = "https://snaptron.cs.jhu.edu/%s/snaptron?regions=%s&exact=0"

def fetch(comp, chrom, a, b):
    fn = "cache/%s_%s_%d_%d.tsv" % (comp, chrom, a, b)
    if os.path.exists(fn) and os.path.getsize(fn) > 0:
        return open(fn).read()
    url = BASE % (comp, urllib.parse.quote("%s:%d-%d" % (chrom, a, b)))
    for k in range(5):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                d = r.read().decode()
            break
        except Exception:
            if k == 4:
                raise
            time.sleep(3 * 2 ** k)
    open(fn, "w").write(d)
    return d

def records(txt):
    """Yield (start, end, strand, annotated, motif, samples_dict) per junction."""
    for ln in txt.splitlines():
        if ln.startswith("DataSource") or not ln.strip():
            continue
        f = ln.split("\t")
        if len(f) < 13:
            continue
        s = {}
        for tok in f[12].split(","):
            if ":" in tok:
                r, c = tok.split(":")
                try:
                    s[int(r)] = int(c)
                except ValueError:
                    pass
        yield int(f[3]), int(f[4]), f[6], int(f[7]), f[8] + "/" + f[9], s

def exact(txt, start, end):
    for s, e, _st, _a, _m, smp in records(txt):
        if s == start and e == end:
            return smp
    return {}

def psi(up, dn, sk, rails, mindenom=20):
    """PSI = mean(up,dn)/(mean(up,dn)+skip) per rail_id; None below mindenom."""
    out = {}
    for r in rails:
        u, d, s = up.get(r, 0), dn.get(r, 0), sk.get(r, 0)
        incl = (u + d) / 2.0
        den = incl + s
        out[r] = incl / den if den >= mindenom else None
    return out
