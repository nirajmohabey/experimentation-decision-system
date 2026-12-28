"""Decision policy combinations, including relaxed requirements and safety gates."""

from itertools import product

import pytest

from decision_engine.rules import compute_business_impact, decide, guardrails_pass

# One extra purchase earns $12 against $10 in spend, an ROI of 0.20.
BUSINESS = compute_business_impact(10, 100, 11, 100, 5, 5, 12, 0, None)
ROLLOUT = ("require_primary_significant", "require_positive_point_estimate", "require_guardrails_ok")
ROLLBACK = ("require_primary_significant", "require_negative_point_estimate")


def decision(rules, *, p=0.01, difference=0.01, guardrails=True, flag=False, block=True, min_roi=0):
    return decide(
        p_value=p,
        alpha=0.05,
        rate_difference=difference,
        guardrails_ok=guardrails,
        business=BUSINESS,
        min_roi=min_roi,
        rules=rules,
        srm={"flag_srm": flag},
        config={"srm_check": {"fail_rollout_if_srm_flag": block}},
    )


@pytest.mark.parametrize("flags", list(product([True, False], repeat=3)))
def test_rollout_requires_only_enabled_checks(flags):
    rules = {"rollout": dict(zip(ROLLOUT, flags))}
    required = {key for key, enabled in rules["rollout"].items() if enabled}
    for p, difference, guardrails in product((0.01, 0.05), (0.01, 0.0, -0.01), (True, False)):
        observed = dict(zip(ROLLOUT, (p < 0.05, difference > 0, guardrails)))
        passed = {key for key, ok in observed.items() if ok}
        expected = "rollout" if required <= passed else "hold"
        actual, reasons = decision(rules, p=p, difference=difference, guardrails=guardrails)
        assert actual == expected, (flags, observed, reasons)
        assert reasons


@pytest.mark.parametrize("flags", list(product([True, False], repeat=2)))
def test_rollback_requires_only_enabled_checks_and_takes_priority(flags):
    rules = {"rollback": dict(zip(ROLLBACK, flags))}
    required = {key for key, enabled in rules["rollback"].items() if enabled}
    for p, difference in product((0.01, 0.05), (0.01, 0.0, -0.01)):
        observed = dict(zip(ROLLBACK, (p < 0.05, difference < 0)))
        passed = {key for key, ok in observed.items() if ok}
        # A flagged SRM blocks rollout, never a rollback.
        expected = "rollback" if required and required <= passed else "hold"
        actual, reasons = decision(rules, p=p, difference=difference, flag=True)
        assert actual == expected, (flags, observed, reasons)
        assert reasons


def test_default_safety_gates():
    rules = {"rollback": dict.fromkeys(ROLLBACK, True)}
    assert decision(rules)[0] == "rollout"
    assert decision(rules, p=0.05)[0] == "hold"
    assert decision(rules, difference=0)[0] == "hold"
    assert decision(rules, guardrails=False)[0] == "hold"
    assert decision(rules, flag=True)[0] == "hold"
    assert decision(rules, difference=-0.01, guardrails=False, flag=True)[0] == "rollback"


def test_relaxed_rollout_still_enforces_srm_and_roi_without_misleading_reasons():
    rules = {"rollout": dict.fromkeys(ROLLOUT, False)}
    options = {"p": 0.50, "difference": 0, "guardrails": False, "flag": True}
    actual, reasons = decision(rules, **options)
    assert actual == "hold" and "SRM" in " ".join(reasons)
    actual, reasons = decision(rules, **options, block=False, min_roi=0.21)
    assert actual == "hold" and "ROI" in " ".join(reasons)
    rules["rollout"]["min_net_roi_vs_experiment_spend"] = 0.20
    actual, reasons = decision(rules, **options, block=False, min_roi=0.21)
    assert actual == "rollout"
    assert "significant uplift" not in " ".join(reasons)
    assert "guardrails OK" not in " ".join(reasons)


def test_guardrail_cpa_threshold_and_undefined_control():
    summary = {"control": {"cost_per_purchase": 10}, "treatment": {"cost_per_purchase": 15}}
    config = {"guardrail_policy": {"max_cpa_ratio_treatment_vs_control": 1.5}}
    assert guardrails_pass(summary, config) == (True, [])
    summary["treatment"]["cost_per_purchase"] = 15.01
    assert not guardrails_pass(summary, config)[0]
    summary["control"]["cost_per_purchase"] = None
    assert guardrails_pass(summary, config)[0]
    config["guardrail_policy"]["skip_if_control_cpa_undefined"] = False
    assert not guardrails_pass(summary, config)[0]
