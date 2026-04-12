# Portfolio positioning pass

Positioning summary for repos on `G:\` (this Cursor workspace is **Market Research and Competitive Analysis**; other projects live in sibling folders). **Custom-Agent-Skills-master** is omitted as tooling/meta, not a hiring signal for DS roles.

---

## 1. Portfolio structure (flagship vs supporting)

| Tier | Project (folder) | Primary signal |
|------|------------------|----------------|
| **Flagship** | **Agentic AI Customer Support System** | Traceable multi-step agent: routing, tools, templates, offline eval—no LLM in the hot path. |
| **Flagship** | **AI-Enhanced Business Process Optimization** | End-to-end ML + FastAPI + scenario/optimize layer + drift/retrain signals + Docker/CI. |
| **Flagship** | **Airflow ETL Pipeline** (“Commerce Product Data Platform”) | Orchestrated batch ETL, SCD2, DQ gates, incremental loads, ops realism. |
| **Flagship** | **Market Research and Competitive Analysis** (Experimentation Decision System) | Pooled inference, SRM policy, guardrails, explicit rollout/hold/rollback + JSON contracts. |
| **Flagship** | **contextroute** | Evaluation-driven hybrid RAG: intent boosts, optional rerank, traces, gold-set sweeps. |
| **Flagship** | **AMD Market Basket Analysis** | Association mining (Apriori / FP-Growth / PCY / Spark), correctness checks vs reference. |
| **Supporting** | **Credit Risk Classification** | Underwriting-style three-way policy + cost-based threshold on validation. |
| **Supporting** | **Customer Segmentation Using Clustering** | k-means/GMM, stability, segment → action mapping. |
| **Supporting** | **Loyalty Forecaster Predictive Model** (README: Customer Retention Decision System) | Churn scores → tiered retention actions + explicit P&L assumptions. |
| **Supporting** | **Amazon Sales Analysis** | Metrics + analytics + decision layer aligned to one curated dataset / Tableau. |
| **Supporting** | **conversational-product-discovery** | Local Streamlit/FastAPI + embeddings + hybrid recs; honestly scoped demo. |
| **Supporting** | **churn-prediction-system** | Churn pipeline + SHAP + optional SQL—**overlaps Loyalty Forecaster**; use for “interpretability depth” or **hide one** on a one-page resume. |
| **Supporting** | **StockSensei** | Explainable BUY/SELL/HOLD from features + ARIMA as weak signal; good for “honest scope” story, not core FAANG signal. |

**De-duplication rule (critical):** On resume/GitHub pin list, show **at most one** of **Loyalty Forecaster** vs **churn-prediction-system** unless you label them *decision policy* vs *model interpretability case study* and use **non-overlapping bullets**.

---

## 2. One-line positioning (each project)

1. **Agentic AI Customer Support** — Deterministic support automation: routed tools, session memory, structured traces, and offline routing eval without generative risk in core paths.
2. **AI-Enhanced BPO** — Regressor selection with permutation importance, shared KPI math across predict/simulate/optimize, prediction logging, drift vs training, containerized API.
3. **Airflow ETL Pipeline** — Product dimension SCD2 with watermarked incremental extract, staging, and fail-fast data quality for multi-source retail feeds.
4. **Experimentation Decision System** (Market Research repo) — Config-driven A/B analysis: z-test, CIs, effect size, power/MDE, SRM gating, CPA guardrails, ROI-linked rollout rules.
5. **ContextRoute** — Multi-source technical-support RAG with hybrid retrieval, intent-based source priors, optional cross-encoder rerank, and traceable pipeline logs.
6. **AMD Market Basket Analysis** — From baskets to rules at scale: multiple miners, Spark option, API/CLI, Apriori as correctness reference.
7. **Credit Risk Classification** — Default probability + validation-tuned cost objective + approve/review/reject band with portfolio-style reporting.
8. **Customer Segmentation (Clustering)** — Behavior-based cardholder segments with silhouette-driven k, stability (ARI), and rule-based CRM-style actions.
9. **Loyalty Forecaster / Retention** — Churn risk model competition (LR vs RF), SMOTE on train only, validation-tuned tier thresholds under stated unit economics.
10. **Amazon Sales Analysis** — Single-run platform: validated ingest → KPIs → analytics JSON → guarded recommendations + BI parity checks.
11. **conversational-product-discovery** — Small-catalog semantic search + hybrid recommenders + Streamlit UI, explicit synthetic/public data stance.
12. **churn-prediction-system** — Stratified train/test churn pipeline with XGBoost, metrics artifacts, and SHAP summaries for attribution discussion.
13. **StockSensei** — Multi-factor scoring plus ARIMA direction as a supporting input, with aligned textual rationale (not price oracle claims).

---

## 3. Final resume bullets (3–5 per project)

*Verbs and outcomes are tied to what each README claims; no fabricated business lift.*

### Agentic AI Customer Support System

- Built a **deterministic** multi-agent support pipeline: router → tool execution → template response composition with **structured traces** for audit/debug.
- Implemented **session memory** and follow-up routing using last resolved entities to reduce brittle single-turn parsers.
- Defined **confidence tiers** that block tool calls on ambiguous/low-trust routes with explicit fallback behavior.
- Shipped **offline evaluation** over labeled intent/tool expectations to report routing quality as code, not vibes.
- Exposed the same logic via **CLI and optional FastAPI** for demo and integration-style interviews.

### AI-Enhanced Business Process Optimization

- Designed a **layered system**: validated ingest → feature store pattern → sklearn pipelines (linear, RF, XGBoost) with **test-set model selection**.
- Centralized KPI math in a **BusinessMetricsCalculator** reused across predict, simulate, and optimize endpoints.
- Persisted **permutation importance** and training **reference stats** for drift comparison against live predictions.
- Added **JSONL prediction logging**, feedback hook, and **retrain advisor** driven by drift signals.
- Containerized with **Docker/Compose** and **CI** for repeatable builds.

### Airflow ETL Pipeline (Commerce Product Data Platform)

- Implemented **Airflow 2.8** DAG for **incremental** extract, staging, curated snapshot, and **SCD Type 2** merge into a warehouse dimension.
- Enforced **natural key + source_system** modeling and **current-row uniqueness** for non-global product IDs.
- Added **hard DQ checks**: nulls, duplicates, allowed domains, OLTP↔curated parity, SCD temporal invariants.
- Integrated **Pydantic settings** and **Airflow connections** to keep secrets out of source.
- Supported optional **S3/MinIO** archive and **idempotent** retries with bounded concurrency.

### Experimentation Decision System (repo: Market Research and Competitive Analysis)

- Implemented **pooled two-proportion z-tests**, **Wald CIs** for rate differences, **Cohen’s h**, and **post-hoc power / MDE** with **statsmodels-validated** p-values/z-stats in tests.
- Added **SRM screening** with a **practical deviation gate** so huge samples do not false-block on trivial split noise.
- Encoded **guardrails** (e.g., CPA ratio) and **explicit decisions**: rollout / hold / rollback from config + computed ROI vs experiment spend.
- Produced **reproducible artifacts**: `experiment_results.json`, `decision_summary.json`, and a CSV summary from one command.
- Documented **metric definitions and DGP limitations** (aggregates vs user-level randomization) for defensible interview discussion.

### ContextRoute

- Built **hybrid dense + BM25** retrieval with **intent-based additive boosts** to reflect source authority in support corpora.
- Implemented optional **cross-encoder reranking** with **normalized score blending** and a documented default α choice tied to **gold-set MRR**.
- Logged **pipeline traces** (query, scores, latency) for debugging retrieval vs generation.
- Supported **OpenAI-backed answers** or **retrieval-only** formatted answers when no API key is present.
- Treated evaluation as **relative configuration comparison** on a small gold set—no absolute production metric claims.

### AMD Market Basket Analysis

- Implemented **Apriori, PCY, FP-Growth**, and optional **PySpark** miners behind a unified pipeline and config.
- Validated **PCY pair counts** and **FP-Growth itemsets** against **Apriori** on each run for regression safety.
- Exposed **CLI and FastAPI** “customers who bought X” style recommendations with **confidence/lift**.
- Used **deterministic synthetic baskets by default** so CI/portfolio review needs no mystery downloads.
- Documented a strict **CSV contract** for optional real basket data.

### Credit Risk Classification

- Framed lending as **ranking + operating point**: train LR and RF with **class weighting**, report policy metrics beyond AUC.
- Tuned a **cost-based approval threshold** on **validation only**, then froze for test reporting.
- Implemented **three-way routing**: auto-approve, manual review band, auto-reject around the optimized cutoff.
- Reported **approval volume**, default rates on auto-approvals, and **expected loss** style summaries under stated simplifications.
- Provided **validation scripts** to lock system invariants as code.

### Customer Segmentation Using Clustering

- Built an end-to-end pipeline: impute/scale → **K-Means** with grid **k** by silhouette → **GMM** benchmark.
- Quantified **partition stability** with mean **ARI** across alternative seeds vs a baseline run.
- Generated **cluster profiles** on raw-scale means for business-readable interpretation.
- Mapped clusters to **named segments and recommended actions** via explicit priority rules vs portfolio baselines.
- Single **config-driven** entrypoint with CSV/JSON outputs for downstream CRM/analytics.

### Loyalty Forecaster Predictive Model (Customer Retention Decision System)

- Enforced **leakage-safe** preprocessing with **abort-on-forbidden-column** guards for extended dumps.
- Compared **logistic regression vs random forest** on **validation average precision** under imbalance; applied **SMOTE on train only**.
- Tuned **two-tier probability cutoffs** on validation to maximize **stated net-benefit** under configurable intervention costs.
- Exported **per-customer decisions** (no action / campaign / retention program) and **test metrics** including calibration bins.
- Separated **scenario economics** from causal claims (documented as illustrative without A/B proof).

### Amazon Sales Analysis

- Built a **single source of truth** pipeline producing **Parquet + BI CSV** with shared metric definitions.
- Layered **metrics → analytics → decision intelligence** with rules that cite underlying KPIs and assumptions.
- Added **consistency checks** across Parquet-derived JSON and published artifacts to prevent “two numbers” debates.
- Packaged **Tableau** and static previews as **consumption**, not the source of truth.
- One-command **run_platform** for repeatable stakeholder outputs.

### conversational-product-discovery

- Implemented **sentence-transformer embeddings** in **SQLite** with **cosine retrieval** and keyword fallback.
- Combined **hybrid, content, and popularity** recommenders with **offline overlap/sanity metrics** on the API.
- Built **Streamlit + FastAPI** split for a local demo with **no committed API keys**.
- Documented **synthetic + public API** catalog construction and explicit **non-production** scope.

### churn-prediction-system

- Ran an end-to-end **CSV (optional SQL) pipeline**: preprocess → **XGBoost** vs logistic baseline → held-out metrics.
- Exported **ROC/PR-related artifacts** and **Brier**-style evaluation suitable for ranking/calibration discussion.
- Generated **SHAP** summaries for **global attribution** with explicit non-causal interpretation.
- Framed **unit economics** as **user-supplied scenarios** without fabricated ROI.
- Optional **Streamlit** UI for exploration.

### StockSensei

- Engineered **trend, volatility, momentum, and market-regime** features with **yfinance** ingestion and optional cache.
- Used **ARIMA(1,1,1)** only as a **directional hint**, combined via **explicit scoring** into BUY/SELL/HOLD.
- Ensured **reasoning strings** derive only from factors that fired, keeping narrative aligned to logic.
- Exposed **CLI + Flask JSON API + minimal browser UI** for the same pipeline.
- Stated clearly that the system is **not** a precision price forecaster—decision transparency over accuracy hype.

---

## 4. Optimal project order (resume + GitHub pins)

**Order (strongest → supporting, skill arc):**

1. Agentic AI Customer Support
2. AI-Enhanced BPO
3. Airflow ETL Pipeline
4. Experimentation Decision System
5. ContextRoute
6. AMD Market Basket Analysis
7. Credit Risk Classification
8. Customer Segmentation
9. Amazon Sales Analysis
10. Loyalty Forecaster **or** churn-prediction-system *(pick one for resume)*
11. conversational-product-discovery
12. StockSensei

**Logic:** Lead with **systems + eval + traceability**, then **platform/ETL**, then **experimentation**, then **GenAI retrieval**, then **classic algorithms**, then **risk/segmentation/analytics**, then **honest demos**.

---

## 5. LinkedIn / portfolio summary (concise)

**Headline option:** Data Scientist / ML Engineer — Experimentation, Decision Systems & Data Platforms

**About (short):**

I build **end-to-end data and ML systems** where the hard part isn’t only the model—it’s the **metric definition, operating point, and policy** that turn scores into actions. My work spans **orchestrated ETL and warehouse patterns**, **config-driven experimentation and guardrails**, **retrieval systems with evaluation harnesses**, and **services with logging, drift checks, and reproducible artifacts**. I’m explicit about **limitations and assumptions** (synthetic data, aggregates vs user-level experiments, non-causal interpretability) so decisions stay **defensible in production conversations**.

---

## 6. Interview talking points (per project)

For each: **30s pitch → technical hooks → likely Q → tight answer.**

### Agentic AI Customer Support

- **30s:** Deterministic support stack: router picks intent/tool, tools return structured data, response agent uses templates; full trace for debugging; offline eval on routing.
- **Hooks:** Confidence gating, session follow-ups, tie-break priority order, no LLM on critical path.
- **Q:** Why no LLM? **A:** Reproducibility, compliance, and testability—show traces and exact branches.
- **Q:** How do you know it works? **A:** Labeled JSON eval set; report accuracy per intent/tool; discuss failure buckets.

### AI-Enhanced BPO

- **30s:** Regressors compared on held-out error; same KPI code in API routes; monitoring compares live features to training reference; Dockerized service.
- **Hooks:** Permutation importance, drift z-scores, retrain advisor, optimization under constraints.
- **Q:** Is XGBoost “interpretable”? **A:** Importance + scenario simulator for what-if; separate business rules for recommendations.
- **Q:** Production readiness? **A:** Honest: demo-grade; call out what’s missing (auth, load tests, real feature store).

### Airflow ETL

- **30s:** Batch DAG moves OLTP → staging → curated → SCD2 dimension with DQ gates and incremental watermarks.
- **Hooks:** SCD2 keys, partial unique index on current row, SHA gate on file feed.
- **Q:** Why SCD2? **A:** Attribute history without losing prior state; point-in-time analytics.
- **Q:** Idempotency? **A:** Retries, max_active_runs, explicit merge semantics—cite what the repo actually implements.

### Experimentation Decision System

- **30s:** Pooled proportion test + CIs + effect sizes; SRM with practical flag; CPA guardrails; ROI rule maps to rollout/hold/rollback; pytest vs statsmodels.
- **Hooks:** Wald vs pooled test, why deviation gate on SRM, counterfactual incremental purchases.
- **Q:** Is daily data i.i.d.? **A:** No—README acknowledges user-level randomization and clustering as upgrades.
- **Q:** p-value tiny / JSON zero? **A:** Use scientific string field; discuss multiple testing not yet handled.

### ContextRoute

- **30s:** Hybrid retrieval + intent boosts + optional CE rerank; traces; gold-set sweeps for relative tuning.
- **Hooks:** Min-max norm per pool, α blend, FAISS flat IP on normalized embeddings.
- **Q:** Hallucinations? **A:** SOP prompt + optional retrieval-only mode; cite synthetic corpus limits.
- **Q:** Why keyword intent? **A:** Deterministic, cheap baseline; acknowledge coarse buckets.

### AMD Market Basket

- **30s:** Several mining algorithms with Spark option; correctness cross-checks to Apriori; API surfaces rules.
- **Hooks:** PCY hashing, FP-Growth conditional trees, lift/confidence.
- **Q:** Production recsys? **A:** Association rules are interpretable baselines; real systems need online features and exploration.

### Credit Risk

- **30s:** Two models, cost-based threshold on validation, three-way policy, expected loss style summaries.
- **Hooks:** FP cost scales with exposure×LGD; FN opportunity cost as configurable constant.
- **Q:** Synthetic data? **A:** Yes—frame as methodology demo; real origination needs time-based splits and calibration monitoring.

### Customer Segmentation

- **30s:** Silhouette k selection, stability via ARI, profiles drive named segments and action rules.
- **Hooks:** StandardScaler, median imputation, priority rules vs portfolio means.
- **Q:** Business validation? **A:** Internal metrics only; next step is holdout uplift or qualitative stakeholder review.

### Loyalty Forecaster

- **30s:** Leakage guards, SMOTE on train, model pick by val AP, tier thresholds tuned on val net benefit, test calibration table.
- **Q:** SMOTE concerns? **A:** Train only; discuss overfitting and alternative class weights.
- **Q:** Causal ROI? **A:** No—economics are scenario; need experiments for true lift.

### Amazon Sales

- **30s:** One pipeline feeds metrics, analytics, and decision JSON; consistency checks vs Parquet.
- **Q:** What’s “decision intelligence”? **A:** Guarded rules with cited metrics and conservative impact math per README.

### conversational-product-discovery

- **30s:** Local demo: embeddings + hybrid search + recommenders; explicit data sources; sanity metrics not A/B.
- **Q:** Scale? **A:** Thousands of rows, in-process search—prototype scope by design.

### churn-prediction-system

- **30s:** Standard ML churn stack with SHAP for global attribution; optional SQL source.
- **Q:** SHAP causal? **A:** No—association on model; interventions need experiments.

### StockSensei

- **30s:** Features + weak ARIMA hint → score → action with reasoning tied to factors.
- **Q:** Financial advice? **A:** Educational portfolio piece; not validated for trading.

---

## 7. Consistency check

| Check | Status |
|--------|--------|
| **Terminology** | Standardize on **“decision system”** for policy/threshold repos; **“experimentation system”** for A/B; **“agentic”** only for the support router; **“RAG / retrieval”** for ContextRoute. |
| **Contradictions** | **Two churn repos:** do not both claim “primary churn project” on the same resume line. **Synthetic/demo data:** Credit Risk, Market Basket default, ContextRoute corpus, conversational-product-discovery—always say **illustrative / demo** where READMEs do. |
| **Inflation** | Avoid “production-grade” globally; use **“production-oriented,” “demo with ops patterns,”** per each README’s honesty. |
| **Defensibility** | When discussing ROI/uplift, echo READMEs: **scenario math or counterfactual**, not measured causal lift unless you ran an experiment. |

---

## Bottom line for recruiters (<10 seconds)

You’re not “notebook + Kaggle.” You’re **systems**: **pipelines, policies, evaluation, and services**—with **explicit assumptions** and **traceable outputs**, across **ETL, experimentation, ML + monitoring, retrieval, and agent routing**.
