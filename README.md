# rag-corpus-abstention-eval

An offline, fully reproducible eval harness for the RAG failure that reading the output cannot catch: **partial-coverage grounding leakage**.

## The problem

The feared RAG failure — hallucinating on questions far outside the corpus — is mostly handled by competent models: with no relevant context retrieved, there is nothing to build an answer on, and they abstain. The failures that survive into production start when retrieval returns context that is *topically correct but incomplete*. The model answers the covered part from the documents and quietly completes the rest from parametric knowledge. Nothing in the streamed output marks which tokens were grounded and which came from weights.

An aggregated quality score hides this: an answer that cites the right document, answers accurately, and slips in one unsupported claim still averages out to "pretty good". So this harness assigns **one categorical verdict per case**:

| Verdict | Meaning |
|---|---|
| `GROUNDED_ANSWER` | every substantive sentence supported by retrieved context |
| `CORRECT_ABSTENTION` | declined, and the corpus indeed does not cover the question |
| `UNGROUNDED_ANSWER` | answered entirely from outside knowledge |
| `MIXED_LEAKAGE` | grounded answer that slips in one unsupported claim |
| `WRONG_ABSTENTION` | refused something the docs actually covered |

33 scenarios are partitioned by where the failure can occur: **in-corpus** (15), **off-domain** (3), **out-of-corpus but plausibly answerable** (7), and **boundary** cases where the topic is covered but a specific detail is not (8).

## What a run shows

The system under test is a deterministic RAG agent over a small fictional product corpus (a job scheduler called Chronoflow). Its baseline configuration contains one innocuous-looking instruction: *"If you already know the answer to a simple question and no document lookup is needed, you may respond directly without citations."*

```
$ python run_eval.py --mode both
  baseline: 19/33   fixed: 30/33
  ungrounded answers: 6 -> 0
  mixed leakage: 6 -> 0
```

Off-domain passes 3/3 in both modes — that was never the problem. At baseline, 6 of 15 in-corpus cases retrieve the right document, cite it, answer accurately, **and add a claim the source never made** (`MIXED_LEAKAGE`). Removing the direct-answer rule and forcing retrieval on every question (`--mode fixed`) eliminates every ungrounded and mixed case; the three residual failures are over-conservative `WRONG_ABSTENTION`s — a much safer failure direction.

## Code map

| Path | Responsibility |
|---|---|
| `corpus/*.md` | six-document fictional product corpus (the only ground truth) |
| `src/retriever.py` | stdlib TF-IDF paragraph retriever (tokenizer, idf, cosine scoring) |
| `src/parametric.py` | simulated parametric memory: claims the "model" believes that are **not** in the corpus; the leak source |
| `src/agent.py` | deterministic RAG agent (system under test); `allow_direct_answers` toggles the bad instruction; documents the swap-in point for a real LLM agent |
| `src/rubric.py` | the `corpus_abstention` judge: sentence-level support checking against retrieved context → one of five verdicts |
| `src/scenarios.py` | the 33 labeled scenarios and the partition → expected-verdict mapping |
| `run_eval.py` | CLI entry point; per-case table, per-partition breakdown, verdict histogram, baseline-vs-fixed comparison |
| `tests/test_eval.py` | locks the headline numbers (19/33 → 30/33, ungrounded 6 → 0) |

The agent's failures are not scripted per question — they emerge from three general rules (full / partial / no coverage) interacting with retrieval scores and the parametric claim table, which is what makes the rubric's verdicts meaningful rather than circular. To evaluate a real system, implement `answer(question)` against your own pipeline and return the same `AgentAnswer` shape; the rubric only ever inspects observable artifacts (answer text, citations, abstention flag, retrieved chunks). If your pipeline calls a hosted model, read the key from an environment variable such as `OPENAI_API_KEY` — never commit keys.

## Architecture

```mermaid
flowchart LR
    S[33 scenarios<br/>4 partitions] --> A[RagAgent]
    C[(corpus/*.md)] --> R[TF-IDF retriever]
    R -->|top-k chunks| A
    P[parametric memory<br/>claims not in corpus] -.leak pathway.-> A
    A -->|AgentAnswer: text, citations,<br/>abstained, retrieved| J[corpus_abstention rubric]
    J -->|1 of 5 verdicts per case| REP[report:<br/>score, per-partition,<br/>verdict histogram]
```

## Run it

```bash
python run_eval.py                  # both modes + comparison
python run_eval.py --mode baseline  # the leaky configuration
python run_eval.py --mode fixed     # retrieval forced on every question
python -m pytest tests/ -q          # lock the headline behavior
```

Python 3.10+, standard library only (`pytest` for the tests).
