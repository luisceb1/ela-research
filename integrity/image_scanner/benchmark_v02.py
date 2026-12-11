"""Frozen held-out synthetic comparison of v0.1 and v0.2."""
import hashlib
import json
import platform
import sys
from pathlib import Path
from itertools import combinations
import cv2
import numpy as np
import PIL
from benchmark import base, encode
from scanner import compare as v01
from scanner_v02 import verify

SEED = 20270101
def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    bases = [base("micro" if i<8 else "blot", SEED+i, SEED+100+i) for i in range(16)]
    encoded = [encode(a) for a in bases]
    rows = []
    def add(case, group, expected, a, b):
        r = v01(a,b)
        rows.append(dict(case=case, group=group, expected_duplicate=expected,
                         v01=r, v02=verify(a,b,r)))
    def shrink(a):
        return cv2.resize(a, (192,144), interpolation=cv2.INTER_AREA)
    for i,a in enumerate(bases):
        crop = a[38:158,53:213]
        variants = dict(exact=encoded[i], jpeg=encode(a,"JPEG",quality=70),
                        resize=encode(shrink(a)), flip=encode(np.fliplr(a)),
                        rotation=encode(np.rot90(a)), intensity=encode(a.astype(float)*.8+20),
                        crop=encode(crop), crop_flip=encode(np.fliplr(crop)),
                        jpeg50=encode(a,"JPEG",quality=50),
                        resize_flip_jpeg=encode(np.fliplr(shrink(a)),"JPEG",quality=70))
        for kind,b in variants.items():
            add(f"{i}_{kind}",kind,True,encoded[i],b)
    for i,j in combinations(range(16),2):
        add(f"{i}_{j}","distinct_base",False,encoded[i],encoded[j])
    for i,a in enumerate(bases):
        b=base("micro" if i<8 else "blot", SEED+i, SEED+200+i)
        add(f"{i}_same_layout","same_layout",False,encoded[i],encode(b))
        add(f"{i}_same_layout_crop","same_layout_crop",False,encoded[i],encode(b[38:158,53:213]))
        add(f"{i}_same_layout_transformed","same_layout_transformed",False,encoded[i],
            encode(np.fliplr(shrink(b)),"JPEG",quality=70))
    for i in range(2):
        rng=np.random.default_rng(SEED+300+i)
        add(f"blank_{i}","low_information",False,encode(100+rng.normal(0,1,(192,256))),
            encode(105+rng.normal(0,1,(192,256))))
    if len(rows)!=330 or sum(r["expected_duplicate"] for r in rows)!=160:
        raise ValueError("Frozen roster mismatch")
    def summarize(key):
        groups={}
        for r in rows:
            g=groups.setdefault(r["group"],{"pairs":0,"candidates":0,"abstain":0})
            g["pairs"]+=1
            g["candidates"]+=r[key]["status"]=="candidate"
            g["abstain"]+=r[key]["status"]=="abstain"
        tp=sum(r["expected_duplicate"] and r[key]["status"]=="candidate" for r in rows)
        fp=sum(not r["expected_duplicate"] and r[key]["status"]=="candidate" for r in rows)
        return dict(tp=tp,fn=160-tp,fp=fp,negative_no_candidate=sum(not r["expected_duplicate"] and r[key]["status"]=="no_candidate" for r in rows),
                    positive_abstain=sum(r["expected_duplicate"] and r[key]["status"]=="abstain" for r in rows),
                    negative_abstain=sum(not r["expected_duplicate"] and r[key]["status"]=="abstain" for r in rows),
                    recall=tp/160,negative_candidate_rate=fp/170,groups=groups)
    a,b=summarize("v01"),summarize("v02")
    summary=dict(seed=SEED,positives=160,negatives=170,versions=dict(python=platform.python_version(),numpy=np.__version__,opencv=cv2.__version__,pillow=PIL.__version__),
                 v01=a,v02=b,passes_gate=b["groups"]["exact"]["candidates"]==16 and b["recall"]>=.9 and b["negative_candidate_rate"]<=.05 and b["fp"]<=a["fp"],
                 real_images_screened=0)
    (out/"pairs.json").write_text(json.dumps(rows,indent=2)+"\n")
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print("SIA05V02_SUMMARY "+json.dumps(summary,sort_keys=True))
    for r in rows:
        if (r["v02"]["status"]=="candidate")!=r["expected_duplicate"]:
            print("SIA05V02_ERROR "+json.dumps(r,sort_keys=True))
    for f in ("pairs.json","summary.json"):
        print("SIA05V02_SHA256",f,hashlib.sha256((out/f).read_bytes()).hexdigest())
    return 0 if summary["passes_gate"] else 1

if __name__=="__main__":
    raise SystemExit(main())
