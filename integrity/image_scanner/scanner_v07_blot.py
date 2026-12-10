"""Low-information dark-band structural retrieval, NEVER a verified candidate."""
import cv2
import numpy as np
from scanner import decode, orientations, corr

def signal(a):
    s=np.maximum(cv2.GaussianBlur(a,(0,0),12)-cv2.GaussianBlur(a,(0,0),1.5),0)
    peak=float(s.max())
    support=s>=max(2,.15*peak)
    return s,support,peak

def compare(raw_a,raw_b):
    a,b=decode(raw_a),decode(raw_b)
    best=None
    sufficient=0
    for name,x in orientations(b):
        ar=(x.shape[1]/x.shape[0])/(a.shape[1]/a.shape[0])
        if abs(ar-1)>.03: continue
        h,w=min(a.shape[0],x.shape[0]),min(a.shape[1],x.shape[1])
        if min(h,w)<64: continue
        sa,ma,pa=signal(cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA))
        sb,mb,pb=signal(cv2.resize(x,(w,h),interpolation=cv2.INTER_AREA))
        if min(pa,pb)<4 or min(ma.mean(),mb.mean())<.01: continue
        sufficient+=1
        union=ma|mb
        r=corr(sa[union],sb[union])
        iou=float((ma&mb).sum()/union.sum())
        if r is not None and r>=.95 and iou>=.70:
            item=dict(status="structural_review",method="dark_signal_structure_unverified",orientation=name,
                      signal_correlation=r,support_iou=iou,support_fraction=[float(ma.mean()),float(mb.mean())],
                      signal_peaks=[pa,pb],common_size=[w,h])
            if best is None or r>best["signal_correlation"]: best=item
    return best or dict(status="no_candidate" if sufficient else "abstain",
                        method="no_structural_match" if sufficient else "insufficient_signal",
                        sufficient_orientations=sufficient)
