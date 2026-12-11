"""Frozen synthetic within-panel translation pilot."""
import hashlib
import json
import platform
import sys
from pathlib import Path
import cv2
import numpy as np
import PIL
from benchmark import encode
from benchmark_v05_partial import base
from scanner_v06_copymove import compare

SEED=20270201

def main():
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
    rows=[]
    def add(case,group,expected,raw):
        r=compare(raw)
        def inside(box,left,top):
            x,y,w,h=box
            return x>=left and y>=top and x+w<=left+96 and y+h<=top+96
        localized=False
        if expected:
            for c in r["candidates"]:
                s=c["first_square"]
                localized |= c["displacement_xy"]==[112,112] and inside(s["source_xywh"],32,32) and inside(s["target_xywh"],144,144)
        rows.append(dict(case=case,group=group,expected=expected,localized=bool(localized),sha256=hashlib.sha256(raw).hexdigest(),result=r))
    for i in range(12):
        a=base(SEED+i,SEED+100+i)[:256,:256].copy()
        patch=a[32:128,32:128].copy()
        b=a.copy();b[144:240,144:240]=patch
        add(f"{i}_direct","direct",True,encode(b))
        add(f"{i}_jpeg","jpeg70",True,encode(b,"JPEG",quality=70))
        c=a.copy();c[144:240,144:240]=np.uint8(patch.astype(float)*.8+20)
        add(f"{i}_intensity","intensity",True,encode(c))
        add(f"{i}_original","unchanged",False,encode(a))
        independent=base(SEED+i,SEED+200+i)[:256,:256]
        d=a.copy();d[144:240,144:240]=independent[32:128,32:128]
        add(f"{i}_layout","shared_layout",False,encode(d))
    y,x=np.mgrid[:256,:256]
    periodic=35+120*np.exp(-((x%48-24)**2+(y%48-24)**2)/75)
    for i in range(4):
        rng=np.random.default_rng(SEED+300+i)
        add(f"periodic_{i}","periodic",False,encode(periodic+rng.normal(0,7,periodic.shape)))
    for i in range(2):
        add(f"blank_{i}","blank",False,encode(np.full((256,256),40+i)))
    if len(rows)!=66 or sum(r["expected"] for r in rows)!=36:
        raise ValueError("Frozen roster mismatch")
    groups={}
    for r in rows:
        g=groups.setdefault(r["group"],dict(n=0,candidate=0,localized=0,no_candidate=0,abstain=0))
        g["n"]+=1;g[r["result"]["status"]]+=1;g["localized"]+=r["localized"]
    tp=sum(r["localized"] for r in rows)
    fp=sum(not r["expected"] and r["result"]["status"]=="candidate" for r in rows)
    summary=dict(seed=SEED,positive_pairs=36,negative_pairs=30,localized=tp,fp=fp,groups=groups,
                 gate=tp>=30 and groups["direct"]["localized"]==12 and fp<=1,
                 versions=dict(python=platform.python_version(),opencv=cv2.__version__,numpy=np.__version__,pillow=PIL.__version__),
                 real_images_screened=0)
    for name,value in (("summary.json",summary),("cases.json",rows)):
        (out/name).write_text(json.dumps(value,indent=2)+"\n")
    print("COPYMOVE_SUMMARY "+json.dumps(summary,sort_keys=True))
    for r in rows: print("COPYMOVE_CASE "+json.dumps(r,sort_keys=True))
    for name in ("summary.json","cases.json"):
        print("COPYMOVE_SHA256",name,hashlib.sha256((out/name).read_bytes()).hexdigest())
    return 0 if summary["gate"] else 1

if __name__=="__main__": raise SystemExit(main())
