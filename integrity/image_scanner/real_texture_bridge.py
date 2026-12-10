"""Frozen BBBC007 real-texture bridge; controlled transforms, not misconduct."""
import hashlib, io, json, platform, sys, zipfile
from pathlib import Path
from itertools import combinations
from urllib.request import Request, urlopen
import cv2, numpy as np, PIL
from PIL import Image
from benchmark import encode
from scanner import compare as v01
from scanner_v02 import verify

URL="https://data.broadinstitute.org/bbbc/BBBC007/BBBC007_v1_images.zip"
def sha(raw): return hashlib.sha256(raw).hexdigest()
def variants(raw):
    with Image.open(io.BytesIO(raw)) as im:
        if im.mode!="L" or getattr(im,"n_frames",1)!=1 or not all(64<=n<=1024 for n in im.size):
            raise ValueError("Unexpected original image schema")
        a=np.array(im)
    h,w=a.shape
    crop=a[h//5:h-h//5,w//5:w-w//5]
    small=cv2.resize(a,(round(w*.75),round(h*.75)),interpolation=cv2.INTER_AREA)
    return dict(exact=raw,jpeg70=encode(a,"JPEG",quality=70),jpeg50=encode(a,"JPEG",quality=50),
                resize=encode(small),flip=encode(np.fliplr(a)),rotation=encode(np.rot90(a)),
                intensity=encode(a.astype(float)*.8+20),crop=encode(crop),
                crop_flip=encode(np.fliplr(crop)),resize_flip_jpeg=encode(np.fliplr(small),"JPEG",quality=70))
def run(images, negative=True):
    rows=[]
    def add(a,b,group,expected,raw_a,raw_b):
        x=v01(raw_a,raw_b)
        rows.append(dict(a=a,b=b,group=group,expected=expected,v01=x,v02=verify(raw_a,raw_b,x)))
    for name,raw in images.items():
        for group,b in variants(raw).items(): add(name,group,group,True,raw,b)
    if negative:
        for a,b in combinations(images,2): add(a,b,"distinct_file_proxy",False,images[a],images[b])
    def summarize(key):
        groups={}
        for r in rows:
            g=groups.setdefault(r["group"],dict(n=0,candidate=0,abstain=0))
            g["n"]+=1;g["candidate"]+=r[key]["status"]=="candidate";g["abstain"]+=r[key]["status"]=="abstain"
        return groups
    return dict(sources={k:dict(bytes=len(v),sha256=sha(v)) for k,v in images.items()},
                versions=dict(python=platform.python_version(),opencv=cv2.__version__,numpy=np.__version__,pillow=PIL.__version__),
                v01=summarize("v01"),v02=summarize("v02"),pairs=rows)
def main():
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
    report={"url":URL,"status":"unresolved"}
    try:
        if len(sys.argv)>2:
            raw=Path(sys.argv[2]).read_bytes()
            report.update(run({"cell.png":raw},False),status="single_image_control",gate=None)
        else:
            with urlopen(Request(URL,headers={"User-Agent":"ELA-Research-SIA/0.3"}),timeout=30) as r:
                report.update(http_status=r.status,final_url=r.url)
                if not r.url.startswith("https://"): raise ValueError("Non-HTTPS redirect")
                raw=r.read(10*1024*1024+1)
            report.update(archive_bytes=len(raw),archive_sha256=sha(raw))
            if len(raw)>10*1024*1024: raise ValueError("Archive cap exceeded")
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                if sum(x.file_size for x in z.infolist())>50*1024*1024: raise ValueError("Expanded cap")
                names=sorted(x.filename for x in z.infolist() if not x.is_dir() and x.filename.lower().endswith((".tif",".tiff")) and not x.filename.startswith("__MACOSX/"))
                if len(names)!=32 or len(set(names))!=32: raise ValueError("Unexpected TIFF roster")
                if any(z.getinfo(n).file_size>4*1024*1024 for n in names): raise ValueError("TIFF cap")
                images={n:z.read(n) for n in names}
            report.update(run(images),status="completed")
            a,b=report["v01"],report["v02"]
            p=sum(g["candidate"] for k,g in b.items() if k!="distinct_file_proxy")
            f=b["distinct_file_proxy"]["candidate"]
            report["gate"]=b["exact"]["candidate"]==32 and p>=288 and f<=24 and f<=a["distinct_file_proxy"]["candidate"]
    except Exception as exc:
        report.update(status="unresolved",error_type=type(exc).__name__,error=str(exc))
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print("BRIDGE_SUMMARY "+json.dumps({k:v for k,v in report.items() if k not in ("pairs","sources")},sort_keys=True))
    return 0 if report.get("gate") is True or report["status"]=="single_image_control" else 1
if __name__=="__main__": raise SystemExit(main())
