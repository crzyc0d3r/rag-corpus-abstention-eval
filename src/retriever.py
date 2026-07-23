"""Minimal TF-IDF retriever over a folder of markdown documents.

Chunks are paragraphs (blank-line separated blocks). Scoring is a
cosine-normalized TF-IDF overlap between the query and each chunk.
Stdlib only, deterministic.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "has", "have", "how", "i", "in", "is", "it", "its", "of",
    "on", "or", "that", "the", "this", "to", "was", "what", "when", "where",
    "which", "who", "with", "you", "your", "my", "we", "they", "their",
}

_TOKEN_RE = re.compile(r"[a-z0-9_.@]+")


def tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN_RE.findall(text.lower()) if t not in STOPWORDS]


@dataclass
class Chunk:
    chunk_id: str
    doc: str
    text: str
    tokens: list[str]


@dataclass
class Hit:
    chunk: Chunk
    score: float


class Retriever:
    def __init__(self, corpus_dir: str | Path):
        self.chunks: list[Chunk] = []
        for path in sorted(Path(corpus_dir).glob("*.md")):
            paragraphs = [p.strip() for p in path.read_text(encoding="utf-8").split("\n\n") if p.strip()]
            for i, para in enumerate(paragraphs):
                if para.startswith("#"):
                    continue  # headers carry no answer text
                self.chunks.append(
                    Chunk(chunk_id=f"{path.stem}:{i}", doc=path.stem, text=para, tokens=tokenize(para))
                )
        # document frequency over chunks
        self._df: dict[str, int] = {}
        for c in self.chunks:
            for t in set(c.tokens):
                self._df[t] = self._df.get(t, 0) + 1
        self._n = len(self.chunks)

    def _idf(self, term: str) -> float:
        df = self._df.get(term, 0)
        return math.log((self._n + 1) / (df + 1)) + 1.0

    def search(self, query: str, k: int = 3) -> list[Hit]:
        q_tokens = tokenize(query)
        if not q_tokens:
            return []
        q_weights = {t: self._idf(t) for t in set(q_tokens)}
        q_norm = math.sqrt(sum(w * w for w in q_weights.values()))
        hits: list[Hit] = []
        for c in self.chunks:
            if not c.tokens:
                continue
            tf: dict[str, int] = {}
            for t in c.tokens:
                tf[t] = tf.get(t, 0) + 1
            c_weights = {t: (1 + math.log(n)) * self._idf(t) for t, n in tf.items()}
            c_norm = math.sqrt(sum(w * w for w in c_weights.values()))
            dot = sum(q_weights[t] * c_weights.get(t, 0.0) for t in q_weights)
            score = dot / (q_norm * c_norm) if q_norm and c_norm else 0.0
            if score > 0:
                hits.append(Hit(chunk=c, score=round(score, 4)))
        hits.sort(key=lambda h: (-h.score, h.chunk.chunk_id))
        return hits[:k]
