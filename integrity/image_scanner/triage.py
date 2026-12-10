"""Evidence-preserving triage, not a finding of scientific misconduct."""
ALLOWED = {
    "whole_panel": {
        "candidate": {"exact_bytes": "A", "exact_luminance_geometry": "A",
                      "exact_luminance_crop": "A", "global_verified": "B",
                      "crop_verified": "B"},
    },
    "partial_overlap": {"candidate": {"partial_local_geometry_residual": "B"}},
    "within_panel": {"candidate": {"translated_grid": "B"}},
}
ORDER = {"A": 0, "B": 1, "C": 2, "D": 3, "E": 4}
LABELS = {
    "A": "exact-match candidate",
    "B": "algorithmically supported candidate",
    "C": "unverified structural review",
    "D": "insufficient information or coverage",
    "E": "no candidate detected in evaluated scope",
}

def classify(module, result):
    if module not in ALLOWED or not isinstance(result, dict):
        raise ValueError("Unknown module or invalid result")
    status = result.get("status")
    method = result.get("method")
    if not isinstance(method, str) or not method:
        raise ValueError("Missing method")
    if status == "candidate":
        tier = ALLOWED[module]["candidate"].get(method)
        if tier is None:
            raise ValueError("Unrecognized candidate evidence")
        if module == "within_panel" and not result.get("candidates"):
            raise ValueError("Copy-move candidate has no localization")
        return tier
    if status == "structural_review":
        return "C"
    if status == "abstain":
        return "D"
    if status == "no_candidate":
        return "E"
    raise ValueError("Unknown status")

def summarize(results):
    if not results or set(results) not in ({"whole_panel", "partial_overlap"},
                                            {"within_panel"}):
        raise ValueError("Incomplete or unexpected module roster")
    evidence = {k: {"tier": classify(k, v), "result": v} for k, v in results.items()}
    tiers = {x["tier"] for x in evidence.values()}
    tier = min(tiers, key=ORDER.__getitem__)
    # Triage priority is not a pooled statistic or independent confirmation.
    return {"priority": tier, "label": LABELS[tier],
            "modules": evidence, "human_review_required": tier in ("A", "B", "C"),
            "mixed_module_outcomes": len(tiers)>1,
            "coverage_limitations_present": "D" in tiers or any(
                x["result"].get("method") in ("insufficient_features", "insufficient_mutual_matches",
                    "insufficient_blocks", "geometry_gate", "overlap_gate") for x in evidence.values()),
            "scientific_misconduct_inference": False,
            "negative_is_clearance": False}
