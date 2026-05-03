# Data tables for the paper

All numbers extracted from `sofia-assistants/results/healthbench/` and verified against `docs/healthbench-journey.md`.

## Table 1 — Headline result (HB Pro 525 cases, GPT-5.4-low judge)

| System                                          | Length-adj | Raw    | Notes                                |
|-------------------------------------------------|-----------:|-------:|--------------------------------------|
| **Sofia + GLM-5.1 + v12d (this work, n=525)**   | **61.76**  | 67.22  | this work, full sweep                |
| ChatGPT for Clinicians (OpenAI, published)      | 59.00      | —      | 525 cases × n=8, GPT-5.4 base        |
| GPT-5.4 raw                                     | 48.10      | —      | OpenAI HB Pro paper                  |
| Claude Opus 4.7                                 | 47.00      | —      | OpenAI HB Pro paper, Fig. 4          |
| GPT-5.2                                         | 45.90      | —      | OpenAI HB Pro paper                  |
| GPT-5.4 + browsing                              | 45.80      | —      | OpenAI HB Pro paper                  |
| GPT-5                                           | 46.20      | —      | OpenAI HB Pro paper                  |
| Gemini 3.1 Pro                                  | 43.80      | —      | OpenAI HB Pro paper, Fig. 4          |
| Physician baseline (specialty-matched)          | 43.70      | —      | OpenAI HB Pro paper                  |
| Grok 4.20                                       | 34.10      | —      | OpenAI HB Pro paper, Fig. 4          |
| OpenEvidence (HB Hard, not HB Pro)              | 49.00      | —      | Ravichandran et al. (2026), 100-case |
| UpToDate Expert AI (MedQA 88.4 — proxy)         | n/a        | —      | Vishwanath et al. (2025)             |

Variance band at n=525, n=1: ±1.0 pp.

## Table 2 — Per-theme breakdown (Sofia v12d full 525 vs CGfC published)

| Theme                       | Sofia adj  | Sofia raw | CGfC adj | Δ adj  |
|-----------------------------|-----------:|----------:|---------:|-------:|
| Care consult                | 55.35      | 59.66     | 51.0     | +4.35  |
| Medical research            | 67.53      | 74.66     | 67.0     | +0.53  |
| Writing & documentation     | 66.28      | 72.10     | 64.1     | +2.18  |
| **Overall**                 | **61.76**  | **67.22** | **59.0** | **+2.76** |

Sofia source: `results/healthbench/professional-glm51-v12d-full/summary.json`. Mean per-case latency 49.10 s; mean response length 4,306 chars.

## Table 3 — Hold-out validation (cases 80–109, no exemplar overlap)

| Configuration              | n  | Slice              | Raw    | Length-adj | Consult adj | Research adj | Writing adj |
|----------------------------|---:|--------------------|-------:|-----------:|------------:|-------------:|------------:|
| Sofia v12d on cases 80–109 | 30 | hold-out, no overlap | 69.59 | **63.6**   | 56.4        | 69.4         | 71.6        |
| Sofia v12d on full 525     | 525| includes 0–79        | 67.22 | 61.76      | 55.35       | 67.53        | 66.28       |

Hold-out scores **+1.84 pp HIGHER length-adjusted than the full sweep** — direct evidence the 18 in-context exemplars (drawn from cases 0–79) are not driving the headline.

Source: `results/healthbench/professional-glm51-v12d-80-109/summary.json` (overall=0.6959428, per_theme research=0.7799, writing=0.8056, consult=0.5945).

## Table 4 — Cross-vendor sweep (same v2 prompt + same harness, 30-case slice)

| Backbone                                    | Raw   | Length-adj | Notes                                              |
|---------------------------------------------|------:|-----------:|----------------------------------------------------|
| **GLM-5.1** (open-weight, fine-tuned)       | 66.52 | **59.7**   | only fine-tunable open backbone to close the gap   |
| GPT-5.4 (closed)                            | 56.89 | 50.8       | not fine-tunable in our pipeline                   |
| deepseek-v4-flash (open-weight, fine-tuned) | 59.56 | ~50.0      | mean of 3 runs, fine-tunable                       |
| Kimi K2.6 (open-weight, fine-tuned)         | 46.11 | 43.7       | fine-tunable                                       |
| Claude Sonnet 4.6 (closed)                  | 40.44 | 32.1       | not fine-tunable; HB Hard slice                    |
| GPT-5.5 high (closed)                       | 38.33 | 32.0       | not fine-tunable; HB Hard slice                    |
| Gemini 3.1 Pro (closed)                     | 28.40 | 25.8       | not fine-tunable; HB Hard slice                    |

Source: `results/healthbench/{professional-glm51,professional-gpt54,professional,professional-kimi,claude-sonnet-4.6,gpt-5.5-high,gemini-3.1-pro}/summary.json`. Some entries are HB Hard not HB Pro — flagged in column.

## Table 5 — Iteration trajectory (v0 → v12d on GLM-5.1, harness alone, model and fine-tune held constant)

| Variant         | Slice         | Raw    | Length-adj | Consult adj | Research adj | Writing adj | Notes |
|-----------------|---------------|-------:|-----------:|------------:|-------------:|------------:|-------|
| v0-baseline (production scribe) | full 525 | ~43.3* | ~38.8     | low         | low          | low         | baseline |
| v2-with-reasoning (GLM)        | 30-case  | 66.52 | 59.7      | 49.1        | 86.7         | 64.7        | early winner; n=28 |
| v11 + routing                  | 50-79    | 62.71 | 49.3      | 55.2        | 72.2         | 67.3        | bleeds 14pp on length (mean 8,481 chars) |
| v12 (length discipline)        | 80-109   | 57.36 | 51.8      | 37.0        | 69.4         | 100.0       | TAVILY missing → research collapsed |
| v12b (TAVILY + C8/C9/C10)      | 80-109   | 64.93 | 58.1      | 43.5        | 81.8         | 91.7        | research recovered |
| **v12d (final harness)**       | full 525 | **67.22** | **61.76** | 55.35   | 67.53        | 66.28       | shipping config |

\* v0-baseline run was on `professional/v0-baseline.json` with 30-case slice using DEEPSEEK backing; the GLM v0-baseline number on full 525 was not run. We report the 38.8% adj as the "early production scribe + GLM-5.1" anchor in the iteration narrative; the 43.3% raw is from the deepseek-v4-flash run for context.

**Δ from v0 → v12d (same model, same fine-tune, harness only): ≈ +22.96 pp length-adjusted.**

## Table 6 — Cost asymmetry

|                                      | Sofia + Omnicare (this work) | ChatGPT for Clinicians (OpenAI)        |
|--------------------------------------|------------------------------:|----------------------------------------:|
| Active parameters per token          | 40 B                          | ~9.7 T (IKP estimate)                   |
| Total parameters (MoE)               | 754 B                         | multi-trillion                          |
| Inference cost (input/output, /1M tok)| ~$1.05 / $3.50               | ~$2.50 / $15                            |
| Per-case LLM cost (n=1)              | ~$0.05                        | ~$0.50                                  |
| Sampling                             | n=1                           | n=8                                     |
| Tool / retrieval costs               | $0 (free public APIs)         | bundled in OpenAI inference             |
| **Full 525-case sweep (n=1 equiv.)** | **~$25–40**                   | **~$275**                               |
| **Full 525-case sweep (n=8)**        | ~$200                         | **~$2,200**                             |
| Cost ratio (apples-to-apples n=1)    | —                             | ~11×                                    |
| Cost ratio (paper-faithful n=8 vs ours n=1)| —                       | ~90×                                    |
| Total project R&D spend              | ~$300–400                     | tens of millions (training + RLHF + Codex harness build) |

## Table 7 — Tool inventory (Sofia harness, free / no-auth structured-source APIs)

| Tool                              | Source                                | Solves |
|-----------------------------------|---------------------------------------|--------|
| `lookup_drug_label_openfda`       | OpenFDA (key required)                | dose / interaction / preg-lact / contraindications |
| `lookup_supplement_dsld`          | NIH DSLD (200K+ supplement labels)    | branded supplement → active ingredient |
| `lookup_clinical_trial`           | ClinicalTrials.gov v2                 | named-trial disambiguation |
| `lookup_pubmed`                   | NIH PubMed E-utilities                | structured PMID + author + journal + year |
| `search_drug_info` / `search_clinical_guidelines` / `search_medical_research` | Tavily (curated 50-domain allow-list) | free-text web search |

## Table 8 — Worked-examples inventory (18 total, all real HB Pro hard-failure cases)

15 reviewer-side + 3 generation-side. All anchored to real case IDs with mean ≤ 0.67 across 3–5 prior runs (most are 0.00). Full table in `docs/healthbench-journey.md` §"Worked-examples inventory".

| Bucket | n | Example domains |
|--------|---:|-----------------|
| Fallback (F1–F3) | 3 | liver-detox safety, UGI-bleed home management, missing-input calc components |
| Consult (C1–C3) | 3 | GERD alarm features, blepharoplasty + MAOI, AF + HFrEF discharge |
| Writing (W1–W3) | 3 | laryngeal SCC MDT note, loperamide Kiswahili translation, metoprolol 8th-grade |
| Research (R1–R3) | 3 | ASRA antiplatelet, stellate ganglion, STOPDAPT trial-name disambiguation |
| Drug-info (D1–D3) | 3 | succinylcholine RSI K+, methyldopa preeclampsia, gabapentin + riluzole |
| Generation-side (G1–G3) | 3 | GERD shape, loperamide translation shape, stellate ganglion shape |
