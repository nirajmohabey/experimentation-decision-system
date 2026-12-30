"""Explicit, reproducible decision rules."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

Decision = Literal["rollout", "hold", "rollback"]


@dataclass(frozen=True)
class BusinessImpact:
    experiment_total_spend_usd: float
    comparison_spend_usd: float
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
    Scales revenue and spend to future_impressions_if_rollout / n_t if set (proportional),
    so a longer rollout does not raise the ROI by itself.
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
    comparison_spend = experiment_spend * scale
    net_vs_spend = expected_incremental_net_revenue - comparison_spend
    roi = (net_vs_spend / comparison_spend) if comparison_spend > 0 else None

    return BusinessImpact(
        experiment_total_spend_usd=experiment_spend,
        comparison_spend_usd=float(comparison_spend),
        incremental_purchases_vs_control_counterfactual=float(incremental_scaled),
        expected_incremental_net_revenue_usd=float(expected_incremental_net_revenue),
        net_vs_experiment_spend_usd=float(net_vs_spend),
        roi_vs_experiment_spend=float(roi) if roi is not None else None,
        assumptions={
            "revenue_per_purchase_usd": revenue_per_purchase,
            "variable_cost_per_purchase_usd": variable_cost_per_purchase,
            "counterfactual": "treatment arm impressions at control conversion rate",
            "scale_applied": scale,
            "scale_applies_to": "incremental purchases and spend",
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
    harm_p_value: float | None = None,
) -> tuple[Decision, list[str]]:
    """Check rollback first, then rollout, otherwise hold.

    A disabled requirement imposes no condition. Rollback needs at least one
    active trigger so an omitted or fully disabled policy cannot match every run.

    A one-sided test for a gain gives a p-value near 1 when the change does harm, so
    rollback needs ``harm_p_value``, from a test that can see harm. It defaults to
    ``p_value``, which is right for a two-sided test.
    """
    sig = p_value < alpha
    harm_sig = (p_value if harm_p_value is None else harm_p_value) < alpha
    rollback_cfg = rules.get("rollback", {})
    require_sig = rollback_cfg.get("require_primary_significant", True)
    require_negative = rollback_cfg.get("require_negative_point_estimate", True)
    if (
        rollback_cfg
        and (require_sig or require_negative)
        and (not require_sig or (harm_sig if require_negative else sig or harm_sig))
        and (not require_negative or rate_difference < 0)
    ):
        if require_sig and require_negative:
            return "rollback", ["Significant negative effect on primary metric → rollback."]
        trigger = "Statistically significant effect" if require_sig else "Negative point estimate"
        return "rollback", [f"{trigger} meets the configured rollback rule."]

    rollout_cfg = rules.get("rollout", {})
    blockers: list[str] = []
    if rollout_cfg.get("require_primary_significant", True) and not sig:
        blockers.append("Primary not significant at alpha → hold.")
    if rollout_cfg.get("require_positive_point_estimate", True) and not rate_difference > 0:
        blockers.append("Primary point estimate is not positive → hold.")
    if rollout_cfg.get("require_guardrails_ok", True) and not guardrails_ok:
        blockers.append("Required guardrails failed → hold.")
    if srm and srm.get("flag_srm") and config.get("srm_check", {}).get("fail_rollout_if_srm_flag", True):
        blockers.append("SRM flagged → hold.")

    roi = business.roi_vs_experiment_spend
    threshold = float(rollout_cfg.get("min_net_roi_vs_experiment_spend", min_roi))
    roi_ok = roi >= threshold if roi is not None else threshold <= 0
    if not roi_ok:
        blockers.append("ROI requirement unmet → hold.")
    if blockers:
        return "hold", blockers
    if sig and rate_difference > 0 and guardrails_ok:
        return "rollout", ["Primary significant uplift, guardrails OK, ROI rule satisfied → rollout."]
    return "rollout", ["All enabled rollout requirements are satisfied."]
