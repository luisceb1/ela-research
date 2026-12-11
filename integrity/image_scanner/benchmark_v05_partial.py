"""Frozen synthetic partial-overlap pilot; no external scientific images."""
import hashlib
import json
import platform
import sys
from itertools import combinations
from pathlib import Path
import cv2
import numpy as np
import PIL
from benchmark import encode
from scanner_v05_partial import compare

SEED=20261240
def base(layout_seed,noise_seed):
    rng=np.random.default_rng(layout_seed)
    noise=np.random.default_rng(noise_seed)
    y,x=np.mgrid[:384,:384]
    a=np.full(x.shape,30.,dtype=float)
    for _ in range(90):
        cx,cy=rng.uniform(3,381,2)
        sx,sy=rng.uniform(2,12,2)
        a+=rng.uniform(45,150)*np.exp(-.5*((x-cx)/sx)**2-.5*((y-cy)/sy)**2)
    a+=noise.normal(0,7,a.shape)
    return np.uint8(np.clip(a,0,255))

def main():
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
    images=[base(SEED+i,SEED+100+i) for i in range(8)]
    def a(x):return x[16:272,16:272]
    def b(x):return x[64:320,112:368]
    rows=[]
    def add(case,group,expected,aa,bb):
        r=compare(aa,bb)
        rows.append(dict(case=case,group=group,expected=expected,result=r))
    for i,x in enumerate(images):
        aa=encode(a(x));bb=b(x)
        add(f"{i}_plain","plain",True,aa,encode(bb))
        add(f"{i}_rot","rotation",True,aa,encode(np.rot90(bb)))
        add(f"{i}_scaled","resize_jpeg",True,aa,encode(cv2.resize(bb,(218,218),interpolation=cv2.INTER_AREA),"JPEG",quality=70))
        independent=base(SEED+i,SEED+200+i)
        add(f"{i}_layout","shared_layout",False,aa,encode(b(independent)))
        add(f"{i}_disjoint","disjoint",False,encode(x[:160,:160]),encode(x[-160:,-160:]))
    for i,j in combinations(range(8),2):
        add(f"{i}_{j}","distinct_source",False,encode(a(images[i])),encode(b(images[j])))
    for i in range(2):
        add(f"blank_{i}","blank",False,encode(np.full((256,256),40+i)),encode(np.full((256,256),50+i)))
    if len(rows)!=70 or sum(r["expected"] for r in rows)!=24:
        raise ValueError("Frozen roster mismatch")
    groups={}
    bad_shift=[]
    for r in rows:
        g=groups.setdefault(r["group"],dict(n=0,candidate=0,structural_review=0,abstain=0,no_candidate=0))
        g["n"]+=1;g[r["result"]["status"]]+=1
        if r["group"]=="plain" and r["result"]["status"]=="candidate":
            m=r["result"]["transform_b_to_a"]
            if abs(m[0][2]-96)>2 or abs(m[1][2]-48)>2:bad_shift.append(r["case"])
    tp=sum(r["expected"] and r["result"]["status"]=="candidate" for r in rows)
    fp=sum(not r["expected"] and r["result"]["status"]=="candidate" for r in rows)
    summary=dict(seed=SEED,positive_pairs=24,negative_pairs=46,tp=tp,fp=fp,groups=groups,
                 bad_plain_shift=bad_shift,gate=tp>=18 and fp<=2 and groups["plain"]["candidate"]>=6 and not bad_shift,
                 versions=dict(python=platform.python_version(),numpy=np.__version__,opencv=cv2.__version__,pillow=PIL.__version__),
                 real_images_screened=0)
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    (out/"pairs.json").write_text(json.dumps(rows,indent=2)+"\n")
    print("PARTIAL_SUMMARY "+json.dumps(summary,sort_keys=True))
    for r in rows: print("PARTIAL_PAIR "+json.dumps(r,sort_keys=True))
    for f in ("summary.json","pairs.json"):
        print("PARTIAL_SHA256",f,hashlib.sha256((out/f).read_bytes()).hexdigest())
    return 0 if summary["gate"] else 1

if __name__=="__main__": raise SystemExit(main())
