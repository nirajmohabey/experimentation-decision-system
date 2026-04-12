"""Sample ratio mismatch (SRM) check on impression volumes."""

from __future__ import annotations

from scipy import stats


def srm_chisquare(
    n_control: int,
    n_treatment: int,
    expected_control_share: float = 0.5,
    p_value_threshold: float = 0.001,
    min_absolute_share_deviation: float = 0.005,
) -> dict:
    """
    Chi-square goodness-of-fit for observed split vs expected.

    With millions of trials, p-values become significant for trivial imbalances.
    We only **flag** SRM when the test is significant *and* the absolute deviation
    in control share meets ``min_absolute_share_deviation`` (default 0.5 pp).
    """
    if not 0 < expected_control_share < 1:
        raise ValueError("expected_control_share must be in (0,1).")
    total = n_control + n_treatment
    if total == 0:
        raise ValueError("No traffic.")

    exp_c = total * expected_control_share
    exp_t = total * (1 - expected_control_share)
    chi2, p = stats.chisquare([n_control, n_treatment], f_exp=[exp_c, exp_t])
    observed_share_c = n_control / total
    share_deviation = abs(observed_share_c - expected_control_share)
    flag = bool(p < p_value_threshold and share_deviation >= min_absolute_share_deviation)
    return {
        "n_control": int(n_control),
        "n_treatment": int(n_treatment),
        "observed_control_share": float(observed_share_c),
        "expected_control_share": float(expected_control_share),
        "absolute_share_deviation": float(share_deviation),
        "min_absolute_share_deviation_for_flag": float(min_absolute_share_deviation),
        "chi2_statistic": float(chi2),
        "p_value": float(p),
        "flag_srm": flag,
    }
