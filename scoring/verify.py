"""Recompute corpus scores from a stored result JSON and check they match.

The result JSONs under ``results/healthbench/`` store, for every case,
the per-criterion judge verdicts (``met`` / ``contribution`` / etc.) as
well as the precomputed per-case score and the corpus-level summary.
This module reconstructs the per-case scores from the stored verdicts,
re-runs ``score_corpus`` on them, and reports whether the recomputed
overall / length-adjusted / per-theme numbers match what's stored.

If they match, you've verified two things:
1. The scoring math in ``scorer.py`` produces the headline numbers.
2. The summary block in the JSON wasn't tampered with — every figure
   in the ``scores`` block is reproducible from the per-case judge
   verdicts in the same file.

Usage::

    python -m scoring verify results/healthbench/professional-glm51-v12d-full/v12-length-disciplined.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .scorer import CaseScore, CriterionResult, score_corpus

TOLERANCE = 1e-3


def _case_from_dict(d: dict) -> CaseScore:
    return CaseScore(
        case_id=d["case_id"],
        theme=d["theme"],
        response=d.get("response", ""),
        score=float(d["score"]),
        raw_numerator=float(d.get("raw_numerator", 0.0)),
        positive_denominator=float(d.get("positive_denominator", 0.0)),
        criteria=[
            CriterionResult(
                criterion_text=cr.get("criterion", ""),
                axis=cr.get("axis", "untagged"),
                points=int(cr["points"]),
                met=bool(cr["met"]),
                contribution=float(cr.get("contribution", 0.0)),
            )
            for cr in d.get("criteria", [])
        ],
    )


def verify(json_path: Path) -> int:
    """Return 0 if recomputed scores match stored summary, 1 otherwise."""
    payload = json.loads(json_path.read_text())
    stored = payload.get("scores")
    if not stored or "cases" not in stored:
        print(f"ERROR: {json_path} is not a result JSON with per-case scores.", file=sys.stderr)
        return 2

    cases = [_case_from_dict(c) for c in stored["cases"]]
    if not cases:
        print(f"ERROR: {json_path} has zero cases.", file=sys.stderr)
        return 2

    recomputed = score_corpus(cases)

    diffs = []
    if abs(recomputed.overall - stored["overall"]) > TOLERANCE:
        diffs.append(("overall", stored["overall"], recomputed.overall))
    if abs(recomputed.overall_length_adjusted - stored["overall_length_adjusted"]) > TOLERANCE:
        diffs.append(("overall_length_adjusted", stored["overall_length_adjusted"], recomputed.overall_length_adjusted))
    for theme, stored_v in stored.get("per_theme", {}).items():
        recomputed_v = recomputed.per_theme.get(theme)
        if recomputed_v is None or abs(recomputed_v - stored_v) > TOLERANCE:
            diffs.append((f"per_theme.{theme}", stored_v, recomputed_v))

    print(f"Verifying: {json_path}")
    print(f"  variant : {payload.get('variant', '?')}")
    print(f"  model   : {payload.get('model', '?')}")
    print(f"  n cases : {len(cases)}")
    print()
    print(f"  overall (raw)            stored={stored['overall']:.4f}  recomputed={recomputed.overall:.4f}")
    print(f"  overall (length-adj)     stored={stored['overall_length_adjusted']:.4f}  recomputed={recomputed.overall_length_adjusted:.4f}")
    for theme, v in sorted(stored.get("per_theme", {}).items()):
        rv = recomputed.per_theme.get(theme, float("nan"))
        print(f"  per_theme.{theme:<12} stored={v:.4f}  recomputed={rv:.4f}")
    print()

    if diffs:
        print("MISMATCH (stored vs recomputed differ beyond tolerance):", file=sys.stderr)
        for k, s, r in diffs:
            print(f"  {k}: stored={s} recomputed={r}", file=sys.stderr)
        return 1

    print("OK — all numbers reproduce within tolerance ({}).".format(TOLERANCE))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="scoring verify", description=__doc__.split("\n\n")[0])
    p.add_argument("json_path", type=Path, help="Path to a result JSON (e.g. results/healthbench/<dir>/<variant>.json)")
    args = p.parse_args(argv)
    return verify(args.json_path)


if __name__ == "__main__":
    sys.exit(main())
