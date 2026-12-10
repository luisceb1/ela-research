"""Bounded candidate screen for user-supplied raster panels; not a fraud detector."""
import hashlib
import io
import warnings
import cv2
import numpy as np
from PIL import Image

MAX_BYTES = 4 * 1024 * 1024

def decode(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("Encoded size exceeds cap")
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        with Image.open(io.BytesIO(raw)) as im:
            if im.format not in {"PNG", "JPEG", "TIFF"} or getattr(im, "n_frames", 1) != 1:
                raise ValueError("Unsupported format or multiple frames")
            if not all(64 <= n <= 1024 for n in im.size):
                raise ValueError("Decoded dimensions outside cap")
            return np.array(im.convert("L"), dtype=np.float32)

def highpass(a):
    return a - cv2.GaussianBlur(a, (0, 0), 2)

def corr(a, b):
    a = a.astype(np.float64).ravel()
    b = b.astype(np.float64).ravel()
    a -= a.mean()
    b -= b.mean()
    norm = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / norm) if norm > 0 else None

def orientations(a):
    for k in range(4):
        b = np.rot90(a, k)
        yield f"rot{k*90}", np.ascontiguousarray(b)
        yield f"rot{k*90}_flip", np.ascontiguousarray(np.fliplr(b))

def dhash(a):
    r = cv2.resize(a, (9, 8), interpolation=cv2.INTER_AREA)
    return r[:, 1:] > r[:, :-1]

def compare(raw_a, raw_b):
    a, b = decode(raw_a), decode(raw_b)
    ha, hb = hashlib.sha256(raw_a).hexdigest(), hashlib.sha256(raw_b).hexdigest()
    result = {"sha256_a": ha, "sha256_b": hb}
    if ha == hb:
        return dict(result, status="candidate", method="exact_bytes")
    if any(x.std() < 8 or highpass(x).std() < 2 for x in (a, b)):
        return dict(result, status="abstain", method="low_information")
    a128 = cv2.resize(a, (128, 128), interpolation=cv2.INTER_AREA)
    ah = dhash(a)
    for label, x in orientations(b):
        ar = (x.shape[1]/x.shape[0])/(a.shape[1]/a.shape[0])
        if abs(ar - 1) > .03:
            continue
        d = int(np.count_nonzero(ah != dhash(x)))
        c = corr(a128, cv2.resize(x, (128, 128), interpolation=cv2.INTER_AREA))
        if d <= 8 and c is not None and c >= .96:
            return dict(result, status="candidate", method="global", orientation=label,
                        hamming=d, correlation=c)
    best = None
    for role, large, small in (("a_contains_b", a, b), ("b_contains_a", b, a)):
        for label, x in orientations(small):
            h, w = x.shape
            if h > large.shape[0] or w > large.shape[1] or not .20 <= x.size/large.size <= .80:
                continue
            response = cv2.matchTemplate(large, x, cv2.TM_CCOEFF_NORMED)
            _, score, _, (left, top) = cv2.minMaxLoc(response)
            if score < .98:
                continue
            patch = large[top:top+h, left:left+w]
            detail = corr(highpass(patch), highpass(x))
            if detail is not None and detail >= .85:
                candidate = dict(result, status="candidate", method="crop", orientation=label,
                                 role=role, correlation=float(score), detail_correlation=detail,
                                 bbox_xywh=[left, top, w, h])
                if best is None or score > best["correlation"]:
                    best = candidate
    return best or dict(result, status="no_candidate", method="none")
