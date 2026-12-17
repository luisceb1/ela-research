"""Run PubMed esearch for each query (relevance sort) and fetch titles of the union of top hits.
Usage: python3 search.py queries.txt pubmed_queries.json screened_titles.tsv"""
import json, sys, time, urllib.parse, urllib.request
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
def get(url):
    for i in range(4):
        try:
            return urllib.request.urlopen(url, timeout=60).read()
        except Exception:
            time.sleep(2 * (i + 1))
    raise RuntimeError(url)
queries = [l.strip() for l in open(sys.argv[1]) if l.strip()]
out, union = {}, []
for q in queries:
    r = json.loads(get(BASE + "esearch.fcgi?db=pubmed&retmode=json&retmax=15&sort=relevance&term=" + urllib.parse.quote(q)))
    ids = r["esearchresult"]["idlist"]
    out[q] = {"count": r["esearchresult"]["count"], "top15": ids}
    union += [i for i in ids if i not in union]
    print(out[q]["count"], "|", q); time.sleep(0.4)
json.dump(out, open(sys.argv[2], "w"), indent=1)
rows = []
for k in range(0, len(union), 100):
    s = json.loads(get(BASE + "esummary.fcgi?db=pubmed&retmode=json&id=" + ",".join(union[k:k+100])))["result"]
    for i in union[k:k+100]:
        d = s.get(i, {})
        rows.append("\t".join([i, d.get("pubdate", "")[:4], d.get("source", ""), d.get("title", "").replace("\t", " ")]))
    time.sleep(0.4)
open(sys.argv[3], "w").write("pmid\tyear\tjournal\ttitle\n" + "\n".join(rows) + "\n")
print(len(rows), "titles")
