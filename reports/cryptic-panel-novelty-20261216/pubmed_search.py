import json,sys,time,urllib.parse,urllib.request
B="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
def get(u):
    for i in range(4):
        try: return urllib.request.urlopen(u,timeout=60).read()
        except Exception as e: time.sleep(2*(i+1))
    raise
qs=[l.strip() for l in open(sys.argv[1]) if l.strip()]
out={}
for q in qs:
    r=json.loads(get(B+"esearch.fcgi?db=pubmed&retmode=json&retmax=60&sort=relevance&term="+urllib.parse.quote(q)))
    ids=r["esearchresult"]["idlist"]; n=r["esearchresult"]["count"]
    out[q]={"count":n,"ids":ids}; print(n,"|",q); time.sleep(0.4)
json.dump(out,open(sys.argv[2],"w"),indent=1)
