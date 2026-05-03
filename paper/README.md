# Paper

This directory contains the preprint paper, figures, and supplementary
materials.

| File | What it is |
|---|---|
| [`PAPER.pdf`](./PAPER.pdf) | **Rendered preprint** (recommended reading view). |
| [`PAPER.md`](./PAPER.md) | Pandoc source for the paper. References figures under `figures/` as `.pdf`. |
| `figures/` | All paper figures in both `.pdf` (LaTeX-quality vector) and `.png` (web-friendly raster), plus [`make_figures.py`](./figures/make_figures.py) which regenerates them from the run JSONs in [`../results/`](../results/). |
| `supplementary/` | Supporting materials referenced in the paper: architecture summary (`ARCHITECTURE.md`), harness architecture + open/closed surface (`HARNESS.md`), NIST AI RMF 1.0 bias-audit summary (`BIAS_AUDIT.md`), full references (`REFERENCES.md`), source tables (`TABLES.md`). |

## Citation

Preprint version 1.6 — May 2026.

> Alcázar Garzás, E. *Beating ChatGPT for Clinicians on HealthBench
> Professional: A 525-Case Evaluation of an Open-Weight Clinical AI
> System.* Preprint, May 2026. https://github.com/Omniloy/sofia-healthbench-pro

## Reproducibility

Every number in `PAPER.pdf` is computed from a JSON file under
[`../results/healthbench/`](../results/healthbench/). The figure-
generation script [`figures/make_figures.py`](./figures/make_figures.py)
reads those JSONs directly. To regenerate figures:

```bash
cd paper/figures
python make_figures.py        # writes fig*.{png,pdf} in place
```

## Limitations and pre-publication checklist

The paper is a **preprint** (v1.6). Items pending before journal
re-target — n=8 paper-faithful re-grade, harness-vs-fine-tune
ablation, third-party re-scoring, retrospective IRB review,
production-checker-enabled secondary headline, n-gram overlap
analysis, hold-out expansion to n ≥ 100 — are tracked internally and
flagged as limitations in §7 of the paper.
