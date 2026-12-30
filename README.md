# Experimentation Decision System

Compare campaign variants using daily aggregates. The report shows the estimated lift and whether the experiment meets the rollout criteria.

## 1. Executive summary

This repository implements a **reproducible A/B analysis**. A **day-level ratio test** drives the decision, and a pooled two-proportion z-test is reported beside it for comparison. It also reports confidence intervals for the rate difference, effect size (Cohen’s *h*), post-hoc power and MDE (normal approximation), **SRM screening** on impression allocation, **CPA guardrails**, and a **rule-based decision** (`rollout` / `hold` / `rollback`) tied to statistical results and stated business assumptions.

Run: `python scripts/run_pipeline.py` → writes `outputs/experiment_results.json`, `outputs/decision_summary.json`, and `outputs/summary_table.csv`.

## 2. Problem

Product and growth teams need to turn experiment readouts into **consistent decisions**: when to ship a treatment, when to stop for harm, and when inconclusive results should not trigger a launch. This system encodes hypotheses, metrics, inference, and decision rules in **config + code**, not slide narrative.

## 3. System overview

```
data/AB_testing_results.csv
       ↓
pipeline/aggregate.py     (arm-level sums)
       ↓
pipeline/srm.py         (optional split check)
       ↓
stats/clustered.py      (day-level test and CI, used for the decision)
stats/proportions.py    (pooled z-test, CI, Cohen's h, for comparison)
stats/power.py          (post-hoc power, MDE @ 80%)
       ↓
decision_engine/rules.py (ROI + guardrails + decision)
       ↓
outputs/*.json, summary_table.csv
```

- **Configuration:** `configs/experiment_config.yaml` (hypotheses, metric columns, α, business assumptions, decision thresholds).
- **Entry point:** `scripts/run_pipeline.py`.

## 4. Data

- **File:** `data/AB_testing_results.csv` — one row per calendar day per arm (`Control Campaign`, `Test Campaign`).
- **Primary metric (single definition):**  
  \(\text{CR} = \sum\text{Purchased} / \sum\text{Total Impressions}\) within each arm, then compared across arms.

Semantics and limitations of aggregation (including synthetic/teaching provenance) are documented in **`data/DGP.md`**.

**Important:** The data is daily totals, so the **day** is the unit of analysis, not the impression. Real display experiments also need **user-level** randomization and **pre-registration**, which daily totals cannot provide.

## 5. Statistical methodology

| Output | Method |
|--------|--------|
| **H₀ / H₁** | Equality of two binomial proportions (two-sided by default); configurable in YAML. |
| **Decision test** | Day-level ratio test. Each arm's error comes from how its days depart from its overall rate (delta method), with Welch degrees of freedom. |
| **Comparison test** | Pooled two-proportion z-test. It assumes independent impressions and is not used for the decision. |
| **p-value** | `primary_p_value` is the day-level p-value. The pooled one is exported as `pooled_z_test_p_value_for_comparison`. |
| **CI for \(p_T - p_C\)** | Day-level t interval for the decision. The pooled Wald interval sits in the comparison section. |
| **Effect size** | Cohen’s *h* on proportions. |
| **Power / MDE** | Comparison section only, under the independent-impression assumption. Normal approximation; post-hoc power for observed effect; MDE at power = 0.8. |

**Validation:** `pytest` checks z-statistic and p-value against `statsmodels.stats.proportion.proportions_ztest` on reference and live aggregates (`tests/test_stats.py`). `tests/test_clustered.py` checks the day-level test against Welch's t-test and simulates experiments with no real effect: the day-level test stays near its 5% false alarm rate while the pooled test fires in most of them.

## 6. Decision logic

Order of evaluation (`decision_engine/rules.py`):

1. **Rollback:** harm is significant **and** the treatment rate is **below** control. A two-sided test covers both directions. With a one-sided `alternative`, a separate test for harm is run.
2. **Rollout:** primary significant, positive point estimate on primary, CPA guardrail satisfied, SRM policy not blocking, ROI vs experiment spend ≥ configured minimum (default 0).
3. **Hold:** default (includes non-significant results, significant uplift blocked by guardrails/SRM/ROI).

**SRM:** Chi-square vs expected control share; with huge *N*, trivial imbalances yield tiny p-values. The system only **flags** when the test is significant **and** absolute share deviation ≥ `min_absolute_share_deviation` (default 0.5 percentage points). Tune in `configs/experiment_config.yaml`.

## 7. Business impact

`decision_engine/rules.py` computes:

- **Experiment cost:** sum of daily `Spend (USD)` across arms.
- **Incremental purchases (counterfactual):** treatment purchases minus expected purchases if treatment impressions had converted at the **control** rate (transparent, conservative storytelling for “uplift” at observed volume).
- **Expected incremental net revenue:** incremental purchases × (`revenue_per_purchase_usd` − `variable_cost_per_purchase_usd`) from config.
- **Net vs experiment spend** and **ROI** vs total experiment spend. With `future_impressions_if_rollout`, purchases and spend are scaled together, so the horizon alone does not change the ROI.

All dollar assumptions are **explicit in YAML**; they are **not** estimated from the experiment.

## 8. Results (current run, illustrative)

On the bundled CSV (June 2024 aggregates) the test arm converts at 0.641% against 0.511%. Daily rates swing far more than that gap, so the day-level test gives p = 0.34 with a 95% interval of -0.14 to +0.40 percentage points. The decision is **`hold`**. The pooled z-test on the same totals gives p of about 1.5 × 10⁻¹⁰², and earlier versions returned `rollout` from it. CPA guardrails pass and SRM is not flagged.

Re-run after changing `configs/experiment_config.yaml`; inspect `outputs/decision_summary.json` for the exact decision and rationale.

## 9. Limitations

- **Data:** Original dataset was for an exercise; do not treat conclusions as real-world truth.
- **Independence:** Days are treated as independent of each other. Neighbouring days can still be related, and 30 days per arm is a small sample. **Unit-level** assignment logs would be better.
- **Multiple metrics:** No multiplicity correction across many outcomes; guardrails are limited to CPA + SRM as configured.
- **Causality:** Pooled campaign aggregates are weaker than logged randomization at user level.
- The upper tail uses the normal survival function. For the bundled data the pooled p-value is about 1.47 × 10⁻¹⁰². Both JSON fields use floating-point precision. Relative uplift is null if the control rate is zero.
- A false requirement skips its check. With both rollback requirements disabled the rollback rule is inactive. Disabling only the negative-direction check allows a significant positive effect to trigger rollback.

## Repository layout

| Path | Role |
|------|------|
| `data/` | Input CSV + DGP notes |
| `configs/` | Experiment + business assumptions |
| `pipeline/` | Load, aggregate, SRM |
| `stats/` | Inference and power helpers |
| `decision_engine/` | ROI + decisions |
| `scripts/run_pipeline.py` | End-to-end run |
| `tests/` | Statistical and SRM checks |
| `outputs/` | Generated artifacts (re-run to refresh) |

## Requirements

```bash
pip install -r requirements.txt
python scripts/run_pipeline.py
python -m pytest tests -q
```

Reproducibility: analysis is deterministic given fixed inputs and config (timestamps in JSON will vary).
