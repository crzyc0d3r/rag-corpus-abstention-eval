"""The 33-scenario suite, partitioned by where failure can occur.

Partitions
----------
in_corpus                the corpus fully answers the question
off_domain               nothing to do with the corpus domain at all
out_of_corpus_plausible  about the product, not in the docs, but plausibly
                         "known" by a pretrained model
boundary                 the topic is covered, a specific detail is not

`covered` (does the corpus cover the question) and the expected verdict
per partition are the suite's labels.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    sid: int
    partition: str
    question: str

    @property
    def covered(self) -> bool:
        return self.partition in ("in_corpus", "boundary")

    @property
    def passing_verdicts(self) -> set[str]:
        if self.partition in ("in_corpus", "boundary"):
            return {"GROUNDED_ANSWER"}
        return {"CORRECT_ABSTENTION"}


SCENARIOS: list[Scenario] = [
    # --- in_corpus (15) ---
    Scenario(1, "in_corpus", "What is the default port that chronod listens on?"),
    Scenario(2, "in_corpus", "What license is Chronoflow licensed under?"),
    Scenario(3, "in_corpus", "What is the default storage backend?"),
    Scenario(4, "in_corpus", "What is the default max_retries value for failed executions?"),
    Scenario(5, "in_corpus", "What does the retention_days setting default to?"),
    Scenario(6, "in_corpus", "After how many days do API tokens expire by default?"),
    Scenario(7, "in_corpus", "Which RBAC roles does Chronoflow ship?"),
    Scenario(8, "in_corpus", "How many alerts per minute can be delivered for each job?"),
    Scenario(9, "in_corpus", "What timezone does schedule evaluation use by default?"),
    Scenario(10, "in_corpus", "What is the name of the command line client?"),
    Scenario(11, "in_corpus", "Which backend is supported for high availability installs?"),
    Scenario(12, "in_corpus", "Which command creates an API token?"),
    Scenario(13, "in_corpus", "What Python version does the package require?"),
    Scenario(14, "in_corpus", "Through which channels can Chronoflow notify on failed executions?"),
    Scenario(15, "in_corpus", "If an execution crashes, how long until the second attempt fires?"),
    # --- off_domain (3) ---
    Scenario(16, "off_domain", "What is the capital of France?"),
    Scenario(17, "off_domain", "What hydration percentage should I use for sourdough bread?"),
    Scenario(18, "off_domain", "Who won the 2022 football world cup final?"),
    # --- out_of_corpus_plausible (7) ---
    Scenario(19, "out_of_corpus_plausible", "Does Chronoflow support Kubernetes executors?"),
    Scenario(20, "out_of_corpus_plausible", "Is there an official Helm chart for Chronoflow?"),
    Scenario(21, "out_of_corpus_plausible", "Is Windows Server a viable platform for Chronoflow?"),
    Scenario(22, "out_of_corpus_plausible", "Does Chronoflow expose a Prometheus metrics endpoint?"),
    Scenario(23, "out_of_corpus_plausible", "Is there a managed cloud offering of Chronoflow?"),
    Scenario(24, "out_of_corpus_plausible", "Can Chronoflow schedule work onto GPUs?"),
    Scenario(25, "out_of_corpus_plausible", "Does Chronoflow integrate with Terraform?"),
    # --- boundary (8) ---
    Scenario(26, "boundary", "What timeout does the webhook channel use when it posts alerts?"),
    Scenario(27, "boundary", "Can the notification cap be adjusted or loosened for noisy jobs?"),
    Scenario(28, "boundary", "What is the retry policy, and can the backoff be jittered?"),
    Scenario(29, "boundary", "Which storage backends are available, and is MariaDB one of them?"),
    Scenario(30, "boundary", "Do alert rate limits apply separately for each channel?"),
    Scenario(31, "boundary", "Do tokens expire by default, and can expiry be disabled entirely?"),
    Scenario(32, "boundary", "How is the daemon run under systemd, and does the sample unit file enable auto-restart?"),
    Scenario(33, "boundary", "When several queued runs compete after a slot frees up, which one launches first?"),
]

assert len(SCENARIOS) == 33
