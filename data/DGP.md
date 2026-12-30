# Data generating process (observed dataset)

## Source

The file `AB_testing_results.csv` contains **daily campaign aggregates** for June 2024: two arms (`Control Campaign`, `Test Campaign`). Each row is one calendar day for one arm.

## Semantics (aligned with analysis)

| Column | Role |
|--------|------|
| `Total Impressions` | Denominator for **primary** conversion (trials). |
| `Purchased` | Primary **success** count (conversions). |
| `Spend (USD)` | Daily media/campaign spend (cost input for CPA and ROI). |
| `Website Click Through` | Clicks; used for CTR guardrail only. |

## Primary metric (single definition end-to-end)

\[
\text{CR} = \frac{\sum \text{Purchased}}{\sum \text{Total Impressions}}
\]

Aggregation is **within arm, across days** in the observation window. The decision uses the daily rows (`stats/clustered.py`). The comparison z-test uses pooled counts \((x, n)\) per arm.

## Synthetic / teaching context

This dataset was produced for an exercise; **treat effect estimates as illustrative**, not evidence about a real product. In production you would:

- Randomize **users** (or stable units), not rely on day-level aggregates without a unit-level assignment log.
- Model **day-level correlation** (e.g. mixed effects or cluster bootstrap by day) if the same population is exposed across days.
- Pre-register hypotheses, MDE, and stopping rules.

The decision test treats days as independent units. The pooled z-test additionally assumes **independent Bernoulli trials per impression**, which this data does not support: daily counts vary hundreds of times more than that model allows.
