"""Exact power of the two-sided exact McNemar test under independent donors.

Pairs ~ Binomial; evaluable fraction e; discordance d among evaluable; share p of
discordants in one direction. Scenarios are illustrative, not predictions.
"""

import csv
import sys

from scipy.stats import binom


def power(n, e, d, p, alpha=0.05):
    total = 0.0
    for m in range(1, n + 1):
        k = list(range(m + 1))
        reject = 2 * binom.cdf([min(i, m - i) for i in k], m, 0.5) <= alpha
        total += binom.pmf(m, n, e * d) * sum(binom.pmf(k, m, p)[reject])
    return total


def main(path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pairs", "evaluable_fraction", "conditional_discordance",
                    "conditional_direction", "expected_discordant", "power"])
        for n in (10, 20, 38):
            for e in (0.5, 0.7, 0.9, 1):
                for d in (0.2, 0.4, 0.6):
                    for p in (0.5, 0.75, 0.8, 0.9):
                        w.writerow([n, e, d, p, round(n * e * d, 2),
                                    round(power(n, e, d, p), 5)])


if __name__ == "__main__":
    main(sys.argv[1])
