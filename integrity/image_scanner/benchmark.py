"""Deterministic synthetic-only benchmark. No scientific image inputs."""
import io
import json
import platform
import sys
from pathlib import Path
from itertools import combinations
import cv2
import numpy as np
import PIL
from PIL import Image
from scanner import compare

SEED = 20261210
def encode(a, fmt="PNG", **kwargs):
    f = io.BytesIO()
    Image.fromarray(np.uint8(np.clip(a, 0, 255))).save(f, format=fmt, **kwargs)
    return f.getvalue()

def base(kind, layout_seed, noise_seed):
    rng = np.random.default_rng(layout_seed)
    noise = np.random.default_rng(noise_seed)
    y, x = np.mgrid[:192, :256]
    if kind == "micro":
        a = np.full(x.shape, 30., dtype=float)
        for _ in range(28):
            cx, cy = rng.uniform(5, 250), rng.uniform(5, 185)
            sx, sy = rng.uniform(3, 13, 2)
            a += rng.uniform(45, 145)*np.exp(-.5*((x-cx)/sx)**2-.5*((y-cy)/sy)**2)
    else:
        a = np.full(x.shape, 210., dtype=float)
        for cx in (32, 80, 128, 176, 224):
            for cy in (56, 125):
                sx, sy = rng.uniform(8, 15), rng.uniform(2, 6)
                a -= rng.uniform(55, 150)*np.exp(-.5*((x-cx-rng.uniform(-3,3))/sx)**2-.5*((y-cy-rng.uniform(-4,4))/sy)**2)
    a += noise.normal(0, 7, a.shape)
    return np.uint8(np.clip(a, 0, 255))

def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    bases = [base("micro" if i<6 else "blot", SEED+i, SEED+100+i) for i in range(12)]
    encoded = [encode(a) for a in bases]
    rows = []
    def add(case, group, expected, a, b):
        rows.append(dict(case=case, group=group, expected_duplicate=expected, **compare(a,b)))
    for i, a in enumerate(bases):
        crop = a[38:158, 53:213]
        variants = {
            "exact": encoded[i], "jpeg": encode(a, "JPEG", quality=70),
            "resize": encode(cv2.resize(a, (192,144), interpolation=cv2.INTER_AREA)),
            "flip": encode(np.fliplr(a)), "rotation": encode(np.rot90(a)),
            "intensity": encode(a.astype(float)*.8+20),
            "crop": encode(crop), "crop_flip": encode(np.fliplr(crop)),
        }
        for kind,b in variants.items():
            add(f"{i}_{kind}",kind,True,encoded[i],b)
    for i,j in combinations(range(12),2):
        add(f"{i}_{j}","distinct_base",False,encoded[i],encoded[j])
    for i,a in enumerate(bases):
        b=base("micro" if i<6 else "blot", SEED+i, SEED+200+i)
        add(f"{i}_same_layout","same_layout",False,encoded[i],encode(b))
    for i in range(2):
        rng=np.random.default_rng(SEED+300+i)
        a=encode(100+rng.normal(0,1,(192,256)))
        b=encode(105+rng.normal(0,1,(192,256)))
        add(f"blank_{i}","low_information",False,a,b)
    if len(rows)!=176:
        raise ValueError("Benchmark roster changed")
    groups={}
    for r in rows:
        g=groups.setdefault(r["group"],{"pairs":0,"candidates":0,"abstain":0})
        g["pairs"]+=1
        g["candidates"]+=r["status"]=="candidate"
        g["abstain"]+=r["status"]=="abstain"
    tp=sum(r["expected_duplicate"] and r["status"]=="candidate" for r in rows)
    fp=sum(not r["expected_duplicate"] and r["status"]=="candidate" for r in rows)
    summary={"seed":SEED,"versions":{"python":platform.python_version(),"numpy":np.__version__,
              "pillow":PIL.__version__,"opencv":cv2.__version__},
             "positives":96,"negatives":80,"tp":tp,"fn":96-tp,"fp":fp,"tn_or_abstain":80-fp,
             "recall":tp/96,"negative_candidate_rate":fp/80,"groups":groups,
             "passes_gate":groups["exact"]["candidates"]==12 and tp/96>=.9 and fp/80<=.05,
             "real_images_screened":0}
    (out/"pairs.json").write_text(json.dumps(rows,indent=2)+"\n")
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print("SIA05_SUMMARY "+json.dumps(summary,sort_keys=True))
    for r in rows:
        if (r["status"]=="candidate")!=r["expected_duplicate"]:
            print("SIA05_ERROR "+json.dumps(r,sort_keys=True))
    return 0 if summary["passes_gate"] else 1

if __name__=="__main__":
    raise SystemExit(main())
