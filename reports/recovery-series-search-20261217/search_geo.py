"""Run fixed GEO DataSets (gds) queries once and list series titles/summaries.
Usage: python3 search_geo.py queries_geo.txt geo_hits.json geo_titles.tsv"""
import json, sys, time, urllib.parse, urllib.request
B = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
def get(u):
    for i in range(4):
        try: return urllib.request.urlopen(u, timeout=60).read()
        except Exception: time.sleep(2 * (i + 1))
    raise RuntimeError(u)
out, union = {}, []
for q in [l.strip() for l in open(sys.argv[1]) if l.strip()]:
    r = json.loads(get(B + "esearch.fcgi?db=gds&retmode=json&retmax=500&term=" + urllib.parse.quote(q)))["esearchresult"]
    out[q] = {"count": r["count"], "ids": r["idlist"]}
    union += [i for i in r["idlist"] if i not in union]
    print(r["count"], "|", q); time.sleep(0.4)
json.dump(out, open(sys.argv[2], "w"), indent=1)
rows = []
for k in range(0, len(union), 100):
    s = json.loads(get(B + "esummary.fcgi?db=gds&retmode=json&id=" + ",".join(union[k:k+100])))["result"]
    for i in union[k:k+100]:
        d = s[i]
        rows.append("\t".join([d["accession"], d["pdat"][:4], str(d["n_samples"]), d["title"].replace("\t", " "), d["summary"][:500].replace("\t", " ").replace("\n", " ")]))
    time.sleep(0.4)
open(sys.argv[3], "w").write("accession\tyear\tn_samples\ttitle\tsummary\n" + "\n".join(rows) + "\n")
print(len(rows), "series")
