"""Local-only controlled blot feasibility; no comparison of distinct scientific originals."""
from contextlib import closing
import hashlib, io, json, platform, sys
from pathlib import Path
import cv2, numpy as np, PIL
from PIL import Image
import pypdfium2 as pdfium
import pypdfium2.raw as raw
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]))
from scanner import compare as v01, decode, highpass
from scanner_v02 import verify
from scanner_v04 import compare as v04
from real_texture_bridge import variants
from benchmark import encode
EXPECTED="c24736ef700174906839ac95e9ba463d4920e0700f1ed1af4bc2d5f7c3e19f65"
RESOURCES={
 "7243714b5aaca35dc715d2a8b06e766d9e16e6195a071da4124027677adc4d46":"8a3a65c5070a774895a66bc31fb8bb0dd5ad54ec45d729a906114219b3130ab0",
 "8576cdd81bc1ea3f23bc10857ce9bc2e8dac6d05e22b7adc59fd24da8eefb1b3":"ce96bf9fdcd17c2a2cebb7621ef221faabd037d0f594239aa2b1c568976f9328"}
def sha(b): return hashlib.sha256(b).hexdigest()
def png(im):
    b=io.BytesIO();im.save(b,format="PNG");return b.getvalue()
def main():
    source,out=map(Path,sys.argv[1:3])
    if out.exists() or source.stat().st_size!=53293: raise ValueError("Invalid input or existing output")
    data=source.read_bytes()
    if sha(data)!=EXPECTED: raise ValueError("Exact PDF identity mismatch")
    images={}
    with pdfium.PdfDocument(data) as doc:
        if len(doc)!=1: raise ValueError("Unexpected page count")
        with closing(doc[0]) as page:
            for obj in page.get_objects():
                if obj.type!=raw.FPDF_PAGEOBJ_IMAGE: continue
                with closing(obj.get_bitmap(render=False)) as b:
                    im=b.to_pil().convert("RGB")
                w,h=im.size
                key=sha(f"RGB:{w}:{h}:".encode()+im.tobytes())
                p=png(im)
                if (w,h)!=(464,346) or RESOURCES.get(key)!=sha(p) or key in images:
                    raise ValueError("Native resource identity mismatch")
                images[key]=(p,png(im.convert("L")))
    if set(images)!=set(RESOURCES): raise ValueError("Resource roster mismatch")
    rows=[];sources={}
    def add(case,group,expected,a,b):
        x=v01(a,b)
        rows.append(dict(case=case,group=group,expected=expected,sha256_a=sha(a),sha256_b=sha(b),
                         v01=x,v02=verify(a,b,x),v04=v04(a,b)))
    for key,(a,l) in images.items():
        z=decode(a)
        sources[key]=dict(rgb_png_sha256=sha(a),luminance_png_sha256=sha(l),sd=float(z.std()),highpass_sd=float(highpass(z).std()))
        for g,b in variants(l).items():
            add(key+":"+g,g,True,a,a if g=="exact" else b)
    y,x=np.mgrid[:346,:464]
    for i in range(8):
        rng=np.random.default_rng(20261210+i)
        z=np.full(x.shape,238.,float)
        for cy in (260,300):
            for cx in (210,245,280,315,350,385):
                z-=rng.uniform(45,180)*np.exp(-.5*((x-cx)/11)**2-.5*((y-cy)/3)**2)
        a,b=[encode(z+np.random.default_rng(20261210+100+j*100+i).normal(0,7,z.shape)) for j in (0,1)]
        add("synthetic:"+str(i),"synthetic_shared_layout",False,a,b)
    for i in range(2):
        add("blank:"+str(i),"synthetic_blank",False,encode(np.full((346,464),230+i)),encode(np.full((346,464),235+i)))
    if len(rows)!=30 or sum(r["expected"] for r in rows)!=20: raise ValueError("Frozen case roster mismatch")
    summary={}
    for v in ("v01","v02","v04"):
        groups={}
        for r in rows:
            g=groups.setdefault(r["group"],dict(n=0,candidate=0,no_candidate=0,abstain=0,structural_review=0))
            g["n"]+=1;g[r[v]["status"]]+=1
        summary[v]=dict(groups=groups,positive_candidates=sum(r["expected"] and r[v]["status"]=="candidate" for r in rows),
                        negative_candidates=sum(not r["expected"] and r[v]["status"]=="candidate" for r in rows))
    v=summary["v04"]
    report=dict(status="completed",pdf_sha256=sha(data),sources=sources,summary=summary,rows=rows,
                gate=v["groups"]["exact"]["candidate"]==2 and v["positive_candidates"]>=18 and v["negative_candidates"]<=1,
                versions=dict(python=platform.python_version(),opencv=cv2.__version__,numpy=np.__version__,pillow=PIL.__version__,pypdfium2=pdfium.PYPDFIUM_INFO.version),
                scientific_original_cross_comparisons=0,pixel_redistribution=False,independent_validation=False)
    out.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="rows"},indent=2))
    return 0 if report["gate"] else 1
if __name__=="__main__": raise SystemExit(main())
