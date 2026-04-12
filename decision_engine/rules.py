"""Explicit, reproducible decision rules."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

Decision = Literal["rollout", "hold", "rollback"]


@dataclass(frozen=True)
class BusinessImpact:
    experiment_total_spend_usd: float
    incremental_purchases_vs_control_counterfactual: float
    expected_incremental_net_revenue_usd: float
    net_vs_experiment_spend_usd: float
    roi_vs_experiment_spend: float | None
    assumptions: dict[str, Any]


def compute_business_impact(
    x_c: int,
    n_c: int,
    x_t: int,
    n_t: int,
    spend_control: float,
    spend_treatment: float,
    revenue_per_purchase: float,
    variable_cost_per_purchase: float,
    future_impressions_if_rollout: int | None,
) -> BusinessImpact:
    """
    Counterfactual: had treatment impressions converted at control rate,
    we would expect p_c * n_t purchases; observed x_t → incremental purchases.
    Scales to future_impressions_if_rollout / n_t if set (proportional).
    """
    p_c = x_c / n_c if n_c else 0.0
    expected_under_control = p_c * n_t
    incremental = x_t - expected_under_control

    scale = 1.0
    if future_impressions_if_rollout is not None and n_t > 0:
        scale = future_impressions_if_rollout / n_t

    incremental_scaled = incremental * scale
    net_per = revenue_per_purchase - variable_cost_per_purchase
    expected_incremental_net_revenue = incremental_scaled * net_per

    experiment_spend = spend_control + spend_treatment
    net_vs_spend = expected_incremental_net_revenue - experiment_spend
    roi = (net_vs_spend / experiment_spend) if experiment_spend > 0 else None

    return BusinessImpact(
        experiment_total_spend_usd=experiment_spend,
        incremental_purchases_vs_control_counterfactual=float(incremental_scaled),
        expected_incremental_net_revenue_usd=float(expected_incremental_net_revenue),
        net_vs_experiment_spend_usd=float(net_vs_spend),
        roi_vs_experiment_spend=float(roi) if roi is not None else None,
        assumptions={
            "revenue_per_purchase_usd": revenue_per_purchase,
            "variable_cost_per_purchase_usd": variable_cost_per_purchase,
            "counterfactual": "treatment arm impressions at control conversion rate",
            "scale_applied": scale,
        },
    )


def guardrails_pass(
    summary: dict[str, Any],
    config: dict[str, Any],
) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    gp = config.get("guardrail_policy", {})
    max_ratio = float(gp.get("max_cpa_ratio_treatment_vs_control", 1e9))
    skip_undef = gp.get("skip_if_control_cpa_undefined", True)

    c = summary["control"]
    t = summary["treatment"]
    cpa_c = c.get("cost_per_purchase")
    cpa_t = t.get("cost_per_purchase")

    if cpa_c is not None and cpa_t is not None and cpa_c > 0:
        if cpa_t > max_ratio * cpa_c:
            reasons.append(
                f"treatment_cpa ({cpa_t:.2f}) > {max_ratio} * control_cpa ({cpa_c:.2f})"
            )
    elif (cpa_c is None or cpa_c == 0) and not skip_undef:
        reasons.append("control CPA undefined or zero; cannot evaluate CPA guardrail.")

    return (len(reasons) == 0, reasons)


def decide(
    p_value: float,
    alpha: float,
    rate_difference: float,
    guardrails_ok: bool,
    business: BusinessImpact,
    min_roi: float,
    rules: dict[str, Any],
    srm: dict[str, Any] | None,
    config: dict[str, Any],
) -> tuple[Decision, list[str]]:
    """
    Priority: rollback → rollout → hold.
    """
    rationale: list[str] = []
    sig = p_value < alpha
    dr = rules

    rollback_cfg = dr.get("rollback", {})
    if (
        rollback_cfg.get("require_primary_significant", False)
        and sig
        and rollback_cfg.get("require_negative_point_estimate", False)
        and rate_difference < 0
    ):
        rationale.append("Significant negative effect on primary metric → rollback.")
        return "rollback", rationale

    rollout_cfg = dr.get("rollout", {})
    roi_ok = True
    roi = business.roi_vs_experiment_spend
    min_r = float(rollout_cfg.get("min_net_roi_vs_experiment_spend", 0.0))
    if roi is not None:
        roi_ok = roi >= min_r
    else:
        roi_ok = min_r <= 0

    srm_blocks = False
    srm_cfg = config.get("srm_check", {})
    if (
        srm
        and srm.get("flag_srm")
        and srm_cfg.get("fail_rollout_if_srm_flag", True)
    ):
        srm_blocks = True

    if (
        rollout_cfg.get("require_primary_significant", True)
        and sig
        and rollout_cfg.get("require_positive_point_estimate", True)
        and rate_difference > 0
        and (not rollout_cfg.get("require_guardrails_ok", True) or guardrails_ok)
        and not srm_blocks
        and roi_ok
    ):
        rationale.append("Primary significant uplift, guardrails OK, ROI rule satisfied → rollout.")
        return "rollout", rationale

    if sig and rate_difference > 0 and not guardrails_ok:
        rationale.append("Uplift significant but guardrails failed → hold.")
        return "hold", rationale
    if sig and rate_difference > 0 and srm_blocks:
        rationale.append("Uplift significant but SRM flagged → hold.")
        return "hold", rationale
    if sig and rate_difference > 0 and not roi_ok:
        rationale.append("Uplift significant but ROI below threshold → hold.")
        return "hold", rationale
    if not sig:
        rationale.append("Primary not significant at alpha → hold.")
        return "hold", rationale
    if rate_difference <= 0 and not sig:
        rationale.append("No significant effect; point estimate not positive → hold.")
        return "hold", rationale

    rationale.append("Default hold.")
    return "hold", rationale
