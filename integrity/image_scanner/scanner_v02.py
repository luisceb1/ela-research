"""Second-stage residual verification for v0.1 candidates."""
import cv2
import numpy as np
from scanner import compare as compare_v01, decode, orientations, corr

THRESHOLD = .25

def residual_score(a, b):
    h = min(a.shape[0], b.shape[0])
    w = min(a.shape[1], b.shape[1])
    a, b = [cv2.resize(x, (w, h), interpolation=cv2.INTER_AREA) for x in (a, b)]
    def grad(x):
        s = cv2.GaussianBlur(x, (0, 0), 2)
        return cv2.magnitude(cv2.Sobel(s, cv2.CV_32F, 1, 0, ksize=3),
                             cv2.Sobel(s, cv2.CV_32F, 0, 1, ksize=3)) / (s.std() + 1e-6)
    g = grad(a) + grad(b)
    mask = g <= np.quantile(g, .5)
    ra, rb = [(x-cv2.GaussianBlur(x, (0, 0), .8))[mask] for x in (a, b)]
    if min(ra.std(), rb.std()) < .5:
        return None
    return corr(ra, rb)

def verify(raw_a, raw_b, first):
    result = dict(first, stage1_status=first["status"], stage1_method=first["method"])
    if first["status"] != "candidate" or first["method"] == "exact_bytes":
        return result
    a, b = decode(raw_a), decode(raw_b)
    if first["method"] == "global":
        oriented = dict(orientations(b))[first["orientation"]]
        score = residual_score(a, oriented)
    elif first["method"] == "crop":
        large, small = (a,b) if first["role"] == "a_contains_b" else (b,a)
        x,y,w,h = first["bbox_xywh"]
        patch = large[y:y+h, x:x+w]
        oriented = dict(orientations(small))[first["orientation"]]
        score = residual_score(patch[4:-4,4:-4], oriented[4:-4,4:-4])
    else:
        raise ValueError("Unexpected stage 1 method")
    result["residual_correlation"] = score
    if score is None:
        result.update(status="abstain", method="residual_low_information")
    elif score < THRESHOLD:
        result.update(status="no_candidate", method="residual_rejected")
    else:
        result["method"] = first["method"] + "_verified"
    return result

def compare(raw_a, raw_b):
    return verify(raw_a, raw_b, compare_v01(raw_a, raw_b))
