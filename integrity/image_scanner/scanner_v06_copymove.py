"""Bounded within-panel translation candidates, not a manipulation classifier."""
import cv2
import numpy as np
from scanner import decode, highpass, corr

TILE=32
STEP=16

def verify(a,b):
    if min(float(a.std()),float(b.std()))<8:
        return None
    ha,hb=highpass(a),highpass(b)
    if min(float(ha.std()),float(hb.std()))<2:
        return None
    c,r=corr(a,b),corr(ha,hb)
    if c is None or r is None or c<.98 or r<.80:
        return None
    return {"structure":c,"residual":r}

def compare(raw):
    a=decode(raw)
    h,w=a.shape
    if max(h,w)>512:
        return dict(status="abstain",method="dimension_cap",candidates=[])
    if float(a.std())<8:
        return dict(status="abstain",method="low_information",candidates=[])
    coords,desc=[],[]
    for y in range(0,h-TILE+1,STEP):
        for x in range(0,w-TILE+1,STEP):
            p=a[y:y+TILE,x:x+TILE]
            if float(p.std())<8 or float(highpass(p).std())<2:
                continue
            d=cv2.resize(p,(16,16),interpolation=cv2.INTER_AREA).ravel()
            d=d-d.mean()
            n=float(np.linalg.norm(d))
            if n==0:
                continue
            coords.append((y,x))
            desc.append(d/n)
    if len(coords)<2:
        return dict(status="no_candidate",method="insufficient_blocks",candidates=[],eligible_blocks=len(coords))
    ds=np.asarray(desc,dtype=np.float32)
    matches=cv2.BFMatcher(cv2.NORM_L2).knnMatch(ds,ds,k=min(12,len(ds)))
    seen=set()
    support={}
    for i,neighbors in enumerate(matches):
        for m in neighbors:
            j=m.trainIdx
            if i==j:
                continue
            u,v=sorted((coords[i],coords[j]))
            if (u,v) in seen:
                continue
            seen.add((u,v))
            y,x=u; yy,xx=v
            dy,dx=yy-y,xx-x
            if max(abs(dy),abs(dx))<48:
                continue
            if verify(a[y:y+TILE,x:x+TILE],a[yy:yy+TILE,xx:xx+TILE]) is not None:
                support.setdefault((dy,dx),set()).add((y,x))
    candidates=[]
    for (dy,dx),points in sorted(support.items()):
        squares=[]
        for y,x in sorted(points):
            if not {(y,x),(y+STEP,x),(y,x+STEP),(y+STEP,x+STEP)}<=points:
                continue
            yy,xx=y+dy,x+dx
            p,q=a[y:y+48,x:x+48],a[yy:yy+48,xx:xx+48]
            scores=verify(p,q)
            if scores is not None:
                squares.append(dict(source_xywh=[x,y,48,48],target_xywh=[xx,yy,48,48],**scores))
        if squares:
            candidates.append(dict(displacement_xy=[dx,dy],verified_tiles=len(points),
                                   qualifying_squares=len(squares),first_square=squares[0]))
    return dict(status="candidate" if candidates else "no_candidate",method="translated_grid",
                eligible_blocks=len(coords),candidates=candidates)
