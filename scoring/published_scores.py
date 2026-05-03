"""Published HealthBench scores from major AI labs.

Two leaderboards are tracked:

* **Original HealthBench** (May 2025, OpenAI paper arXiv:2505.08775):
  full 5,000-conversation benchmark, scored 0–1.

* **HealthBench Hard** (April 2026, OpenAI / "ChatGPT for Clinicians"
  release): hardest slice; scores reported on a 0–100 scale by OpenAI's
  blog and third-party trackers.

Numbers below are taken from the cited public sources. Where a model
was not benchmarked on a given variant the entry is omitted.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Original HealthBench (full benchmark, 0–1 scale)
# Source: arXiv:2505.08775 ("HealthBench") + OpenAI blog post
# ---------------------------------------------------------------------------
HEALTHBENCH_ORIGINAL: dict[str, float] = {
    "OpenAI o3": 0.60,
    "OpenAI GPT-4.1": 0.49,
    "OpenAI GPT-4o": 0.32,
    "OpenAI GPT-3.5 Turbo": 0.16,
    "Anthropic Claude 3.7 Sonnet": 0.27,
    "Google Gemini 2.5 Pro": 0.31,
    "xAI Grok 3": 0.32,
    "Meta Llama 4 Maverick": 0.22,
}

# ---------------------------------------------------------------------------
# HealthBench Hard (April 2026, 0–100 scale)
# Source: OpenAI "HealthBench Professional" briefing + LM Council /
# Vellum trackers, April 2026
# ---------------------------------------------------------------------------
HEALTHBENCH_HARD: dict[str, float] = {
    "Meta Muse Spark": 42.8,
    "OpenAI GPT-5.4 (ChatGPT for Clinicians)": 40.1,
    "Google Gemini 3.1 Pro": 20.6,
    "xAI Grok 4.2": 20.3,
    "Anthropic Claude Sonnet 4.6": 14.8,
}


def format_table(scores: dict[str, float], scale: str = "0-1") -> str:
    """Render a small left-aligned text table of model: score."""
    if not scores:
        return "(no data)"
    width = max(len(name) for name in scores) + 2
    lines = []
    sorted_scores = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    for name, score in sorted_scores:
        if scale == "0-100":
            lines.append(f"  {name:<{width}} {score:>5.1f}")
        else:
            lines.append(f"  {name:<{width}} {score * 100:>5.1f}%")
    return "\n".join(lines)
