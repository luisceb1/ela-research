"""Frozen synthetic structural retrieval bank, not a real-blot benchmark."""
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
from scanner_v04 import compare as baseline
from scanner_v07_blot import compare as retrieval

SEED=20270310

def layout(i):
    rng=np.random.default_rng(SEED+i)
    bands=[]
    for cy in (70,155):
        for cx in (45,91,137,183,229,275):
            bands.append((cx+rng.uniform(-7,7),cy+rng.uniform(-10,10),
                          rng.uniform(6,14),rng.uniform(2,5),rng.uniform(18,105)))
    return bands

def image(bands,i,noise_id,alter=False):
    rng=np.random.default_rng(SEED+1000+i)
    y,x=np.mgrid[:240,:320]
    a=238+rng.uniform(-3,3)*(x/320-.5)+rng.uniform(-3,3)*(y/240-.5)
    for cx,cy,sx,sy,amp in bands:
        if alter: amp*=rng.uniform(.4,1.6)
        a-=amp*np.exp(-.5*((x-cx)/sx)**2-.5*((y-cy)/sy)**2)
    a+=np.random.default_rng(SEED+noise_id).normal(0,.8+2.2*(i%4)/3,a.shape)
    return np.uint8(np.clip(a,0,255))

def main():
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
    images=[image(layout(i),i,2000+i) for i in range(12)]
    rows=[]
    def add(case,group,expected,a,b):
        old,new=baseline(a,b),retrieval(a,b)
        rows.append(dict(case=case,group=group,expected=expected,
                         sha256_a=hashlib.sha256(a).hexdigest(),sha256_b=hashlib.sha256(b).hexdigest(),
                         v04=old,v07=new,baseline_queue=old["status"] in ("candidate","structural_review"),
                         combined_queue=old["status"] in ("candidate","structural_review") or new["status"]=="structural_review"))
    for i,a in enumerate(images):
        raw=encode(a)
        small=cv2.resize(a,(240,180),interpolation=cv2.INTER_AREA)
        variants=dict(exact=raw,flip=encode(np.fliplr(a)),rotation=encode(np.rot90(a)),
                      intensity=encode(a.astype(float)*.8+20),resize=encode(small),
                      jpeg70=encode(a,"JPEG",quality=70),jpeg50=encode(a,"JPEG",quality=50),
                      resize_flip_jpeg=encode(np.fliplr(small),"JPEG",quality=70))
        for g,b in variants.items(): add(f"{i}_{g}",g,True,raw,b)
        add(f"{i}_shared","shared_layout",False,raw,encode(image(layout(i),i,3000+i)))
        add(f"{i}_altered","changed_strength",False,raw,encode(image(layout(i),i,4000+i,True)))
    for i,j in combinations(range(12),2):
        add(f"{i}_{j}","distinct_layout",False,encode(images[i]),encode(images[j]))
    for i in range(2):
        add(f"blank_{i}","blank",False,encode(np.full((240,320),230+i)),encode(np.full((240,320),235+i)))
    if len(rows)!=188 or sum(r["expected"] for r in rows)!=96 or len({r["case"] for r in rows})!=188:
        raise ValueError("Frozen case roster mismatch")
    groups={}
    for r in rows:
        g=groups.setdefault(r["group"],dict(n=0,v04_candidates=0,v04_queue=0,v07_review=0,v07_abstain=0,combined_queue=0))
        g["n"]+=1;g["v04_candidates"]+=r["v04"]["status"]=="candidate";g["v04_queue"]+=r["baseline_queue"]
        g["v07_review"]+=r["v07"]["status"]=="structural_review";g["v07_abstain"]+=r["v07"]["status"]=="abstain";g["combined_queue"]+=r["combined_queue"]
    old=sum(r["expected"] and r["baseline_queue"] for r in rows)
    new=sum(r["expected"] and r["combined_queue"] for r in rows)
    illegal=sum(r["v07"]["status"]=="candidate" for r in rows)
    gate=new>=86 and new>old and groups["distinct_layout"]["combined_queue"]<=6 and illegal==0
    summary=dict(status="completed",seed=SEED,positive_cases=96,negative_cases=92,baseline_positive_queue=old,
                 combined_positive_queue=new,illegal_candidate_outputs=illegal,gate=gate,groups=groups,
                 versions=dict(python=platform.python_version(),opencv=cv2.__version__,numpy=np.__version__,pillow=PIL.__version__),
                 real_images_screened=0)
    for name,value in (("summary.json",summary),("pairs.json",rows)):
        (out/name).write_text(json.dumps(value,indent=2,allow_nan=False)+"\n")
    print("BLOT_RETRIEVAL_SUMMARY "+json.dumps(summary,sort_keys=True))
    for name in ("summary.json","pairs.json"):
        print("BLOT_RETRIEVAL_SHA256",name,hashlib.sha256((out/name).read_bytes()).hexdigest())
    # This pilot is a technical completion report; preserve negative gate explicitly.
    # No success claim without the complete roster and scientific_gate field.
    print("::notice title=Scientific gate::"+("PASSED" if gate else "NOT MET"))
    return 0
if __name__=="__main__": raise SystemExit(main())
