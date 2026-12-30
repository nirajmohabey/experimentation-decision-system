#!/usr/bin/env python3
"""
Data → aggregate → statistics → business impact → decision → JSON outputs.

Run from repository root:
  python scripts/run_pipeline.py
  python scripts/run_pipeline.py --config configs/experiment_config.yaml
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from decision_engine.rules import (
    compute_business_impact,
    decide,
    guardrails_pass,
)
from pipeline.aggregate import aggregate_arm, build_experiment_summary, load_config, load_daily_data
from pipeline.srm import srm_chisquare
from stats.clustered import day_level_ratio_test
from stats.power import mde_absolute_difference, post_hoc_power_two_proportion
from stats.proportions import cohen_h, difference_confidence_interval, two_proportion_z_test


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--config",
        type=Path,
        default=ROOT / "configs" / "experiment_config.yaml",
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=ROOT / "data" / "AB_testing_results.csv",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=ROOT / "outputs",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    df = load_daily_data(args.data)
    summary = build_experiment_summary(df, config)

    xc = summary["control"]["successes"]
    nc = summary["control"]["trials"]
    xt = summary["treatment"]["successes"]
    nt = summary["treatment"]["trials"]

    stat_cfg = config["statistics"]
    alt = stat_cfg.get("alternative", "two-sided")
    alpha = float(stat_cfg["alpha"])
    cl = float(stat_cfg["confidence_level"])

    test = two_proportion_z_test(xc, nc, xt, nt, alternative=alt)
    ci_low, ci_high = difference_confidence_interval(xc, nc, xt, nt, confidence_level=cl)
    primary = config["metrics"]["primary"]

    def daily(arm: str, column: str):
        return df.loc[df["Campaign Name"] == arm, primary[column]].to_numpy(dtype=float)

    arms = config["arms"]
    totals = [
        daily(arms[label], column)
        for label in ("control_label", "treatment_label")
        for column in ("numerator_column", "denominator_column")
    ]
    by_day = day_level_ratio_test(*totals, alternative=alt, confidence_level=cl)
    # A one-sided test for a gain cannot see harm, so rollback gets its own test.
    harm_p_value = (
        by_day.p_value if alt == "two-sided" else day_level_ratio_test(*totals, alternative="smaller").p_value
    )
    h_effect = cohen_h(test.control_rate, test.treatment_rate)

    p_pool = (xc + xt) / (nc + nt)
    achieved_power = post_hoc_power_two_proportion(xc, nc, xt, nt, alpha=alpha)
    mde_80 = mde_absolute_difference(nc, nt, p_pool, alpha=alpha, power=0.8)

    srm = None
    srm_cfg = config.get("srm_check", {})
    if srm_cfg.get("enabled", False):
        srm = srm_chisquare(
            nc,
            nt,
            expected_control_share=float(srm_cfg.get("expected_control_share", 0.5)),
            p_value_threshold=float(srm_cfg.get("p_value_threshold", 0.001)),
            min_absolute_share_deviation=float(
                srm_cfg.get("min_absolute_share_deviation", 0.005)
            ),
        )

    biz_cfg = config["business_assumptions"]
    spend_c = float(summary["control"].get("total_spend_usd", 0))
    spend_t = float(summary["treatment"].get("total_spend_usd", 0))
    business = compute_business_impact(
        xc,
        nc,
        xt,
        nt,
        spend_c,
        spend_t,
        float(biz_cfg["revenue_per_purchase_usd"]),
        float(biz_cfg["variable_cost_per_purchase_usd"]),
        biz_cfg.get("future_impressions_if_rollout"),
    )

    guard_ok, guard_reasons = guardrails_pass(summary, config)
    # The day-level test decides. The pooled test is reported for comparison only.
    decision, rationale = decide(
        by_day.p_value,
        alpha,
        test.rate_difference,
        guard_ok,
        business,
        float(config["decision_rules"]["rollout"].get("min_net_roi_vs_experiment_spend", 0.0)),
        config["decision_rules"],
        srm,
        config,
        harm_p_value=harm_p_value,
    )

    if guard_reasons:
        rationale = rationale + [f"guardrail_notes: {r}" for r in guard_reasons]

    experiment_results = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "experiment_id": config["experiment_id"],
        "hypotheses": config["hypotheses"],
        "primary_metric": summary["primary_metric"],
        "aggregation": summary,
        "decision_test": {
            "method": "day_level_ratio_test",
            "alternative": alt,
            "alpha": alpha,
            "confidence_level": cl,
            "days_control": by_day.n_days_control,
            "days_treatment": by_day.n_days_treatment,
            "rate_difference_treatment_minus_control": by_day.rate_difference,
            "standard_error": by_day.standard_error,
            "t_statistic": by_day.t_statistic,
            "degrees_of_freedom": by_day.degrees_of_freedom,
            "p_value": by_day.p_value,
            "harm_p_value": harm_p_value,
            "ci_difference": {"low": by_day.ci_low, "high": by_day.ci_high},
        },
        "statistical_test": {
            "note": "Comparison only. Treats impressions as independent, which daily totals do not support.",
            "method": "two_proportion_z_test_pooled",
            "alternative": alt,
            "alpha": alpha,
            "confidence_level": cl,
            "control_successes": xc,
            "control_trials": nc,
            "treatment_successes": xt,
            "treatment_trials": nt,
            "control_rate": test.control_rate,
            "treatment_rate": test.treatment_rate,
            "rate_difference_treatment_minus_control": test.rate_difference,
            "relative_uplift": test.relative_uplift,
            "z_statistic": float(test.z_statistic),
            "p_value": float(test.p_value),
            "p_value_scientific": f"{test.p_value:.6e}",
            "ci_difference_wald": {"low": ci_low, "high": ci_high},
            "cohen_h": h_effect,
            "pooled_rate": test.pooled_rate,
            "post_hoc_power_two_sided_approx": achieved_power,
            "mde_absolute_rate_difference_power_0.8": mde_80,
        },
        "srm": srm,
        "guardrails_passed": guard_ok,
        "guardrail_failures": guard_reasons,
    }

    decision_summary = {
        "generated_at_utc": experiment_results["generated_at_utc"],
        "experiment_id": config["experiment_id"],
        "decision": decision,
        "rationale": rationale,
        "business_impact": {
            "experiment_total_spend_usd": business.experiment_total_spend_usd,
            "comparison_spend_usd": business.comparison_spend_usd,
            "incremental_purchases_vs_control_counterfactual": business.incremental_purchases_vs_control_counterfactual,
            "expected_incremental_net_revenue_usd": business.expected_incremental_net_revenue_usd,
            "net_vs_experiment_spend_usd": business.net_vs_experiment_spend_usd,
            "roi_vs_experiment_spend": business.roi_vs_experiment_spend,
            "assumptions": business.assumptions,
        },
        "primary_p_value": by_day.p_value,
        "primary_significant_at_alpha": bool(by_day.p_value < alpha),
        "pooled_z_test_p_value_for_comparison": float(test.p_value),
    }

    args.out_dir.mkdir(parents=True, exist_ok=True)
    er_path = args.out_dir / "experiment_results.json"
    ds_path = args.out_dir / "decision_summary.json"
    with open(er_path, "w", encoding="utf-8") as f:
        json.dump(experiment_results, f, indent=2, allow_nan=False)
    with open(ds_path, "w", encoding="utf-8") as f:
        json.dump(decision_summary, f, indent=2, allow_nan=False)

    row = {
        "experiment_id": config["experiment_id"],
        "decision": decision,
        "control_rate": test.control_rate,
        "treatment_rate": test.treatment_rate,
        "p_value": by_day.p_value,
        "ci_low": by_day.ci_low,
        "ci_high": by_day.ci_high,
        "relative_uplift": test.relative_uplift,
        "net_vs_experiment_spend_usd": business.net_vs_experiment_spend_usd,
        "roi_vs_experiment_spend": "" if business.roi_vs_experiment_spend is None else business.roi_vs_experiment_spend,
    }
    pd.DataFrame([row]).to_csv(args.out_dir / "summary_table.csv", index=False)

    print(json.dumps({"wrote": [str(er_path), str(ds_path)], "decision": decision}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
