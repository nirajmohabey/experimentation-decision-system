"""Two-arm test for a ratio metric when the data is a set of daily totals.

A pooled z-test treats every impression as an independent trial. Conversion moves from day to
day, so impressions on one day are related and the pooled test is far too confident. Here the
day is the unit: the standard error comes from how each day departs from its arm's overall rate
(linearization, also called the delta method).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy import stats

from stats.proportions import Alternative

MIN_DAYS = 2


@dataclass(frozen=True)
class DayLevelResult:
    rate_difference: float
    standard_error: float
    t_statistic: float
    degrees_of_freedom: float
    p_value: float
    ci_low: float
    ci_high: float
    n_days_control: int
    n_days_treatment: int


def ratio_and_standard_error(successes: np.ndarray, trials: np.ndarray) -> tuple[float, float]:
    """Overall rate for one arm and its day-level standard error."""
    x, n = np.asarray(successes, dtype=float), np.asarray(trials, dtype=float)
    if x.shape != n.shape or x.ndim != 1 or len(x) < MIN_DAYS:
        raise ValueError(f"Each arm needs successes and trials for at least {MIN_DAYS} days.")
    if not (np.isfinite(x).all() and np.isfinite(n).all()) or (x < 0).any() or (n < 0).any() or n.sum() <= 0:
        raise ValueError("Daily successes and trials must be finite, nonnegative and not all zero.")
    rate = x.sum() / n.sum()
    residual = x - rate * n
    days = len(x)
    variance = (residual**2).sum() / (days * (days - 1)) / n.mean() ** 2
    return float(rate), math.sqrt(variance)


def day_level_ratio_test(
    x_control: np.ndarray,
    n_control: np.ndarray,
    x_treatment: np.ndarray,
    n_treatment: np.ndarray,
    alternative: Alternative = "two-sided",
    confidence_level: float = 0.95,
) -> DayLevelResult:
    p_c, se_c = ratio_and_standard_error(x_control, n_control)
    p_t, se_t = ratio_and_standard_error(x_treatment, n_treatment)
    diff, se = p_t - p_c, math.hypot(se_c, se_t)
    days_c, days_t = len(x_control), len(x_treatment)
    if se == 0:
        # No day-to-day variation at all. There is nothing to estimate an error from.
        raise ValueError("Daily rates do not vary, so a day-level error cannot be estimated.")
    df = se**4 / (se_c**4 / (days_c - 1) + se_t**4 / (days_t - 1))  # Welch-Satterthwaite
    t = diff / se
    if alternative == "two-sided":
        p = 2.0 * stats.t.sf(abs(t), df)
    elif alternative == "larger":
        p = stats.t.sf(t, df)
    elif alternative == "smaller":
        p = stats.t.cdf(t, df)
    else:
        raise ValueError("Expected two-sided, larger or smaller")
    margin = stats.t.ppf((1 + confidence_level) / 2, df) * se
    return DayLevelResult(diff, se, float(t), float(df), float(p), float(diff - margin), float(diff + margin), days_c, days_t)
