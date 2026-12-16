"""Rank-based statistics with explicit sample and numerical guards."""

import numpy as np


def ranks(values):
    arr = np.asarray(values, dtype=float)
    if not np.isfinite(arr).all():
        raise ValueError("nonfinite rank input")
    order = np.argsort(arr, kind="stable")
    out = np.empty(len(arr), dtype=float)
    i = 0
    while i < len(arr):
        j = i + 1
        while j < len(arr) and arr[order[j]] == arr[order[i]]:
            j += 1
        out[order[i:j]] = (i + j - 1) / 2 + 1
        i = j
    return out


def pearson(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    x = x - x.mean()
    y = y - y.mean()
    den = float(np.linalg.norm(x) * np.linalg.norm(y))
    return float(np.clip(np.dot(x, y) / den, -1, 1)) if den > 1e-10 else None


def spearman(x, y, minimum=10):
    return pearson(ranks(x), ranks(y)) if len(x) >= minimum else None


def residual_correlation(x, y, design):
    design = np.asarray(design, dtype=float)
    if not np.isfinite(design).all():
        return None, "nonfinite_design"
    if np.linalg.matrix_rank(design) != design.shape[1]:
        return None, "singular_design"
    if np.linalg.cond(design) > 1e8:
        return None, "ill_conditioned_design"
    rx = x - design @ np.linalg.lstsq(design, x, rcond=None)[0]
    ry = y - design @ np.linalg.lstsq(design, y, rcond=None)[0]
    corr = pearson(rx, ry)
    return corr, "ok" if corr is not None else "zero_residual_variance"
