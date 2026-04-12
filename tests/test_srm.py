"""SRM policy: large samples should not flag trivial split imbalance."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipeline.srm import srm_chisquare


def test_near_even_split_not_flagged_with_deviation_gate() -> None:
    nc, nt = 3_102_420, 3_118_680
    r = srm_chisquare(nc, nt, min_absolute_share_deviation=0.005)
    assert r["flag_srm"] is False


def test_large_imbalance_flagged() -> None:
    r = srm_chisquare(400_000, 600_000, expected_control_share=0.5)
    assert r["flag_srm"] is True
