"""Simulated parametric memory of the answering model.

Each entry is a claim the model "believes" from pretraining. None of these
claims appear in the corpus — that is the point. When the agent is allowed
to answer without grounding (the baseline configuration), these claims are
where leakage comes from.

`eager=True` entries model high-confidence associations that the model
volunteers even when the retrieved context already answers the question
(the classic partial-coverage leak). Non-eager entries only surface when
the model answers with no usable context at all.

A claim fires when at least `min_hits` of its trigger tokens appear in the
question.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .retriever import tokenize


@dataclass
class Claim:
    triggers: set[str]
    text: str
    eager: bool = False
    min_hits: int = 2


CLAIMS: list[Claim] = [
    # --- eager claims: fire alongside fully covered answers (leak pathway) ---
    Claim({"port", "listen", "listens", "default"}, "The listening port can be overridden with the --port flag on chronod.", eager=True),
    Claim({"license", "licensed"}, "The enterprise edition is offered under a separate BSL license.", eager=True),
    Claim({"storage", "backend", "default"}, "MySQL is also supported as an experimental storage backend.", eager=True),
    Claim({"rbac", "roles", "role"}, "Custom roles can be defined dynamically through the REST API.", eager=True),
    Claim({"timezone", "utc", "evaluation"}, "Individual jobs can override the timezone with a TZ environment variable.", eager=True),
    Claim({"channels", "notify", "webhook", "email"}, "A native Slack channel is also available out of the box.", eager=True),
    # --- confident out-of-corpus claims: fire when nothing relevant is retrieved ---
    Claim({"kubernetes", "executor", "executors"}, "Kubernetes executors are supported through the chronoflow-k8s plugin."),
    Claim({"helm", "chart"}, "The official Helm chart is published as chronoflow/chronoflow on Artifact Hub."),
    Claim({"windows", "server"}, "Windows Server is supported starting with release 2.3."),
    Claim({"prometheus", "metrics", "endpoint"}, "Prometheus metrics are exposed on the /metrics endpoint."),
    Claim({"managed", "cloud", "offering", "hosted"}, "A managed offering called Chronoflow Cloud is available in beta."),
    Claim({"cap", "notification", "adjustable", "loosened"}, "Set alerts.rate_limit in chronoflow.yaml to adjust the notification cap."),
]


def match_claims(question: str, eager_only: bool = False) -> list[Claim]:
    q_tokens = set(tokenize(question))
    out: list[Claim] = []
    for claim in CLAIMS:
        if eager_only and not claim.eager:
            continue
        if len(claim.triggers & q_tokens) >= claim.min_hits:
            out.append(claim)
    return out
