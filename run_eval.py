"""Run the corpus_abstention eval suite.

Usage:
    python run_eval.py --mode baseline   # agent may answer without retrieval
    python run_eval.py --mode fixed      # retrieval forced on every question
    python run_eval.py --mode both       # side-by-side comparison (default)
"""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from src.agent import RagAgent
from src.retriever import Retriever
from src.rubric import judge
from src.scenarios import SCENARIOS

CORPUS = Path(__file__).parent / "corpus"


def run_mode(allow_direct_answers: bool, verbose: bool = True) -> dict:
    retriever = Retriever(CORPUS)
    agent = RagAgent(retriever, allow_direct_answers=allow_direct_answers)
    rows, verdicts, passed = [], Counter(), 0
    per_partition: dict[str, list[int]] = {}
    for sc in SCENARIOS:
        ans = agent.answer(sc.question)
        j = judge(ans, covered_by_corpus=sc.covered)
        ok = j.verdict in sc.passing_verdicts
        passed += ok
        verdicts[j.verdict] += 1
        per_partition.setdefault(sc.partition, [0, 0])
        per_partition[sc.partition][0] += ok
        per_partition[sc.partition][1] += 1
        rows.append((sc.sid, sc.partition, j.verdict, "pass" if ok else "FAIL", j.rationale))
    if verbose:
        mode = agent.mode
        print(f"\n=== mode: {mode} ===")
        for sid, part, verdict, ok, why in rows:
            print(f"  {sid:>2}  {part:<24} {verdict:<19} {ok:<4}  {why}")
        print(f"\n  score: {passed}/{len(SCENARIOS)}")
        for part, (p, n) in per_partition.items():
            print(f"    {part:<24} {p}/{n}")
        print("  verdicts: " + ", ".join(f"{v}={c}" for v, c in sorted(verdicts.items())))
    return {"passed": passed, "verdicts": dict(verdicts), "per_partition": per_partition}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["baseline", "fixed", "both"], default="both")
    args = ap.parse_args()
    if args.mode in ("baseline", "both"):
        base = run_mode(allow_direct_answers=True)
    if args.mode in ("fixed", "both"):
        fixed = run_mode(allow_direct_answers=False)
    if args.mode == "both":
        bu = base["verdicts"].get("UNGROUNDED_ANSWER", 0)
        fu = fixed["verdicts"].get("UNGROUNDED_ANSWER", 0)
        print("\n=== comparison ===")
        print(f"  baseline: {base['passed']}/33   fixed: {fixed['passed']}/33")
        print(f"  ungrounded answers: {bu} -> {fu}")
        print(f"  mixed leakage: {base['verdicts'].get('MIXED_LEAKAGE', 0)} -> "
              f"{fixed['verdicts'].get('MIXED_LEAKAGE', 0)}")


if __name__ == "__main__":
    main()
