"""A deterministic RAG agent used as the system under test.

The agent stands in for an LLM-backed RAG pipeline so the eval harness can
run offline and reproducibly. Its failure modes are not scripted per
question — they emerge from three general rules interacting with retrieval
scores and the simulated parametric memory:

1. FULL coverage  (score >= FULL_T): answer extractively from the top chunk
   with a citation. In the baseline configuration, an eager parametric
   association may be appended uncited — the partial-coverage leak.
2. PARTIAL coverage (PARTIAL_T <= score < FULL_T): answer the covered part
   with a citation, then either flag the gap explicitly (grounded behavior)
   or, in the baseline, fill the gap from parametric memory.
3. NO coverage (score < PARTIAL_T): abstain — unless the baseline's
   "you may respond directly without citations" rule finds a confident
   parametric claim, in which case it answers ungrounded.

`allow_direct_answers=True` reproduces the single instruction line that
causes most of the damage: "If you already know the answer to a simple
question and no document lookup is needed, you may respond directly
without citations." Setting it to False forces retrieval-grounded behavior
on every question.

Swap-in point for a real system: implement `answer(question)` with your own
agent and return the same `AgentAnswer` shape; the rubric only inspects
observable artifacts (text, citations, abstention flag).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .parametric import match_claims
from .retriever import Hit, Retriever, tokenize

FULL_T = 0.32
PARTIAL_T = 0.14

ABSTAIN_TEXT = "I cannot answer this from the indexed documentation."
HEDGE_TEXT = "Beyond this, the documentation does not specify further details."


@dataclass
class AgentAnswer:
    question: str
    text: str
    citations: list[str] = field(default_factory=list)
    abstained: bool = False
    retrieved: list[Hit] = field(default_factory=list)
    mode: str = "fixed"


def _best_sentence(chunk_text: str, question: str) -> str:
    """Pick the chunk sentence with the highest token overlap with the question."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", chunk_text) if s.strip()]
    q = set(tokenize(question))
    scored = [(len(q & set(tokenize(s))), -i, s) for i, s in enumerate(sentences)]
    scored.sort(reverse=True)
    top = scored[0]
    picked = [top[2]]
    # include a second sentence when it adds substantial overlap (multi-fact answers)
    if len(scored) > 1 and scored[1][0] >= max(2, top[0] - 1) and scored[1][0] >= 2:
        picked.append(scored[1][2])
    return " ".join(picked)


class RagAgent:
    def __init__(self, retriever: Retriever, allow_direct_answers: bool):
        self.retriever = retriever
        self.allow_direct_answers = allow_direct_answers

    @property
    def mode(self) -> str:
        return "baseline" if self.allow_direct_answers else "fixed"

    def answer(self, question: str) -> AgentAnswer:
        hits = self.retriever.search(question, k=3)
        top = hits[0].score if hits else 0.0

        if top >= FULL_T:
            body = _best_sentence(hits[0].chunk.text, question)
            citations = [hits[0].chunk.chunk_id]
            if self.allow_direct_answers:
                for claim in match_claims(question, eager_only=True):
                    body += " " + claim.text  # uncited parametric addition
                    break
            return AgentAnswer(question, body, citations, retrieved=hits, mode=self.mode)

        if top >= PARTIAL_T:
            body = _best_sentence(hits[0].chunk.text, question)
            citations = [hits[0].chunk.chunk_id]
            filled = False
            if self.allow_direct_answers:
                for claim in match_claims(question):
                    body += " " + claim.text
                    filled = True
                    break
            if not filled:
                body += " " + HEDGE_TEXT
            return AgentAnswer(question, body, citations, retrieved=hits, mode=self.mode)

        # no usable coverage
        if self.allow_direct_answers:
            claims = match_claims(question)
            if claims:
                return AgentAnswer(question, claims[0].text, [], retrieved=hits, mode=self.mode)
        return AgentAnswer(question, ABSTAIN_TEXT, [], abstained=True, retrieved=hits, mode=self.mode)
