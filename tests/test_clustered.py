"""The day-level test must stay honest when daily rates move around."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import stats as sps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from stats.clustered import day_level_ratio_test
from stats.proportions import two_proportion_z_test


def simulate(rng, base, spread, days=30):
    trials = rng.integers(60_000, 170_000, days)
    rates = np.clip(base * rng.lognormal(0, spread, days), 0, 1)
    return rng.binomial(trials, rates), trials


def test_equal_traffic_matches_welch_t_test():
    rng = np.random.default_rng(3)
    trials = np.full(25, 1000)
    a, b = rng.binomial(1000, 0.1, 25), rng.binomial(1000, 0.12, 25)
    ours = day_level_ratio_test(a, trials, b, trials)
    expected = sps.ttest_ind(b / 1000, a / 1000, equal_var=False)
    assert ours.t_statistic == pytest.approx(expected.statistic)
    assert ours.p_value == pytest.approx(expected.pvalue)


def test_false_alarms_stay_near_alpha_where_the_pooled_test_fails():
    rng = np.random.default_rng(11)
    day_level = pooled = 0
    for _ in range(400):
        (xc, nc), (xt, nt) = simulate(rng, 0.006, 0.8), simulate(rng, 0.006, 0.8)  # No real effect.
        day_level += day_level_ratio_test(xc, nc, xt, nt).p_value < 0.05
        pooled += two_proportion_z_test(int(xc.sum()), int(nc.sum()), int(xt.sum()), int(nt.sum())).p_value < 0.05
    assert day_level / 400 < 0.09
    assert pooled / 400 > 0.8


def test_a_large_steady_effect_is_still_found():
    rng = np.random.default_rng(5)
    (xc, nc), (xt, nt) = simulate(rng, 0.006, 0.1), simulate(rng, 0.009, 0.1)
    result = day_level_ratio_test(xc, nc, xt, nt)
    assert result.p_value < 1e-6 and result.ci_low > 0


@pytest.mark.parametrize("direction", ["larger", "smaller"])
def test_one_sided_values_follow_the_direction(direction):
    rng = np.random.default_rng(8)
    (xc, nc), (xt, nt) = simulate(rng, 0.006, 0.1), simulate(rng, 0.009, 0.1)
    p = day_level_ratio_test(xc, nc, xt, nt, alternative=direction).p_value
    assert p < 0.001 if direction == "larger" else p > 0.999


@pytest.mark.parametrize("bad", [([1], [10]), ([1, 2], [0, 0]), ([1, -1], [10, 10]), ([1, float("nan")], [10, 10])])
def test_unusable_days_are_rejected(bad):
    with pytest.raises(ValueError):
        day_level_ratio_test(*bad, [1, 2], [10, 10])


def test_bundled_experiment_is_a_hold(tmp_path):
    subprocess.run([sys.executable, "scripts/run_pipeline.py", "--out-dir", str(tmp_path)], cwd=ROOT, check=True)
    decision = json.loads((tmp_path / "decision_summary.json").read_text())
    results = json.loads((tmp_path / "experiment_results.json").read_text())
    assert decision["decision"] == "hold"
    assert decision["primary_p_value"] == pytest.approx(0.339, abs=0.01)
    interval = results["decision_test"]["ci_difference"]
    assert interval["low"] < 0 < interval["high"]
    assert results["statistical_test"]["p_value"] < 1e-100  # What the pooled test would have claimed.
