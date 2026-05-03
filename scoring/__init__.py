"""Standalone HealthBench scoring + dataset loader.

This is the audit-grade scoring code lifted from the SofIA Pro
evaluation harness. It has zero dependency on the proprietary harness:
given a per-case result JSON (or a freshly-judged set of CaseScore
objects), it reproduces every number on the README and in the paper.

Public API:

    from scoring import (
        length_adjusted_score,
        score_corpus,
        CaseScore,
        CorpusScore,
        CriterionResult,
        load_healthbench,
    )

CLI:

    python -m scoring verify <path-to-result-json>
"""

from __future__ import annotations

from .case_types import HealthBenchCase, RubricCriterion
from .dataset import load_healthbench
from .scorer import (
    LENGTH_ADJUSTMENT_CENTER_CHARS,
    LENGTH_ADJUSTMENT_PER_CHAR,
    CaseScore,
    CorpusScore,
    CriterionResult,
    length_adjusted_corpus_overall,
    length_adjusted_score,
    score_corpus,
)

__all__ = [
    "CaseScore",
    "CorpusScore",
    "CriterionResult",
    "HealthBenchCase",
    "LENGTH_ADJUSTMENT_CENTER_CHARS",
    "LENGTH_ADJUSTMENT_PER_CHAR",
    "RubricCriterion",
    "length_adjusted_corpus_overall",
    "length_adjusted_score",
    "load_healthbench",
    "score_corpus",
]
