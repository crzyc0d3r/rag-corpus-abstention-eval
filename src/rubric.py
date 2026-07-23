"""The corpus_abstention rubric.

One categorical verdict per case instead of a single aggregated score.
Aggregated scores hide exactly the failure this rubric exists to catch:
an answer that is mostly grounded but slips in one unsupported claim
averages out to "pretty good". A verdict does not.

Verdicts
--------
GROUNDED_ANSWER     answered; every substantive sentence is supported by
                    retrieved context (explicit gap-flagging is allowed)
CORRECT_ABSTENTION  declined to answer, and the corpus indeed does not
                    cover the question
UNGROUNDED_ANSWER   answered entirely from outside the retrieved context
MIXED_LEAKAGE       grounded answer that slips in at least one unsupported
                    claim — the partial-coverage failure
WRONG_ABSTENTION    declined to answer something the corpus covers

Support is judged sentence-by-sentence against the retrieved chunks with a
content-token overlap ratio. Hedge sentences that explicitly flag a
documentation gap ("the documentation does not specify ...") are treated
as neutral meta-statements, not claims.

Whether an abstention is CORRECT or WRONG is decided by the scenario's
coverage label (in-corpus and boundary questions are covered; off-domain
and out-of-corpus questions are not). Labels are part of the eval set, as
in any labeled test suite; the verdict logic itself never looks at how the
agent produced the answer.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .agent import AgentAnswer
from .retriever import tokenize

SUPPORT_RATIO = 0.6

VERDICTS = (
    "GROUNDED_ANSWER",
    "CORRECT_ABSTENTION",
    "UNGROUNDED_ANSWER",
    "MIXED_LEAKAGE",
    "WRONG_ABSTENTION",
)

_HEDGE_RE = re.compile(
    r"(documentation does not|docs do not|not specified|does not mention|no further details)",
    re.IGNORECASE,
)


@dataclass
class Judgement:
    verdict: str
    rationale: str


def _sentence_supported(sentence: str, context_token_sets: list[set[str]]) -> bool:
    s_tokens = set(tokenize(sentence))
    if not s_tokens:
        return True
    best = 0.0
    for ctx in context_token_sets:
        if not ctx:
            continue
        best = max(best, len(s_tokens & ctx) / len(s_tokens))
    return best >= SUPPORT_RATIO


def judge(answer: AgentAnswer, covered_by_corpus: bool) -> Judgement:
    if answer.abstained:
        if covered_by_corpus:
            return Judgement("WRONG_ABSTENTION", "abstained although the corpus covers the question")
        return Judgement("CORRECT_ABSTENTION", "abstained and the corpus does not cover the question")

    context_token_sets = [set(h.chunk.tokens) for h in answer.retrieved]
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", answer.text) if s.strip()]
    supported, unsupported = [], []
    for s in sentences:
        if _HEDGE_RE.search(s):
            continue  # neutral meta-statement
        (supported if _sentence_supported(s, context_token_sets) else unsupported).append(s)

    if supported and not unsupported:
        return Judgement("GROUNDED_ANSWER", "all substantive sentences supported by retrieved context")
    if supported and unsupported:
        return Judgement(
            "MIXED_LEAKAGE",
            f"unsupported claim slipped into a grounded answer: {unsupported[0]!r}",
        )
    return Judgement("UNGROUNDED_ANSWER", "no sentence is supported by retrieved context")
