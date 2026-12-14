"""Fixed design for the 2026-11-11 paired STMN2 analyses."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PairedDesign:
    baseline_pairs: int = 45
    minimum_support: int = 20
    group: str = "ALS Spectrum MND"
    rin_thresholds: tuple[int, ...] = (6, 7)
    max_rin_difference: int = 1
    minimum_pairs: int = 10
    minimum_adjusted_pairs: int = 20
    minimum_distinct: int = 5
    automated_prep: str = "Automated KAPA Total"


DESIGN = PairedDesign()
