"""Conditional support under independent retention of observed groups."""

import math


def tail(n, f, k):
    """Return P(X >= k) and log10 P(X < k) for X ~ Binomial(n, f)."""
    if type(n) is not int or n < 0 or type(k) is not int or k < 1:
        raise ValueError(
            "Expected a nonnegative count and a positive integer threshold"
        )
    if type(f) not in (float, int) or not 0 <= f <= 1:
        raise ValueError("Retention probability outside [0, 1]")
    if n < k or f == 0:
        return 0.0, 0.0
    if f == 1:
        return 1.0, -math.inf
    log_terms = [
        math.log(math.comb(n, j)) + j * math.log(f) + (n - j) * math.log1p(-f)
        for j in range(k)
    ]
    peak = max(log_terms)
    log_failure = min(
        0.0, peak + math.log(math.fsum(math.exp(x - peak) for x in log_terms))
    )
    probability = -math.expm1(log_failure)
    if probability < 0.5:
        # Preserve the published summation order when both powers stay normal.
        # Otherwise a factor can underflow before multiplication by the coefficient.
        if n <= 1024 and n * min(math.log(f), math.log1p(-f)) > -700:
            probability = math.fsum(
                math.comb(n, j) * f**j * (1 - f) ** (n - j) for j in range(k, n + 1)
            )
        else:
            probability = math.fsum(_upper_terms(n, f, k))
        log_failure = math.log1p(-probability)
    return probability, log_failure / math.log(10)


def _upper_terms(n, f, k):
    """Avoid converting very large binomial coefficients to floats."""
    term = math.exp(
        math.log(math.comb(n, k)) + k * math.log(f) + (n - k) * math.log1p(-f)
    )
    for j in range(k, n + 1):
        if term == 0:
            break
        yield term
        term *= ((n - j) / (j + 1)) * (f / (1 - f))


def bounds(left, right):
    """Fréchet bounds for two marginal probabilities with unknown dependence."""
    if not (0 <= left <= 1 and 0 <= right <= 1):
        raise ValueError("Invalid marginal probability")
    return max(0.0, left + right - 1.0), min(left, right)


def retained_rows(rows, fields, threshold, fractions):
    """Yield per-library probabilities without assuming edge independence."""
    for row in rows:
        eligible = int(row["eligible_groups"])
        left, right, single = (
            int(row[fields[key]]) for key in ("left", "right", "single")
        )
        counts = [left, right, single, *(int(row[key]) for key in fields["canonical"])]
        if any(count < 0 or count > eligible for count in counts):
            raise ValueError("Support outside eligible group count")
        for fraction in fractions:
            pl, ll = tail(left, fraction, threshold)
            pr, lr = tail(right, fraction, threshold)
            ps, ls = tail(single, fraction, threshold)
            low, high = bounds(pl, pr)
            yield dict(
                label=row["label"],
                condition=row["condition"],
                fraction=fraction,
                left_count=left,
                right_count=right,
                single_count=single,
                p_left=pl,
                p_right=pr,
                p_both_lower=low,
                p_both_upper=high,
                p_single=ps,
                log10_failure_left=ll,
                log10_failure_right=lr,
                log10_failure_single=ls,
            )
