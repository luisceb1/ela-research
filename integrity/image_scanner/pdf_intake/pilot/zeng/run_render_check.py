"""One exact-source render correspondence check, metadata only, no forensic comparisons."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from urllib.request import Request,urlopen
import numpy as np
from PIL import Image
import pypdfium2 as pdfium
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from extract_pdf import extract
from raster_render_check import assess

URL="https://static-content.springer.com/esm/art%3A10.1038%2Fs41593-025-02049-3/MediaObjects/41593_2025_2049_MOESM7_ESM.pdf"
EXPECTED="c24736ef700174906839ac95e9ba463d4920e0700f1ed1af4bc2d5f7c3e19f65"
RESOURCES={
 "7243714b5aaca35dc715d2a8b06e766d9e16e6195a071da4124027677adc4d46":"8a3a65c5070a774895a66bc31fb8bb0dd5ad54ec45d729a906114219b3130ab0",
 "8576cdd81bc1ea3f23bc10857ce9bc2e8dac6d05e22b7adc59fd24da8eefb1b3":"ce96bf9fdcd17c2a2cebb7621ef221faabd037d0f594239aa2b1c568976f9328"}
CAP=8*1024*1024
def sha(x): return hashlib.sha256(x).hexdigest()

def main():
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
    report=dict(status="unresolved",source=URL,doi="10.1038/s41593-025-02049-3",
        figure="Source Data Fig. 5c",manual_mapping_verified=False,
        detector_calls=0,pixel_redistribution=False,misconduct_inference=False)
    try:
        with urlopen(Request(URL,headers={"User-Agent":"ELA-Research-SIA/render-correspondence"}),timeout=30) as r:
            report.update(http_status=r.status,final_url=r.url)
            if not r.url.startswith("https://"): raise ValueError("Non-HTTPS redirect")
            data=r.read(CAP+1)
        report.update(pdf_bytes=len(data),pdf_sha256=sha(data))
        if len(data)>CAP or not data.startswith(b"%PDF-") or sha(data)!=EXPECTED:
            raise ValueError("Exact PDF identity mismatch or cap")
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); src=root/"input.pdf";src.write_bytes(data)
            m=extract(src,root/"intake",[1])
            report["intake_status"]=m["status"]
            if m["status"]!="completed" or m["coverage_limited"] or len(m["occurrences"])!=2:
                raise ValueError("Unexpected extraction scope")
            if {k:v["png_sha256"] for k,v in m["resources"].items()}!=RESOURCES:
                raise ValueError("Decoded resource identities changed")
            with pdfium.PdfDocument(data) as doc:
                if len(doc)!=1: raise ValueError("Unexpected page count")
                with closing(doc[0]) as page:
                    bbox=list(page.get_bbox())
                    if page.get_rotation()!=0 or bbox!=[0,0,612,792]:
                        raise ValueError("Unexpected page geometry")
                    with closing(page.render(scale=2)) as bitmap:
                        rendered=np.array(bitmap.to_pil().convert("RGB"))
            checks=[]
            for o in m["occurrences"]:
                resource=m["resources"][o["resource"]]
                with Image.open(root/"intake"/resource["file"]) as im:
                    native=np.array(im.convert("RGB"))
                checks.append(dict(resource=o["resource"],occurrence=o["id"],bbox=o["bbox"],
                    position="upper" if o["bbox"][1]>400 else "lower",
                    native_size=o["native_size"],render_check=assess(native,rendered,bbox,o["matrix"],2)))
            report.update(status="completed",checks=checks,versions=m["versions"],
                render_scale=2,render_shape=list(rendered.shape))
    except Exception as exc:
        report.update(status="unresolved",error_type=type(exc).__name__,error=str(exc))
    p=out/"report.json";p.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print("ZENG_RENDER_SUMMARY "+json.dumps(report,sort_keys=True))
    print("ZENG_RENDER_SHA256 "+sha(p.read_bytes()))
    return 0 if report["status"]=="completed" else 1
if __name__=="__main__": raise SystemExit(main())
