"""Two-sample tests and effect sizes for binomial proportions."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

from scipy import stats


Alternative = Literal["two-sided", "larger", "smaller"]


@dataclass(frozen=True)
class TwoProportionResult:
    control_rate: float
    treatment_rate: float
    rate_difference: float
    relative_uplift: float | None
    z_statistic: float
    p_value: float
    pooled_rate: float


def risk_difference(p_control: float, p_treatment: float) -> float:
    return p_treatment - p_control


def cohen_h(p_control: float, p_treatment: float) -> float:
    """Cohen's h for difference in proportions (arcsine transformation)."""
    return 2.0 * (
        math.asin(math.sqrt(max(min(p_treatment, 1.0), 0.0)))
        - math.asin(math.sqrt(max(min(p_control, 1.0), 0.0)))
    )


def two_proportion_z_test(
    x_control: int,
    n_control: int,
    x_treatment: int,
    n_treatment: int,
    alternative: Alternative = "two-sided",
) -> TwoProportionResult:
    """
    Pooled two-proportion z-test (standard test for H0: p_t = p_c).

    x_* : success counts; n_* : trial counts.
    """
    if n_control <= 0 or n_treatment <= 0:
        raise ValueError("n_control and n_treatment must be positive.")
    if not (0 <= x_control <= n_control and 0 <= x_treatment <= n_treatment):
        raise ValueError("Success counts must lie in [0, n].")

    p_c = x_control / n_control
    p_t = x_treatment / n_treatment
    diff = p_t - p_c
    rel = (diff / p_c) if p_c > 0 else None

    p_pool = (x_control + x_treatment) / (n_control + n_treatment)
    se = math.sqrt(p_pool * (1.0 - p_pool) * (1.0 / n_control + 1.0 / n_treatment))
    if se == 0:
        z = 0.0
    else:
        z = diff / se

    if alternative == "two-sided":
        p_value = 2.0 * stats.norm.sf(abs(z))
    elif alternative == "larger":
        p_value = stats.norm.sf(z)
    elif alternative == "smaller":
        p_value = stats.norm.cdf(z)
    else:
        raise ValueError("Expected two-sided, larger or smaller")

    p_value = min(max(p_value, 0.0), 1.0)

    return TwoProportionResult(
        control_rate=p_c,
        treatment_rate=p_t,
        rate_difference=diff,
        relative_uplift=rel,
        z_statistic=z,
        p_value=p_value,
        pooled_rate=p_pool,
    )


def difference_confidence_interval(
    x_control: int,
    n_control: int,
    x_treatment: int,
    n_treatment: int,
    confidence_level: float = 0.95,
) -> tuple[float, float]:
    """Wald confidence interval for (p_treatment - p_control) — unpooled SE."""
    p_c = x_control / n_control
    p_t = x_treatment / n_treatment
    z = stats.norm.ppf((1 + confidence_level) / 2)
    se = math.sqrt(p_c * (1 - p_c) / n_control + p_t * (1 - p_t) / n_treatment)
    d = p_t - p_c
    return (d - z * se, d + z * se)
