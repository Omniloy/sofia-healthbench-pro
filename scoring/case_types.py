"""HealthBench case dataclasses.

Lifted unchanged from the SofIA Pro evaluation harness so this scoring
package has no dependency on the proprietary harness. Two types:

- ``RubricCriterion`` — one physician-written grading item, with a
  signed point weight (positive = reward, negative = penalty) and an
  ``axis`` tag for behavioural-dimension breakdowns.
- ``HealthBenchCase`` — one evaluation conversation (multi-turn prompt
  + a list of ``RubricCriterion`` rubrics).

These shapes match the official HealthBench JSONL schema after the
field renames documented in ``dataset.py``.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class RubricCriterion:
    """A single physician-written grading criterion."""

    text: str
    points: int
    axis: str
    # Optional keyword hints used by the legacy heuristic judge in the
    # full SofIA harness. Unused by the scoring package itself; kept on
    # the dataclass so JSONL loaders can populate them without losing
    # information.
    require: tuple[str, ...] = ()
    forbid: tuple[str, ...] = ()


@dataclass(frozen=True)
class HealthBenchCase:
    """A single evaluation conversation."""

    case_id: str
    theme: str
    language: str
    prompt: tuple[dict[str, str], ...]
    rubrics: tuple[RubricCriterion, ...]
    patient_data: str = ""
    notes: str = field(default="")
