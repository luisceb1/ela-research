"""Exact-source BBBC007 bridge with explicit 8-bit RGB admission."""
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
from benchmark import encode
from scanner import compare as v01, highpass
from scanner_v02 import verify
from real_texture_bridge import variants, URL

HERE = Path(__file__).resolve().parent
def sha(x):
    return hashlib.sha256(x).hexdigest()

def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    report = {"status":"unresolved","url":URL}
    try:
        roster = json.loads((HERE/"v03/BBBC007_SCHEMA_RESULTS.json").read_text())
        expected = {r["name"]:r for r in roster["headers"]}
        with urlopen(Request(URL,headers={"User-Agent":"ELA-Research-SIA/0.3"}),timeout=30) as r:
            report["http_status"]=r.status
            if not r.url.startswith("https://"):
                raise ValueError("Non-HTTPS redirect")
            raw=r.read(10*1024*1024+1)
        report.update(archive_bytes=len(raw),archive_sha256=sha(raw))
        if len(raw)>10*1024*1024 or sha(raw)!=roster["archive_sha256"]:
            raise ValueError("Archive identity mismatch")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            if sum(x.file_size for x in z.infolist())>50*1024*1024:
                raise ValueError("Expanded cap")
            names=sorted(x.filename for x in z.infolist() if not x.is_dir() and x.filename.lower().endswith((".tif",".tiff")) and not x.filename.startswith("__MACOSX/"))
            if len(names)!=32 or len(set(names))!=32 or set(names)!=set(expected):
                raise ValueError("Roster mismatch")
            if any(z.getinfo(n).file_size>4*1024*1024 for n in names):
                raise ValueError("Member cap")
            originals={n:z.read(n) for n in names}
        # Verify all original bytes before any pixel processing.
        for n,b in originals.items():
            if sha(b)!=expected[n]["sha256"]:
                raise ValueError("Member hash mismatch: "+n)
        sources={}
        gray={}
        for n,b in originals.items():
            with Image.open(io.BytesIO(b)) as im:
                e=expected[n]
                if im.mode!=e["mode"] or list(im.size)!=e["size"] or im.n_frames!=1 or im.mode not in ("L","RGB"):
                    raise ValueError("Header mismatch: "+n)
                if tuple(im.tag_v2.get(258,())) not in ((8,),(8,8,8)):
                    raise ValueError("Bit depth mismatch: "+n)
                a=np.array(im.convert("L"),dtype=np.uint8)
            gray[n]=encode(a)
            f=a.astype(np.float32)
            sources[n]={"sha256":sha(b),"mode":e["mode"],"luminance_png_sha256":sha(gray[n]),"sd":float(f.std()),"highpass_sd":float(highpass(f).std())}
        rows=[]
        def add(a,b,group,positive,raw_a,raw_b):
            first=v01(raw_a,raw_b)
            rows.append(dict(a=a,b=b,group=group,expected=positive,source_mode=sources[a]["mode"],v01=first,v02=verify(raw_a,raw_b,first)))
        for n,b in originals.items():
            for group,v in variants(gray[n]).items():
                add(n,group,group,True,b,b if group=="exact" else v)
        for a,b in combinations(names,2):
            add(a,b,"distinct_file_proxy",False,originals[a],originals[b])
        if len(rows)!=816:
            raise ValueError("Pair count mismatch")
        def summarize(key, subset):
            groups={}
            for r in subset:
                g=groups.setdefault(r["group"],dict(n=0,candidate=0,abstain=0))
                g["n"]+=1
                g["candidate"]+=r[key]["status"]=="candidate"
                g["abstain"]+=r[key]["status"]=="abstain"
            return groups
        a,b=[summarize(k,rows) for k in ("v01","v02")]
        positive=sum(g["candidate"] for k,g in b.items() if k!="distinct_file_proxy")
        alerts=b["distinct_file_proxy"]["candidate"]
        report.update(status="completed",sources=sources,pairs=rows,v01=a,v02=b,
                      by_mode={m:{k:summarize(k,[r for r in rows if r["expected"] and r["source_mode"]==m]) for k in ("v01","v02")} for m in ("L","RGB")},
                      versions=dict(python=platform.python_version(),opencv=cv2.__version__,numpy=np.__version__,pillow=PIL.__version__),
                      gate=b["exact"]["candidate"]==32 and positive>=288 and alerts<=24 and alerts<=a["distinct_file_proxy"]["candidate"])
    except Exception as e:
        report.update(status="unresolved",error_type=type(e).__name__,error=str(e))
    f=out/"report.json"
    f.write_text(json.dumps(report,indent=2)+"\n")
    print("RGB_SUMMARY "+json.dumps({k:v for k,v in report.items() if k not in ("sources","pairs")},sort_keys=True))
    for n,r in report.get("sources",{}).items():
        print("RGB_SOURCE "+json.dumps(dict(name=n,**r)))
    for r in report.get("pairs",[]):
        if (r["v02"]["status"]=="candidate")!=r["expected"] or r["v01"]["status"]!=r["v02"]["status"]:
            print("RGB_OUTCOME "+json.dumps({k:r[k] for k in ("a","b","group","expected","source_mode")}|{k:{"status":r[k]["status"],"method":r[k]["method"]} for k in ("v01","v02")},sort_keys=True))
    print("RGB_SHA256 "+sha(f.read_bytes()))
    return 0 if report.get("gate") is True else 1

if __name__=="__main__":
    raise SystemExit(main())
