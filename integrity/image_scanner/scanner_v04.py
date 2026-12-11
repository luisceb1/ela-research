"""Conservative exact-luminance fallback; structural review is not verification."""
import cv2
import numpy as np
from scanner import compare as v01, decode, orientations
from scanner_v02 import verify

def exact_geometry(a, b):
    # No relaxation for flat or near-flat images.
    if min(float(a.std()), float(b.std())) < 8:
        return None
    for label, x in orientations(b):
        if a.shape == x.shape and np.array_equal(a, x):
            return {"method":"exact_luminance_geometry", "orientation":label}
    for role, large, small in (("a_contains_b",a,b),("b_contains_a",b,a)):
        for label,x in orientations(small):
            h,w=x.shape
            if h>large.shape[0] or w>large.shape[1] or not .20<=x.size/large.size<=.80:
                continue
            # Floating-point matching only proposes a location.
            # Exact array equality, not the matching score, admits a candidate.
            _,_,(left,top),_=cv2.minMaxLoc(cv2.matchTemplate(large,x,cv2.TM_SQDIFF))
            if np.array_equal(large[top:top+h,left:left+w],x):
                return {"method":"exact_luminance_crop","orientation":label,
                        "role":role,"bbox_xywh":[left,top,w,h]}
    return None

def compare(raw_a, raw_b):
    first=v01(raw_a,raw_b)
    second=verify(raw_a,raw_b,first)
    result=dict(second,v02_status=second["status"],v02_method=second["method"])
    if second["status"]!="abstain":
        # Explicit residual rejection is never overridden.
        return result
    exact=exact_geometry(decode(raw_a),decode(raw_b))
    if exact:
        result.update(exact)
        result["status"]="candidate"
        return result
    if first["status"]=="candidate" and second["method"]=="residual_low_information":
        result.update(status="structural_review",method="unverified_structure")
    return result
