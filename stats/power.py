"""Power and minimum detectable effect (normal approximation, two-sided)."""

from __future__ import annotations

import math

from scipy import stats


def post_hoc_power_two_proportion(
    x_control: int,
    n_control: int,
    x_treatment: int,
    n_treatment: int,
    alpha: float = 0.05,
) -> float:
    """
    Approximate achieved power for detecting the *observed* difference
    under a z-test with pooled variance (two-sided).
    """
    p_c = x_control / n_control
    p_t = x_treatment / n_treatment
    delta = abs(p_t - p_c)
    if delta == 0:
        return alpha

    z_alpha = stats.norm.ppf(1 - alpha / 2)
    # Non-centrality under alternative using unpooled SE at observed rates
    se_alt = math.sqrt(p_c * (1 - p_c) / n_control + p_t * (1 - p_t) / n_treatment)
    if se_alt == 0:
        return 1.0 if delta > 0 else alpha
    ncp = delta / se_alt
    # Power ≈ P(|Z| > z_alpha) where Z ~ N(ncp, 1) for large samples
    return float(
        1 - stats.norm.cdf(z_alpha - ncp) + stats.norm.cdf(-z_alpha - ncp)
    )


def mde_absolute_difference(
    n_control: int,
    n_treatment: int,
    p_pool: float,
    alpha: float = 0.05,
    power: float = 0.8,
) -> float:
    """
    Minimum absolute detectable difference |p_t - p_c| (symmetric) at given
    sample sizes, using pooled SE under H0 and normal approximation.
    """
    z_alpha = stats.norm.ppf(1 - alpha / 2)
    z_beta = stats.norm.ppf(power)
    se0 = math.sqrt(p_pool * (1 - p_pool) * (1 / n_control + 1 / n_treatment))
    if se0 == 0:
        return 0.0
    return float((z_alpha + z_beta) * se0)
