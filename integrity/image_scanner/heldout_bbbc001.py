"""Frozen BBBC001 noncommercial real-texture evaluation; no real-paper audit."""
import hashlib
import io
import json
import platform
import sys
import zipfile
from itertools import combinations
from pathlib import Path
from urllib.request import Request, urlopen
import cv2
import numpy as np
import PIL
from PIL import Image
from real_texture_bridge import variants
from scanner import compare as v01
from scanner_v02 import verify
from scanner_v04 import compare as v04

URL="https://data.broadinstitute.org/bbbc/BBBC001/BBBC001_v1_images_tif.zip"
def sha(raw): return hashlib.sha256(raw).hexdigest()

def main():
    out=Path(sys.argv[1])
    out.mkdir(parents=True,exist_ok=False)
    report={"status":"unresolved","url":URL,"license":"CC BY-NC-SA 3.0","attribution":"BBBC001v1; Carpenter et al. 2006; Broad Bioimage Benchmark Collection; David Root and Anne Carpenter"}
    try:
        with urlopen(Request(URL,headers={"User-Agent":"ELA-Research-SIA/0.4"}),timeout=30) as r:
            report.update(http_status=r.status,final_url=r.url)
            if not r.url.startswith("https://"): raise ValueError("Non-HTTPS redirect")
            raw=r.read(2*1024*1024+1)
        report.update(archive_bytes=len(raw),archive_sha256=sha(raw))
        if len(raw)>2*1024*1024: raise ValueError("Archive cap exceeded")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            if sum(x.file_size for x in z.infolist())>12*1024*1024: raise ValueError("Expanded cap")
            names=sorted(x.filename for x in z.infolist() if not x.is_dir() and x.filename.lower().endswith((".tif",".tiff")) and not x.filename.startswith("__MACOSX/"))
            if len(names)!=6 or len(set(names))!=6: raise ValueError("TIFF roster mismatch")
            if any(z.getinfo(n).file_size>4*1024*1024 for n in names): raise ValueError("Member cap")
            images={n:z.read(n) for n in names}
        sources={}
        for n,b in images.items():
            with Image.open(io.BytesIO(b)) as im:
                sources[n]=dict(sha256=sha(b),bytes=len(b),mode=im.mode,size=im.size,frames=im.n_frames)
                if im.format!="TIFF" or im.mode!="L" or im.size!=(512,512) or im.n_frames!=1:
                    raise ValueError("Unexpected TIFF schema: "+n)
        report["sources"]=sources
        if len({s["sha256"] for s in sources.values()})!=6: raise ValueError("Source byte duplication")
        rows=[]
        def add(a,b,group,positive,ra,rb):
            x=v01(ra,rb)
            rows.append(dict(a=a,b=b,group=group,expected=positive,v01=x,v02=verify(ra,rb,x),v04=v04(ra,rb)))
        for n,b in images.items():
            for g,v in variants(b).items(): add(n,g,g,True,b,v)
        for a,b in combinations(names,2): add(a,b,"distinct_file_proxy",False,images[a],images[b])
        if len(rows)!=75 or sum(x["expected"] for x in rows)!=60: raise ValueError("Pair roster mismatch")
        def summarize(k):
            groups={}
            for r in rows:
                g=groups.setdefault(r["group"],dict(n=0,candidate=0,structural_review=0,abstain=0,no_candidate=0))
                g["n"]+=1
                g[r[k]["status"]]+=1
            return groups
        scores={k:summarize(k) for k in ("v01","v02","v04")}
        g=scores["v04"]
        tp=sum(v["candidate"] for k,v in g.items() if k!="distinct_file_proxy")
        neg=g["distinct_file_proxy"]
        report.update(status="completed",pairs=rows,scores=scores,
                      versions=dict(python=platform.python_version(),opencv=cv2.__version__,numpy=np.__version__,pillow=PIL.__version__),
                      gate=g["exact"]["candidate"]==6 and tp>=54 and neg["candidate"]==0 and neg["structural_review"]<=1)
    except Exception as e:
        report.update(status="unresolved",error_type=type(e).__name__,error=str(e))
    p=out/"report.json"
    p.write_text(json.dumps(report,indent=2)+"\n")
    print("BBBC001_SUMMARY "+json.dumps({k:v for k,v in report.items() if k!="pairs"},sort_keys=True))
    for r in report.get("pairs",[]):
        print("BBBC001_PAIR "+json.dumps({k:r[k] for k in ("a","b","group","expected")}|{k:{"status":r[k]["status"],"method":r[k]["method"]} for k in ("v01","v02","v04")}))
    print("BBBC001_SHA256 "+sha(p.read_bytes()))
    return 0 if report.get("gate") is True else 1

if __name__=="__main__": raise SystemExit(main())
