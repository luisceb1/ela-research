"""Conservative proposals for whitespace-separated raster panels, not figure semantics."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import numpy as np
from PIL import Image

MAX_BYTES=16*1024*1024
MAX_PIXELS=4_000_000
MIN_SIDE=64
MIN_GUTTER=12
MAX_DEPTH=4
MAX_LEAVES=16
# A white gutter must be entirely near-white; do not threshold actual dark bands.
WHITE=248

def sha(b):
    return hashlib.sha256(b).hexdigest()

def runs(mask):
    edges=np.flatnonzero(np.diff(np.r_[False,mask,False].astype(np.int8)))
    return list(zip(edges[::2],edges[1::2]))

def proposals(rgb):
    if rgb.ndim!=3 or rgb.shape[2]!=3 or rgb.dtype!=np.uint8:
        raise ValueError("Expected uint8 RGB")
    h,w=rgb.shape[:2]
    if h*w>MAX_PIXELS or min(h,w)<MIN_SIDE:
        raise ValueError("Raster dimensions outside proposal scope")
    dark=np.any(rgb<WHITE,axis=2)
    cuts=[]
    leaves=[]
    unresolved=[]
    def visit(x0,y0,x1,y1,depth):
        box=[x0,y0,x1,y1]
        a=dark[y0:y1,x0:x1]
        if a.mean()<.02:
            unresolved.append(dict(box=box,reason="low_foreground"))
            leaves.append(box)
            return
        choices=[]
        for axis,mask in (("x",~a.any(axis=0)),("y",~a.any(axis=1))):
            for l,r in runs(mask):
                l,r=int(l),int(r)
                length=a.shape[1 if axis=="x" else 0]
                if r-l<MIN_GUTTER or l<MIN_SIDE or length-r<MIN_SIDE:
                    continue
                # Avoid cutting off nearly blank margins or labels alone.
                left,right=(a[:,:l],a[:,r:]) if axis=="x" else (a[:l,:],a[r:,:])
                if min(left.mean(),right.mean())<.05:
                    continue
                choices.append((r-l,axis,l,r))
        if not choices:
            leaves.append(box)
            return
        if depth>=MAX_DEPTH:
            unresolved.append(dict(box=box,reason="depth_cap"))
            leaves.append(box)
            return
        # The widest gutter wins; deterministic x-before-y tie-break.
        _,axis,l,r=sorted(choices,key=lambda v:(-v[0],v[1],v[2]))[0]
        if axis=="x":
            left=[x0,y0,x0+l,y1];right=[x0+r,y0,x1,y1]
            gutter=[x0+l,y0,x0+r,y1]
        else:
            left=[x0,y0,x1,y0+l];right=[x0,y0+r,x1,y1]
            gutter=[x0,y0+l,x1,y0+r]
        cuts.append(dict(parent=box,gutter=gutter,axis=axis))
        visit(*left,depth+1)
        visit(*right,depth+1)
    visit(0,0,w,h,0)
    if len(leaves)>MAX_LEAVES:
        raise ValueError("Proposal count cap")
    # A geometric split is never a determination of biological panel identity.
    status="proposals" if cuts else "unsplit"
    return dict(status=status,boxes=sorted(leaves,key=lambda b:(b[1],b[0],b[3],b[2])),
                cuts=cuts,unresolved=unresolved,manual_review_required=True,
                semantic_panel_identity_verified=False,full_coverage_claim=False,
                coordinate_system="native RGB pixels, top-left, half-open xyxy")

def segment(source, output, expected_sha=None):
    source,output=Path(source),Path(output)
    if not source.is_file() or source.stat().st_size>MAX_BYTES or output.exists():
        raise ValueError("Invalid source or existing output")
    with source.open("rb") as f:
        raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:
        raise ValueError("Source byte cap")
    digest=sha(raw)
    if expected_sha is not None and digest!=expected_sha:
        raise ValueError("Source SHA-256 mismatch")
    with Image.open(io.BytesIO(raw)) as im:
        if im.format!="PNG" or im.mode!="RGB" or getattr(im,"n_frames",1)!=1:
            raise ValueError("Expected original extracted RGB PNG")
        w,h=im.size
        if w*h>MAX_PIXELS or min(w,h)<MIN_SIDE:
            raise ValueError("Pixel cap or minimum side")
        a=np.array(im)
    report=proposals(a)
    report.update(source_sha256=digest,source_size=[w,h],source_retained=True,
                  parameters=dict(white=WHITE,min_side=MIN_SIDE,min_gutter=MIN_GUTTER,max_depth=MAX_DEPTH))
    output.mkdir()
    panels=[]
    if report["status"]=="proposals":
        for i,box in enumerate(report["boxes"],1):
            x0,y0,x1,y1=box
            b=io.BytesIO()
            Image.fromarray(a[y0:y1,x0:x1]).save(b,format="PNG")
            png=b.getvalue()
            name=f"proposal_{i:02d}.png"
            (output/name).write_bytes(png)
            panels.append(dict(file=name,box=box,sha256=sha(png),
                               scanner_eligible=all(64<=n<=1024 for n in (x1-x0,y1-y0)) and len(png)<=4*1024*1024))
    report["panels"]=panels
    (output/"manifest.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("png",type=Path)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--expected-sha256")
    a=p.parse_args()
    r=segment(a.png,a.output,a.expected_sha256)
    print(json.dumps({"status":r["status"],"proposals":len(r["panels"]),"manual_review_required":True}))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
