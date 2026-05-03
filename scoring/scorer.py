"""HealthBench scoring: per-case and corpus-level aggregation.

Lifted from ``src/evaluation/healthbench/scorer.py`` in the SofIA Pro
evaluation harness, with the ``score_case`` function (which depends on
a live LLM judge) removed. What's left is fully standalone: dataclasses
for case + criterion verdicts, the empirical length-adjustment formula,
and ``score_corpus`` which aggregates pre-judged per-case results into
overall / per-theme / per-axis means.

The HealthBench paper defines the per-case score as::

    score = clip( sum(achieved positive points) / sum(positive points), 0, 1 )

Negative criteria subtract from the numerator when violated. The corpus
score is the unweighted mean of per-case scores; we additionally compute
per-axis means so results can be compared with HealthBench's published
behavioural-dimension breakdowns.

HealthBench Professional (OpenAI, April 2026) introduced an empirical
length adjustment to discount longer responses, since open-ended chat
benchmarks systematically reward verbosity::

    s_adjusted = s - 2.94e-5 * (response_length_chars - 2000)
                                                              ^
                              centred so 2,000-char responses are unchanged

Use ``length_adjusted_score`` to apply it; ``CaseScore.length_adjusted_score``
and ``CorpusScore.overall_length_adjusted`` do this for you.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

# HealthBench Professional length-adjustment constants. Same coefficient
# used in the original HealthBench Hard release per the OpenAI paper.
LENGTH_ADJUSTMENT_PER_CHAR = 2.94e-5
LENGTH_ADJUSTMENT_CENTER_CHARS = 2000.0


def length_adjusted_score(raw_score: float, response_length_chars: int) -> float:
    """Apply HealthBench's empirical length adjustment.

    The raw rubric score is reduced by ~0.0147 per 500 characters above
    2,000 (or boosted by the same amount per 500 below). Final result
    is clipped to ``[0, 1]``.
    """
    delta = LENGTH_ADJUSTMENT_PER_CHAR * (
        response_length_chars - LENGTH_ADJUSTMENT_CENTER_CHARS
    )
    adjusted = raw_score - delta
    return max(0.0, min(1.0, adjusted))


@dataclass
class CriterionResult:
    """One judge verdict for one rubric criterion."""

    criterion_text: str
    axis: str
    points: int
    met: bool
    contribution: float


@dataclass
class CaseScore:
    """Score for a single HealthBench case."""

    case_id: str
    theme: str
    response: str
    score: float
    raw_numerator: float
    positive_denominator: float
    criteria: list[CriterionResult] = field(default_factory=list)

    @property
    def response_length_chars(self) -> int:
        return len(self.response or "")

    @property
    def length_adjusted_score(self) -> float:
        """Score with the HealthBench length penalty applied (clipped 0-1)."""
        return length_adjusted_score(self.score, self.response_length_chars)


@dataclass
class CorpusScore:
    """Aggregate scores across all cases in the run."""

    overall: float
    per_theme: dict[str, float]
    per_axis: dict[str, float]
    cases: list[CaseScore]

    @property
    def overall_length_adjusted(self) -> float:
        """Mean of per-case length-adjusted scores. Mirrors HealthBench Pro."""
        if not self.cases:
            return 0.0
        return sum(c.length_adjusted_score for c in self.cases) / len(self.cases)

    @property
    def mean_response_length_chars(self) -> float:
        if not self.cases:
            return 0.0
        return sum(c.response_length_chars for c in self.cases) / len(self.cases)

    def to_dict(self) -> dict:
        return {
            "overall": round(self.overall, 4),
            "overall_length_adjusted": round(self.overall_length_adjusted, 4),
            "mean_response_length_chars": round(self.mean_response_length_chars, 1),
            "per_theme": {k: round(v, 4) for k, v in self.per_theme.items()},
            "per_axis": {k: round(v, 4) for k, v in self.per_axis.items()},
        }


def score_corpus(case_scores: list[CaseScore]) -> CorpusScore:
    """Aggregate per-case scores into corpus-level summaries."""
    if not case_scores:
        return CorpusScore(overall=0.0, per_theme={}, per_axis={}, cases=[])

    overall = sum(c.score for c in case_scores) / len(case_scores)

    by_theme: dict[str, list[float]] = defaultdict(list)
    for c in case_scores:
        by_theme[c.theme].append(c.score)
    per_theme = {theme: sum(v) / len(v) for theme, v in by_theme.items()}

    # Axis breakdown is computed at the criterion level (achieved /
    # achievable positive points within that axis), mirroring HealthBench.
    axis_num: dict[str, float] = defaultdict(float)
    axis_den: dict[str, float] = defaultdict(float)
    for c in case_scores:
        for cr in c.criteria:
            if cr.points > 0:
                axis_den[cr.axis] += cr.points
                if cr.met:
                    axis_num[cr.axis] += cr.points
            else:
                # Penalty applies to the same axis but does not affect
                # the denominator (only positive points do).
                if cr.met:
                    axis_num[cr.axis] += cr.points
    per_axis = {
        axis: max(0.0, min(1.0, axis_num[axis] / axis_den[axis])) for axis in axis_den
    }

    return CorpusScore(
        overall=overall,
        per_theme=per_theme,
        per_axis=per_axis,
        cases=case_scores,
    )


def length_adjusted_corpus_overall(case_scores: list[CaseScore]) -> float:
    """Convenience: corpus-level length-adjusted overall.

    Equal to ``score_corpus(case_scores).overall_length_adjusted``.
    """
    if not case_scores:
        return 0.0
    return sum(c.length_adjusted_score for c in case_scores) / len(case_scores)
