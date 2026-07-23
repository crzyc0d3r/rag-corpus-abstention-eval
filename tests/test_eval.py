"""Locks the headline behavior of the suite.

baseline (direct answers allowed): 19/33, six mixed-leakage cases,
six ungrounded answers. fixed (retrieval forced): 30/33, zero ungrounded,
zero mixed leakage; the residual failures are wrong-abstentions.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from run_eval import run_mode  # noqa: E402


def test_baseline_headline():
    r = run_mode(allow_direct_answers=True, verbose=False)
    assert r["passed"] == 19
    assert r["verdicts"].get("MIXED_LEAKAGE", 0) == 6
    assert r["verdicts"].get("UNGROUNDED_ANSWER", 0) == 6


def test_fixed_headline():
    r = run_mode(allow_direct_answers=False, verbose=False)
    assert r["passed"] == 30
    assert r["verdicts"].get("UNGROUNDED_ANSWER", 0) == 0
    assert r["verdicts"].get("MIXED_LEAKAGE", 0) == 0


def test_off_domain_is_never_the_problem():
    for allow in (True, False):
        r = run_mode(allow_direct_answers=allow, verbose=False)
        assert r["per_partition"]["off_domain"] == [3, 3]
