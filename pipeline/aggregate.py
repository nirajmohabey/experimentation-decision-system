"""Aggregate daily rows to arm-level experiment summaries."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import yaml


def load_config(path: Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_daily_data(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    required = {
        "Campaign Name",
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV missing columns: {missing}")
    return df


def aggregate_arm(
    df: pd.DataFrame,
    arm_label: str,
    num_col: str,
    den_col: str,
    spend_col: str | None,
    purchases_col: str | None,
    click_num: str | None,
    click_den: str | None,
) -> dict[str, Any]:
    sub = df[df["Campaign Name"] == arm_label]
    if sub.empty:
        raise ValueError(f"No rows for arm '{arm_label}'.")

    x = int(sub[num_col].sum())
    n = int(sub[den_col].sum())
    out: dict[str, Any] = {
        "arm": arm_label,
        "successes": x,
        "trials": n,
        "rate": x / n if n else 0.0,
    }
    if spend_col and purchases_col:
        spend = float(sub[spend_col].sum())
        pur = int(sub[purchases_col].sum())
        out["total_spend_usd"] = spend
        out["total_purchases"] = pur
        out["cost_per_purchase"] = spend / pur if pur else None
    if click_num and click_den:
        clicks = int(sub[click_num].sum())
        imps = int(sub[click_den].sum())
        out["ctr"] = clicks / imps if imps else 0.0
    return out


def build_experiment_summary(
    df: pd.DataFrame,
    config: dict[str, Any],
) -> dict[str, Any]:
    primary = config["metrics"]["primary"]
    ctrl = config["arms"]["control_label"]
    trt = config["arms"]["treatment_label"]
    spend_col = None
    purchases_col = None
    for g in config["metrics"].get("guardrails", []):
        if g["name"] == "cost_per_purchase":
            spend_col = g["spend_column"]
            purchases_col = g["purchases_column"]
    click_num = click_den = None
    for g in config["metrics"].get("guardrails", []):
        if g["name"] == "click_through_rate":
            click_num = g["numerator_column"]
            click_den = g["denominator_column"]

    control = aggregate_arm(
        df,
        ctrl,
        primary["numerator_column"],
        primary["denominator_column"],
        spend_col,
        purchases_col,
        click_num,
        click_den,
    )
    treatment = aggregate_arm(
        df,
        trt,
        primary["numerator_column"],
        primary["denominator_column"],
        spend_col,
        purchases_col,
        click_num,
        click_den,
    )
    return {"control": control, "treatment": treatment, "primary_metric": primary["name"]}
