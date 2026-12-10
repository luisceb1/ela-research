"""Header-only diagnosis of the previously retrieved exact public ZIP."""
import io, json, hashlib, sys, zipfile
from pathlib import Path
from urllib.request import Request, urlopen
from PIL import Image

URL="https://data.broadinstitute.org/bbbc/BBBC007/BBBC007_v1_images.zip"
EXPECTED="b7009e2fce0a3152a5c9adda916eaa699d09696f4bd02a7d05d12d041e30c6d1"
def main():
    report={"url":URL,"status":"unresolved","pixel_decode":False}
    try:
        with urlopen(Request(URL,headers={"User-Agent":"ELA-Research-SIA/0.3"}),timeout=30) as r:
            report["http_status"]=r.status
            if not r.url.startswith("https://"): raise ValueError("Non-HTTPS redirect")
            raw=r.read(10*1024*1024+1)
        report.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        if len(raw)>10*1024*1024 or report["sha256"]!=EXPECTED: raise ValueError("Archive identity mismatch")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            if sum(x.file_size for x in z.infolist())>50*1024*1024: raise ValueError("Expansion cap")
            names=sorted(x.filename for x in z.infolist() if not x.is_dir() and x.filename.lower().endswith((".tif",".tiff")) and not x.filename.startswith("__MACOSX/"))
            if len(names)!=32 or len(set(names))!=32: raise ValueError("Roster mismatch")
            rows=[]
            for n in names:
                if z.getinfo(n).file_size>4*1024*1024: raise ValueError("Member cap")
                b=z.read(n)
                with Image.open(io.BytesIO(b)) as im:
                    rows.append(dict(name=n,sha256=hashlib.sha256(b).hexdigest(),format=im.format,mode=im.mode,size=im.size,frames=im.n_frames,tags={str(k):im.tag_v2.get(k) for k in (258,262,277,339)},admitted=im.mode=="L" and im.n_frames==1 and all(64<=s<=1024 for s in im.size)))
            report.update(status="headers_verified",rows=rows)
    except Exception as e:
        report.update(error_type=type(e).__name__,error=str(e))
    Path(sys.argv[1]).write_text(json.dumps(report,indent=2,default=str)+"\n")
    print("SCHEMA_SUMMARY "+json.dumps({k:v for k,v in report.items() if k!="rows"},sort_keys=True))
    for row in report.get("rows",[]): print("SCHEMA_ROW "+json.dumps(row,default=str))
    return 0 if report["status"]=="headers_verified" else 1
if __name__=="__main__": raise SystemExit(main())
