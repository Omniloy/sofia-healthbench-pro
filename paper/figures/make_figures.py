"""
Publication-quality figures for the HB Pro paper.

APA-7-compliant. Colorblind-safe palette (Wong 2011). All figures
written to figures/ as PDF (vector) and PNG (raster, 300dpi).

Run: python make_figures.py
Deps: matplotlib, numpy
"""

from __future__ import annotations

import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# ---------------------------------------------------------------------------
# Style — APA-compliant defaults
# ---------------------------------------------------------------------------

plt.rcParams.update(
    {
        "font.family": "serif",
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 9,
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)

# Wong colorblind-safe palette
WONG = {
    "black": "#000000",
    "orange": "#E69F00",
    "sky_blue": "#56B4E9",
    "blueish_green": "#009E73",
    "yellow": "#F0E442",
    "blue": "#0072B2",
    "vermilion": "#D55E00",
    "purple": "#CC79A7",
}

OUTDIR = Path(__file__).parent
OUTDIR.mkdir(parents=True, exist_ok=True)


def save(fig, name: str) -> None:
    fig.savefig(OUTDIR / f"{name}.pdf")
    fig.savefig(OUTDIR / f"{name}.png", dpi=300)
    print(f"Wrote {name}.pdf and {name}.png")


# ---------------------------------------------------------------------------
# Figure 1 — HB Pro length-adjusted scores (headline)
# ---------------------------------------------------------------------------


def fig1_headline() -> None:
    systems = [
        ("Sofia v12d peak raw (unconstrained)", 73.20, WONG["orange"], False),
        ("Sofia v12d (this work, length-adj)", 61.76, WONG["vermilion"], False),
        ("ChatGPT for Clinicians", 59.00, WONG["blue"], False),
        ("OpenEvidence (est.)", 38.00, WONG["sky_blue"], True),
        ("UpToDate Expert AI (est.)", 35.00, WONG["sky_blue"], True),
        ("GPT-5.4 (raw)", 48.10, WONG["black"], False),
        ("Claude Opus 4.7", 47.00, WONG["black"], False),
        ("GPT-5", 46.20, WONG["black"], False),
        ("GPT-5.2", 45.90, WONG["black"], False),
        ("GPT-5.4 + browsing", 45.80, WONG["black"], False),
        ("Gemini 3.1 Pro", 43.80, WONG["black"], False),
        ("Physician baseline", 43.70, WONG["blueish_green"], False),
        ("Grok 4.20", 34.10, WONG["black"], False),
    ]
    # Sort descending by score
    systems = sorted(systems, key=lambda x: x[1], reverse=True)
    labels = [s[0] for s in systems]
    scores = [s[1] for s in systems]
    colors = [s[2] for s in systems]
    is_estimate = [s[3] for s in systems]

    fig, ax = plt.subplots(figsize=(7.5, 6.0))
    y = np.arange(len(labels))
    bars = ax.barh(y, scores, color=colors, edgecolor="black", linewidth=0.5)
    # Hatch the estimates
    for bar, est in zip(bars, is_estimate):
        if est:
            bar.set_hatch("///")
    # Hatch the peak raw row to mark the unconstrained-ceiling visual style
    bars[0].set_hatch("///")
    # Annotate each bar
    for yi, s in zip(y, scores):
        ax.text(s + 0.5, yi, f"{s:.1f}", va="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlabel("HealthBench Professional score (%)\n(length-adjusted unless noted; Sofia peak raw is unconstrained ceiling)")
    ax.set_xlim(0, 80)
    ax.axvline(59.0, color=WONG["blue"], linestyle="--", linewidth=0.8, alpha=0.5)
    # Legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=WONG["orange"], edgecolor="black", hatch="///",
              label="Sofia peak raw (unconstrained ceiling)"),
        Patch(facecolor=WONG["vermilion"], edgecolor="black",
              label="Sofia v12d (length-adjusted, full 525)"),
        Patch(facecolor=WONG["blue"], edgecolor="black", label="OpenAI products (length-adj)"),
        Patch(facecolor=WONG["blueish_green"], edgecolor="black", label="Physician baseline"),
        Patch(facecolor=WONG["sky_blue"], edgecolor="black", hatch="///",
              label="Vertical clinical AI (estimated, length-adj)"),
        Patch(facecolor=WONG["black"], edgecolor="black", label="Frontier closed models (length-adj)"),
    ]
    ax.legend(handles=legend_elements, loc="lower right", framealpha=0.95, fontsize=8)
    ax.set_title("Figure 1. HealthBench Professional scores — Sofia at production and peak operating points",
                 loc="left", fontweight="bold", fontsize=10)
    save(fig, "fig1_headline")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 2 — Iteration trajectory (v0 -> v12d on GLM-5.1, model + tune held constant)
# ---------------------------------------------------------------------------


def fig2_iteration() -> None:
    # (label, length_adj_pct, slice_size, slice_label)
    points = [
        ("v0", 38.8, 30, "production scribe"),
        ("v2", 59.7, 30, "+ reasoning preamble"),
        ("v11", 49.3, 30, "+ per-task routing"),
        ("v12", 51.8, 30, "+ length discipline"),
        ("v12b", 58.1, 30, "+ Tavily + consult rules"),
        ("v12d", 61.76, 525, "final harness (full 525)"),
        ("v12d hold-out", 63.6, 30, "cases 80–109 (no exemplar)"),
    ]
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    x = np.arange(len(points))
    y = [p[1] for p in points]
    labels = [p[0] for p in points]
    detail_labels = [p[3] for p in points]
    # Color: highlight v12d on full sweep and hold-out
    colors = [
        WONG["black"], WONG["black"], WONG["black"], WONG["black"], WONG["black"],
        WONG["vermilion"], WONG["orange"]
    ]
    ax.plot(x[:-1], y[:-1], color=WONG["black"], linewidth=1.5, marker="o",
            markerfacecolor=WONG["black"], markeredgecolor="black", markersize=8)
    # Plot v12d with highlight color
    ax.plot([x[5]], [y[5]], "o", color=WONG["vermilion"], markersize=11,
            markeredgecolor="black", zorder=5)
    # Hold-out as separate marker
    ax.plot([x[6]], [y[6]], "s", color=WONG["orange"], markersize=10,
            markeredgecolor="black", zorder=5, label="Hold-out (cases 80–109)")
    # Reference line: CGfC published
    ax.axhline(59.0, color=WONG["blue"], linestyle="--", linewidth=1,
               label="CGfC published (59.0)")
    # Reference line: physician baseline
    ax.axhline(43.7, color=WONG["blueish_green"], linestyle=":", linewidth=1,
               label="Physician baseline (43.7)")
    # Annotate each point with detail
    for xi, yi, lbl, det in zip(x, y, labels, detail_labels):
        ax.annotate(f"{lbl}\n{det}", (xi, yi), textcoords="offset points",
                    xytext=(0, 12), ha="center", fontsize=7.5)
    ax.set_xticks(x)
    ax.set_xticklabels([p[0] for p in points], rotation=0)
    ax.set_ylabel("HB Pro length-adjusted score (%)")
    ax.set_xlabel("Variant")
    ax.set_ylim(30, 70)
    ax.set_xlim(-0.5, len(points) - 0.5)
    ax.legend(loc="lower right", framealpha=0.95)
    ax.set_title("Figure 2. Iteration trajectory: GLM-5.1 + harness (model + fine-tune held constant)",
                 loc="left", fontweight="bold")
    save(fig, "fig2_iteration")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 3 — Per-theme breakdown (Sofia v12d vs CGfC)
# ---------------------------------------------------------------------------


def fig3_pertheme() -> None:
    themes = ["Care consult", "Medical research", "Writing & doc."]
    sofia_adj = [55.35, 67.53, 66.28]
    sofia_raw = [59.66, 74.66, 72.10]
    sofia_peak = [62.6, 86.7, 78.2]
    cgfc_adj = [51.0, 67.0, 64.1]

    x = np.arange(len(themes))
    w = 0.21
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    b1 = ax.bar(x - 1.5*w, cgfc_adj, w, label="CGfC (length-adj, OpenAI 2026)",
                color=WONG["blue"], edgecolor="black", linewidth=0.5)
    b2 = ax.bar(x - 0.5*w, sofia_adj, w, label="Sofia v12d (length-adj, production)",
                color=WONG["vermilion"], edgecolor="black", linewidth=0.5)
    b3 = ax.bar(x + 0.5*w, sofia_raw, w, label="Sofia v12d (raw, length-disciplined)",
                color=WONG["sky_blue"], edgecolor="black", linewidth=0.5)
    b4 = ax.bar(x + 1.5*w, sofia_peak, w, label="Sofia peak raw (unconstrained ceiling)",
                color=WONG["orange"], edgecolor="black", linewidth=0.5, hatch="///")
    for bars in (b1, b2, b3, b4):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, h + 0.7, f"{h:.1f}",
                    ha="center", fontsize=7)
    ax.set_xticks(x)
    ax.set_xticklabels(themes)
    ax.set_ylabel("HB Pro score (%)")
    ax.set_ylim(0, 100)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2,
              framealpha=0.95, fontsize=8, frameon=False)
    ax.set_title("Figure 3. Per-theme breakdown: Sofia at production and peak operating points",
                 loc="left", fontweight="bold", fontsize=10)
    plt.subplots_adjust(bottom=0.22)
    save(fig, "fig3_pertheme")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 4 — Cost vs accuracy
# ---------------------------------------------------------------------------


def fig4_cost_accuracy() -> None:
    # Peak-raw configs had longer mean response (~5,000-8,500 chars vs v12d's 4,306),
    # so output-token cost is roughly 50-100% higher. We center the peak point at $55.
    # (label, cost_per_525_USD, hb_pro_score_pct, marker, color, edge)
    systems = [
        ("Sofia peak raw (developmental)", 55, 73.20, "*", WONG["orange"], "black"),
        ("Sofia v12d (length-adjusted)",   30, 61.76, "*", WONG["vermilion"], "black"),
        ("ChatGPT for Clinicians",       2200, 59.0,  "X", WONG["blue"], "black"),
        ("GPT-5.4 (no harness)",          275, 48.1,  "o", WONG["black"], "black"),
        ("GPT-5.5 high",                  500, 39.0,  "o", WONG["black"], "black"),
        ("Claude Opus 4.7",               250, 47.0,  "o", WONG["black"], "black"),
        ("Gemini 3.1 Pro",                200, 43.8,  "o", WONG["black"], "black"),
        ("OpenEvidence (est.)",           100, 38.0,  "D", WONG["sky_blue"], "black"),
        ("UpToDate Expert AI (est.)",     100, 35.0,  "D", WONG["sky_blue"], "black"),
        ("Physician baseline",           1500, 43.7,  "P", WONG["blueish_green"], "black"),
    ]
    fig, ax = plt.subplots(figsize=(7.5, 5.2))
    for lbl, c, s, m, col, edge in systems:
        ax.scatter(c, s, marker=m, s=160 if "peak" in lbl.lower() else 130,
                   color=col, edgecolor=edge, linewidth=0.8, zorder=3)
        # Offset peak label up, v12d label down to avoid overlap
        if "peak" in lbl.lower():
            ax.annotate(lbl, (c, s), xytext=(8, 5), textcoords="offset points", fontsize=7.5,
                        fontweight="bold")
        elif "v12d" in lbl.lower():
            ax.annotate(lbl, (c, s), xytext=(8, -10), textcoords="offset points", fontsize=7.5)
        else:
            ax.annotate(lbl, (c, s), xytext=(7, 4), textcoords="offset points", fontsize=7.5)
    # Connecting arrow from v12d to peak showing the cost shift at peak operating point
    ax.annotate("", xy=(55, 73.2), xytext=(30, 61.76),
                arrowprops=dict(arrowstyle="->", color=WONG["vermilion"],
                                linestyle=":", linewidth=1.0, alpha=0.6),
                zorder=2)
    ax.text(40, 67.5, "+50–100% cost\nat peak", fontsize=6.5,
            color=WONG["vermilion"], alpha=0.8, ha="center")
    ax.set_xscale("log")
    ax.set_xlabel("Cost per 525-case sweep (USD, log scale)")
    ax.set_ylabel("HB Pro score (%)")
    ax.set_xlim(10, 5000)
    ax.set_ylim(30, 80)
    ax.grid(True, which="both", alpha=0.2, linestyle=":")
    ax.set_title("Figure 4. Cost vs accuracy — Sofia at production and peak operating points",
                 loc="left", fontweight="bold", fontsize=10)
    save(fig, "fig4_cost_accuracy")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 5 — Peak raw per theme (unconstrained ceiling vs production vs CGfC)
# ---------------------------------------------------------------------------


def fig5_peakraw() -> None:
    themes = ["Care consult", "Medical research", "Writing & doc.", "Overall"]
    cgfc_adj = [51.0, 67.0, 64.1, 59.0]
    v12d_raw = [59.66, 74.66, 72.10, 67.22]
    peak_raw = [62.6, 86.7, 78.2, 73.2]

    x = np.arange(len(themes))
    w = 0.27
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    b1 = ax.bar(x - w, cgfc_adj, w, label="CGfC (length-adj, OpenAI 2026)",
                color=WONG["blue"], edgecolor="black", linewidth=0.5)
    b2 = ax.bar(x, v12d_raw, w, label="Sofia v12d raw (length-disciplined, full 525)",
                color=WONG["vermilion"], edgecolor="black", linewidth=0.5)
    b3 = ax.bar(x + w, peak_raw, w,
                label="Sofia peak raw (unconstrained ceiling, theme-level n ≥ 8)",
                color=WONG["orange"], edgecolor="black", linewidth=0.5, hatch="///")
    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, h + 1.0, f"{h:.1f}",
                    ha="center", fontsize=7.5)
    # Annotate Δ peak vs CGfC above each peak bar (offset enough to clear the value label)
    for xi, peak, cg in zip(x, peak_raw, cgfc_adj):
        delta = peak - cg
        ax.text(xi + w, peak + 7.5, f"Δ {delta:+.1f}",
                ha="center", fontsize=8.5, fontweight="bold",
                color=WONG["blueish_green"])
    ax.set_xticks(x)
    ax.set_xticklabels(themes)
    ax.set_ylabel("HB Pro score (%)")
    ax.set_ylim(0, 110)
    # Legend below the plot to avoid colliding with annotations
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18),
              ncol=3, framealpha=0.95, fontsize=8, frameon=False)
    ax.set_title("Figure 5. Peak raw vs production raw vs CGfC published, per theme",
                 loc="left", fontweight="bold")
    plt.subplots_adjust(bottom=0.18)
    save(fig, "fig5_peakraw")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Supplementary Figure S1 — Hold-out vs full sweep
# ---------------------------------------------------------------------------


def figS1_holdout() -> None:
    themes = ["Overall", "Care consult", "Medical research", "Writing & doc."]
    full = [61.76, 55.35, 67.53, 66.28]
    holdout = [63.60, 56.40, 69.40, 71.60]
    delta = [h - f for h, f in zip(holdout, full)]

    x = np.arange(len(themes))
    w = 0.35
    fig, ax = plt.subplots(figsize=(7.5, 4))
    b1 = ax.bar(x - w/2, full, w, label="Full sweep (n=525)",
                color=WONG["vermilion"], edgecolor="black")
    b2 = ax.bar(x + w/2, holdout, w, label="Hold-out (cases 80–109, n=30, no exemplar overlap)",
                color=WONG["orange"], edgecolor="black", hatch="///")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, h + 0.5, f"{h:.1f}",
                    ha="center", fontsize=8)
    # Delta annotations
    for xi, d in zip(x, delta):
        sign = "+" if d >= 0 else ""
        ax.text(xi, max(full[xi], holdout[xi]) + 4, f"Δ {sign}{d:.2f}",
                ha="center", fontsize=8, fontweight="bold",
                color=WONG["blueish_green"] if d > 0 else WONG["vermilion"])
    ax.set_xticks(x)
    ax.set_xticklabels(themes)
    ax.set_ylabel("HB Pro length-adjusted score (%)")
    ax.set_ylim(0, 85)
    ax.legend(loc="upper right", framealpha=0.95)
    ax.set_title("Figure S1. Hold-out validation: cases 80–109 (no exemplar overlap) vs full sweep",
                 loc="left", fontweight="bold")
    save(fig, "figS1_holdout")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


if __name__ == "__main__":
    fig1_headline()
    fig2_iteration()
    fig3_pertheme()
    fig4_cost_accuracy()
    fig5_peakraw()
    figS1_holdout()
    print("All figures generated to:", OUTDIR)
