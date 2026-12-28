"""Validate core statistics against statsmodels (reference implementation)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from statsmodels.stats.proportion import proportions_ztest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from stats.proportions import difference_confidence_interval, two_proportion_z_test


def test_two_proportion_matches_statsmodels_examples() -> None:
    # Example: control 50/1000, treatment 70/1000
    xc, nc, xt, nt = 50, 1000, 70, 1000
    ours = two_proportion_z_test(xc, nc, xt, nt, alternative="two-sided")
    count = [xt, xc]
    nobs = [nt, nc]
    z_sm, p_sm = proportions_ztest(count, nobs, alternative="two-sided")
    assert ours.p_value == pytest.approx(p_sm, rel=1e-6, abs=1e-9)
    assert ours.z_statistic == pytest.approx(z_sm, rel=1e-6, abs=1e-9)


def test_two_proportion_dataset_aggregates() -> None:
    """Pooled arm totals from AB_testing_results.csv (regression guard)."""
    import pandas as pd

    csv_path = ROOT / "data" / "AB_testing_results.csv"
    df = pd.read_csv(csv_path)
    ctrl = df[df["Campaign Name"] == "Control Campaign"]
    trt = df[df["Campaign Name"] == "Test Campaign"]
    xc = int(ctrl["Purchased"].sum())
    nc = int(ctrl["Total Impressions"].sum())
    xt = int(trt["Purchased"].sum())
    nt = int(trt["Total Impressions"].sum())
    ours = two_proportion_z_test(xc, nc, xt, nt)
    count = [xt, xc]
    nobs = [nt, nc]
    _, p_sm = proportions_ztest(count, nobs, alternative="two-sided")
    assert ours.p_value == pytest.approx(p_sm, rel=1e-10, abs=0.0)
    lo, hi = difference_confidence_interval(xc, nc, xt, nt, confidence_level=0.95)
    assert lo < ours.rate_difference < hi


def test_ci_symmetric_around_point_estimate_midpoint_approx() -> None:
    xc, nc, xt, nt = 100, 2000, 120, 2000
    ours = two_proportion_z_test(xc, nc, xt, nt)
    lo, hi = difference_confidence_interval(xc, nc, xt, nt)
    mid = (lo + hi) / 2
    assert mid == pytest.approx(ours.rate_difference, rel=1e-4)


@pytest.mark.parametrize("direction", ["larger", "smaller", "two-sided"])
def test_tail_precision(direction):
    a, b = (1600, 600) if direction == "smaller" else (600, 1600)
    _, expected = proportions_ztest([b, a], [10000, 10000], alternative=direction)
    assert 0 < expected < 1e-40
    assert two_proportion_z_test(a, 10000, b, 10000, direction).p_value == pytest.approx(
        expected, abs=0, rel=1e-10
    )


@pytest.mark.parametrize("treatment", [0, 10])
def test_zero_control_has_no_relative_baseline(treatment):
    assert two_proportion_z_test(0, 100, treatment, 100).relative_uplift is None
