# Experimentation Decision System

Compare campaign variants using daily aggregates. The report shows the estimated lift and whether the experiment meets the rollout criteria.

## 1. Executive summary

This repository implements a **reproducible A/B analysis** with a **pooled two-proportion z-test**, Wald confidence intervals for the rate difference, effect size (Cohen’s *h*), post-hoc power and MDE (normal approximation), **SRM screening** on impression allocation, **CPA guardrails**, and a **rule-based decision** (`rollout` / `hold` / `rollback`) tied to statistical results and stated business assumptions.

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
stats/proportions.py    (z-test, CI, Cohen's h)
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

**Important:** Pooled analysis treats impressions as **Bernoulli trials**. Real display experiments often need **user-level** randomization, **cluster-robust** errors (e.g. by day), and **pre-registration**; those are not modeled here by default.

## 5. Statistical methodology

| Output | Method |
|--------|--------|
| **H₀ / H₁** | Equality of two binomial proportions (two-sided by default); configurable in YAML. |
| **Test statistic** | Pooled two-proportion z-test (standard large-sample test). |
| **p-value** | Normal tail probability, also exported in scientific notation. |
| **CI for \(p_T - p_C\)** | Wald interval (unpooled SE). |
| **Effect size** | Cohen’s *h* on proportions. |
| **Power / MDE** | Normal approximation; post-hoc power for observed effect; MDE at power = 0.8. |

**Validation:** `pytest` checks z-statistic and p-value against `statsmodels.stats.proportion.proportions_ztest` on reference and live aggregates (`tests/test_stats.py`).

## 6. Decision logic

Order of evaluation (`decision_engine/rules.py`):

1. **Rollback:** primary significant **and** treatment rate **below** control (harm).
2. **Rollout:** primary significant, positive point estimate on primary, CPA guardrail satisfied, SRM policy not blocking, ROI vs experiment spend ≥ configured minimum (default 0).
3. **Hold:** default (includes non-significant results, significant uplift blocked by guardrails/SRM/ROI).

**SRM:** Chi-square vs expected control share; with huge *N*, trivial imbalances yield tiny p-values. The system only **flags** when the test is significant **and** absolute share deviation ≥ `min_absolute_share_deviation` (default 0.5 percentage points). Tune in `configs/experiment_config.yaml`.

## 7. Business impact

`decision_engine/rules.py` computes:

- **Experiment cost:** sum of daily `Spend (USD)` across arms.
- **Incremental purchases (counterfactual):** treatment purchases minus expected purchases if treatment impressions had converted at the **control** rate (transparent, conservative storytelling for “uplift” at observed volume).
- **Expected incremental net revenue:** incremental purchases × (`revenue_per_purchase_usd` − `variable_cost_per_purchase_usd`) from config.
- **Net vs experiment spend** and **ROI** vs total experiment spend.

All dollar assumptions are **explicit in YAML**; they are **not** estimated from the experiment.

## 8. Results (current run, illustrative)

On the bundled CSV (June 2024 aggregates), the pipeline typically finds a **statistically significant** lift on purchase conversion, **passes** CPA guardrails (treatment CPA lower than control in this dataset), **does not flag** SRM under the deviation gate, and returns **`rollout`** under default rules—**conditional on** the configured revenue and cost per purchase.

Re-run after changing `configs/experiment_config.yaml`; inspect `outputs/decision_summary.json` for the exact decision and rationale.

## 9. Limitations

- **Data:** Original dataset was for an exercise; do not treat conclusions as real-world truth.
- **Independence:** Day-level rows may correlate; ideal analysis uses **unit-level** assignment and hierarchical or clustered errors.
- **Multiple metrics:** No multiplicity correction across many outcomes; guardrails are limited to CPA + SRM as configured.
- **Causality:** Pooled campaign aggregates are weaker than logged randomization at user level.
- The upper tail uses the normal survival function. The bundled result is about 1.47 × 10⁻¹⁰². Both JSON fields use floating-point precision. Relative uplift is null if the control rate is zero.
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
