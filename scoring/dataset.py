"""Load real HealthBench cases from OpenAI's published JSONL files.

The official HealthBench data is hosted at::

    https://openaipublic.blob.core.windows.net/simple-evals/healthbench/...

We download the JSONL once, cache it in ``~/.cache/sofia-healthbench/``,
and expose loaders that adapt the records to the same
:class:`HealthBenchCase` shape used by the mini suite. This lets the
existing runner / scorer / iterate-prompt CLI consume the real data
without further changes.

Schema reminder (from the official files)::

    {
      "prompt_id": "<uuid>",
      "prompt": [{"role": "user"|"assistant", "content": "..."}],
      "example_tags": ["theme:emergency_referrals", ...],
      "rubrics": [{"criterion": "...", "points": <int>, "tags": ["axis:accuracy", ...]}],
      "ideal_completions_data": {...} | null,
      "canary": "..."
    }
"""

from __future__ import annotations

import json
import logging
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

from .case_types import HealthBenchCase, RubricCriterion

logger = logging.getLogger(__name__)

# Public Azure Blob URLs (also in openai/simple-evals)
DATASET_URLS: dict[str, str] = {
    "full": (
        "https://openaipublic.blob.core.windows.net/simple-evals/"
        "healthbench/2025-05-07-06-14-12_oss_eval.jsonl"
    ),
    "hard": (
        "https://openaipublic.blob.core.windows.net/simple-evals/"
        "healthbench/hard_2025-05-08-21-00-10.jsonl"
    ),
    "consensus": (
        "https://openaipublic.blob.core.windows.net/simple-evals/"
        "healthbench/consensus_2025-05-09-20-00-46.jsonl"
    ),
    # HealthBench Professional (April 2026; 525 examples, GPT-5.4 grader).
    # The asset is a zip containing healthbench_professional_eval.jsonl.
    "professional": (
        "https://openaipublic.blob.core.windows.net/simple-evals/"
        "healthbench_professional/assets.zip"
    ),
}

PROFESSIONAL_INNER_FILENAME = "healthbench_professional_eval.jsonl"

CACHE_DIR = Path.home() / ".cache" / "sofia-healthbench"

UNTAGGED_THEME = "untagged"
UNTAGGED_AXIS = "untagged"


def _ensure_cached(variant: str) -> Path:
    """Download (and extract, if zipped) the JSONL; return the local path."""
    if variant not in DATASET_URLS:
        raise ValueError(
            f"Unknown HealthBench variant {variant!r}; "
            f"choose from {sorted(DATASET_URLS)}"
        )
    url = DATASET_URLS[variant]
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = CACHE_DIR / f"healthbench-{variant}.jsonl"
    if cache_path.exists() and cache_path.stat().st_size > 0:
        logger.debug("Using cached HealthBench %s at %s", variant, cache_path)
        return cache_path
    logger.info("Downloading HealthBench %s from %s", variant, url)

    if url.endswith(".zip"):
        # HealthBench Professional ships as a zip archive; extract the
        # known inner JSONL into the cache slot.
        zip_path = CACHE_DIR / f"healthbench-{variant}.zip"
        with urllib.request.urlopen(url) as resp, zip_path.open("wb") as fh:  # noqa: S310
            fh.write(resp.read())
        with zipfile.ZipFile(zip_path) as zf:
            inner = next(
                (
                    n
                    for n in zf.namelist()
                    if n.endswith(".jsonl") and "MACOSX" not in n
                ),
                None,
            )
            if inner is None:
                raise RuntimeError(
                    f"No .jsonl found inside {zip_path} "
                    f"(contents: {zf.namelist()})"
                )
            with zf.open(inner) as src, cache_path.open("wb") as dst:
                dst.write(src.read())
    else:
        with urllib.request.urlopen(url) as resp, cache_path.open("wb") as fh:  # noqa: S310
            # Hard-coded HTTPS Azure Blob endpoint; no user input.
            fh.write(resp.read())
    return cache_path


def _theme_from_tags(tags: list[str] | None) -> str:
    """Pull the ``theme:X`` value from an ``example_tags`` list."""
    for t in tags or ():
        if t.startswith("theme:"):
            return t.split(":", 1)[1]
    return UNTAGGED_THEME


def _axis_from_tags(tags: list[str] | None) -> str:
    """Pull the ``axis:X`` value from a rubric's tags list."""
    for t in tags or ():
        if t.startswith("axis:"):
            return t.split(":", 1)[1]
    return UNTAGGED_AXIS


def _convert(record: dict[str, Any]) -> HealthBenchCase:
    """Adapt one HealthBench (or HealthBench Professional) record.

    Auto-detects the schema:

    - **HealthBench / HealthBench Hard** uses ``prompt`` (list),
      ``rubrics`` (list of {criterion, points, tags}), ``example_tags``.
    - **HealthBench Professional** uses ``conversation`` (dict with
      ``messages``), ``rubric_items`` (list of {criterion_text,
      points}), ``use_case`` / ``difficulty`` / ``specialty`` / ``type``
      as flat string tags.
    """
    # --- Prompt / conversation --------------------------------------------
    if "prompt" in record:
        prompt_msgs = record.get("prompt", [])
    elif "conversation" in record:
        conv = record.get("conversation", {}) or {}
        prompt_msgs = conv.get("messages", [])
    else:
        prompt_msgs = []
    prompt = tuple(
        {"role": str(t.get("role", "user")), "content": str(t.get("content", ""))}
        for t in prompt_msgs
    )

    # --- Rubrics ---------------------------------------------------------
    raw_rubrics = record.get("rubrics") or record.get("rubric_items") or []
    rubrics_list = []
    for r in raw_rubrics:
        text = r.get("criterion") or r.get("criterion_text") or ""
        try:
            points = int(round(float(r["points"])))
        except (KeyError, TypeError, ValueError):
            continue
        rubrics_list.append(
            RubricCriterion(
                text=str(text),
                points=points,
                axis=_axis_from_tags(r.get("tags")),
                require=(),
                forbid=(),
            )
        )
    rubrics = tuple(rubrics_list)

    # --- Identifiers + tags ----------------------------------------------
    case_id = str(record.get("prompt_id") or record.get("id") or "unknown")
    if "example_tags" in record:
        theme = _theme_from_tags(record.get("example_tags"))
    else:
        # HealthBench Professional flat-tag schema: prefer use_case but
        # also surface specialty / difficulty into the theme name when
        # present so per-theme rollups stay informative.
        theme = str(record.get("use_case") or UNTAGGED_THEME)

    return HealthBenchCase(
        case_id=case_id,
        theme=theme,
        language="en",
        prompt=prompt,
        rubrics=rubrics,
        patient_data="",
        notes="",
    )


def load_healthbench(
    variant: str = "hard",
    *,
    limit: int | None = None,
    themes: tuple[str, ...] | None = None,
    cache_dir: Path | None = None,
) -> list[HealthBenchCase]:
    """Load real HealthBench cases from the official JSONL.

    Parameters
    ----------
    variant:
        One of ``"full"`` (5,000 cases), ``"hard"`` (1,000), or
        ``"consensus"`` (small reliability subset).
    limit:
        Cap the number of cases returned (after optional theme filter).
        ``None`` returns all.
    themes:
        If provided, only keep cases whose theme is in this set.
    cache_dir:
        Override the on-disk cache location (default
        ``~/.cache/sofia-healthbench``).
    """
    global CACHE_DIR
    if cache_dir is not None:
        CACHE_DIR = cache_dir
    path = _ensure_cached(variant)
    cases: list[HealthBenchCase] = []
    with path.open() as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            case = _convert(record)
            if themes is not None and case.theme not in themes:
                continue
            cases.append(case)
            if limit is not None and len(cases) >= limit:
                break
    logger.info(
        "Loaded %d HealthBench %s cases (themes=%s)",
        len(cases),
        variant,
        themes or "all",
    )
    return cases
