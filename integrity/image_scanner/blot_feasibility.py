"""Two original blot files, fixed display proxy and controlled transformations."""
import hashlib, io, json, platform, sys
from pathlib import Path
from urllib.request import Request, urlopen
import cv2, numpy as np, PIL
from PIL import Image
from benchmark import encode
from scanner import compare as v01, highpass
from scanner_v02 import verify
from scanner_v04 import compare as v04
from real_texture_bridge import variants
BASE="https://zenodo.org/records/5810203/files/"
FILES={"Figure_S6C_PPARA_gel1_new.tif":"77445ed7c7a2586925786fcfd80f6319",
       "Figure_S6C_PPARA_gel2_new.tif":"0a89dc1e86570d3941d48da526847198"}
CAP=4*1024*1024
def sha(x): return hashlib.sha256(x).hexdigest()
def main():
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
    report={"status":"unresolved","source":"https://doi.org/10.5281/zenodo.5810203","license":"CC BY 4.0","attribution":"Anne Loft (2021), original western blot images, Zenodo 5810203","sources":{}}
    try:
        images={}
        for name,expected in FILES.items():
            url=BASE+name+"?download=1"
            with urlopen(Request(url,headers={"User-Agent":"ELA-Research-SIA/0.4"}),timeout=30) as r:
                if not r.url.startswith("https://"): raise ValueError("Non-HTTPS redirect")
                raw=r.read(CAP+1)
                receipt={"url":url,"final_url":r.url,"http_status":r.status,"bytes":len(raw),"sha256":sha(raw),"md5":hashlib.md5(raw).hexdigest()}
            report["sources"][name]=receipt
            if len(raw)>CAP or receipt["md5"]!=expected: raise ValueError("Source identity mismatch: "+name)
            with Image.open(io.BytesIO(raw)) as im:
                w,h=im.size
                receipt.update(mode=im.mode,dimensions=[w,h],frames=im.n_frames,bits=im.tag_v2.get(258) if im.format=="TIFF" else None)
                if im.format!="TIFF" or im.n_frames!=1 or not all(64<=x<=4096 for x in (w,h)) or w*h>8000000 or im.mode not in ("L","I;16","I;16L","I;16B","I"):
                    raise ValueError("Unsupported TIFF schema: "+name)
                a=np.array(im)
                if not np.issubdtype(a.dtype,np.integer) or a.min()<0 or a.max()>65535: raise ValueError("Unsupported pixel range")
                if im.mode!="L": a=np.rint(a.astype(np.float64)/257).astype(np.uint8)
                else: a=a.astype(np.uint8)
            if max(a.shape)>1024:
                scale=1024/max(a.shape)
                a=cv2.resize(a,(round(w*scale),round(h*scale)),interpolation=cv2.INTER_AREA)
            if min(a.shape)<107: raise ValueError("Display proxy too small")
            b=encode(a);images[name]=b
            receipt.update(proxy_sha256=sha(b),proxy_dimensions=list(a.shape[::-1]),proxy_sd=float(a.std()),proxy_highpass_sd=float(highpass(a.astype(np.float32)).std()))
        if len({sha(x) for x in images.values()})!=2: raise ValueError("Identical display proxies; distinct-file control unavailable")
        rows=[]
        def add(a,b,group,expected,ra,rb):
            first=v01(ra,rb)
            rows.append(dict(a=a,b=b,group=group,expected=expected,v01=first,v02=verify(ra,rb,first),v04=v04(ra,rb)))
        for n,b in images.items():
            for g,v in variants(b).items(): add(n,g,g,True,b,v)
        n,m=list(images);add(n,m,"distinct_file_proxy",False,images[n],images[m])
        if len(rows)!=21: raise ValueError("Pair count")
        scores={}
        for k in ("v01","v02","v04"):
            scores[k]={}
            for r in rows:
                t="positive" if r["expected"] else "proxy"
                g=scores[k].setdefault(t,dict(candidate=0,abstain=0,structural_review=0,no_candidate=0))
                g[r[k]["status"]]+=1
        report.update(status="completed",pairs=rows,scores=scores,gate=None,versions=dict(python=platform.python_version(),opencv=cv2.__version__,numpy=np.__version__,pillow=PIL.__version__))
    except Exception as e:
        report.update(status="unresolved",error_type=type(e).__name__,error=str(e))
    p=out/"report.json";p.write_text(json.dumps(report,indent=2)+"\n")
    print("BLOT_SUMMARY "+json.dumps({k:v for k,v in report.items() if k!="pairs"},sort_keys=True))
    for r in report.get("pairs",[]): print("BLOT_PAIR "+json.dumps(r,sort_keys=True))
    print("BLOT_SHA256 "+sha(p.read_bytes()))
    return 0 if report["status"]=="completed" else 1
if __name__=="__main__": raise SystemExit(main())
