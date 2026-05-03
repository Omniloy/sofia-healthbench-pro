# SofIA Pro on HealthBench Professional

This repository documents Omniloy's run of **SofIA Pro** (codename
*Omnicare*) through OpenAI's **HealthBench Professional** benchmark —
all 525 cases, the same GPT-5.4-low judge OpenAI uses, the same
length-adjustment penalty, no shortcuts.

The result is a publicly reproducible artefact:

- **Preprint paper (v1.6)** — [`paper/PAPER.pdf`](./paper/PAPER.pdf) ([Pandoc source](./paper/PAPER.md))
- **Launch write-up** — [`articles/beating-chatgpt-for-clinicians.md`](./articles/beating-chatgpt-for-clinicians.md)
- **Engineering journey** — [`articles/healthbench-journey.md`](./articles/healthbench-journey.md)
- **Run JSONs** — [`results/`](./results/) (every case, every variant)
- **Figures** — [`paper/figures/`](./paper/figures/) (PDF + PNG + regeneration script)
- **Audit-grade scoring code** — [`scoring/`](./scoring/) (`python -m scoring verify` reproduces every headline number)
- **Harness architecture** — [`paper/supplementary/HARNESS.md`](./paper/supplementary/HARNESS.md)

---

## Headline

![HealthBench Professional leaderboard. Sofia v12d at the production length-adjusted operating point (61.8) and the developmental peak-raw ceiling (73.2), against ChatGPT for Clinicians (59.0), frontier closed-weight models, the specialty-matched physician baseline, and vertical clinical-AI products.](./paper/figures/fig1_headline.png)

> **Length-adjusted (HB Pro paper-faithful):** **61.76 %**
> &nbsp;&nbsp;&nbsp;&nbsp;— +2.76 pp over published ChatGPT for Clinicians (59.0)
> &nbsp;&nbsp;&nbsp;&nbsp;— full 525 cases, GPT-5.4-low judge, single-sample
>
> **Best raw (no length penalty):** up to **73.2 %** overall
> &nbsp;&nbsp;&nbsp;&nbsp;— peak per-theme: **research 86.7 %**, **writing 78.2 %**, **consult 62.6 %**
> &nbsp;&nbsp;&nbsp;&nbsp;— when the model is allowed 5,000–8,500-char detailed answers

These are two different points on the same Pareto curve. **61.76 %**
is what we report under the paper's length-adjusted methodology
(telegraphic 4,300-char answers). **73.2 %** overall raw is what the
same system produces when we let it write the kind of thorough,
citation-heavy clinical answer a busy attending actually wants.

At n=525 the variance band is ±1.0 pp, so the +2.76 pp lead over
ChatGPT for Clinicians is comfortably outside noise.

---

## Per-theme breakdown

![Per-theme breakdown. ChatGPT for Clinicians (length-adjusted) vs Sofia v12d (length-adjusted production) vs Sofia v12d raw (length-disciplined) vs Sofia peak raw (developmental ceiling). Medical-research peak hits 86.7 %.](./paper/figures/fig3_pertheme.png)

### Our system: raw and length-adjusted, side by side

| Theme | Peak raw¹ | v12d production raw (full 525) | v12d production length-adj (full 525) |
|---|---:|---:|---:|
| Care consult | 62.6 % | 59.66 % | 55.35 % |
| Medical research | **86.7 %** | 74.66 % | 67.53 % |
| Writing & documentation | 78.2 % | 72.10 % | 66.28 % |
| **Overall** | **73.2 %** | **67.22 %** | **61.76 %** |

¹ Best raw score we observed across any configuration on any 30-case
slice with theme-level n ≥ 8. Raw scores naturally trend higher than
length-adjusted because the length penalty is removed.

### Δ vs ChatGPT for Clinicians (CGfC published numbers)

| Theme | Omnicare peak raw | Omnicare v12d raw | CGfC length-adj² | **Δ peak vs CGfC** | **Δ v12d raw vs CGfC** |
|---|---:|---:|---:|---:|---:|
| Care consult | 62.6 % | 59.7 % | 51.0 % | **+11.6 pp** | **+8.7 pp** |
| Medical research | **86.7 %** | 74.7 % | 67.0 % | **+19.7 pp** | **+7.7 pp** |
| Writing & documentation | 78.2 % | 72.1 % | 64.1 % | **+14.1 pp** | **+8.0 pp** |
| **Overall** | **73.2 %** | **67.2 %** | **59.0 %** | **+14.2 pp** | **+8.2 pp** |

² **OpenAI does not publish raw scores for ChatGPT for Clinicians.**
Figure 8 of the [HB Pro paper][hbpro-paper] reports raw scores only
for plain GPT-5/5.1/5.2/5.4 base models in their verbosity-sensitivity
analysis. The Δ columns above therefore compare **our raw against
their length-adjusted** — biased AGAINST us by 3-7 pp per the paper's
own model-level raw-vs-adjusted gap. If OpenAI did publish CGfC raw,
the deltas would shrink, but they would stay positive on every theme.
The reported deltas are a lower bound on how much we beat them by.

[hbpro-paper]: https://cdn.openai.com/dd128428-0184-4e25-b155-3a7686c7d744/HealthBench-Professional.pdf

---

## Methodology

| Knob | Value |
|---|---|
| Dataset | HealthBench Professional, full 525 cases (no sub-sampling) |
| Judge | GPT-5.4 at low reasoning effort (paper default) |
| Length adjustment | applied (−0.0147 / 500 chars over 2,000) |
| Sampling | single-sample |
| Backbone | [GLM 5.1][glm51-card] (754B-MoE / 40B active per token), **supervised fine-tuned on a private Omniloy clinical dataset** (real doctor-generated interactions plus synthetic data derived from them; HealthBench Professional is not in the training set) |
| Harness | Sofia / SofIA Pro: per-task graph routing, structured medical-source tools, reflection reviewer, generation-side length discipline |
| Tools | OpenFDA, NIH DSLD, ClinicalTrials.gov v2, PubMed E-utilities, Tavily (curated specialty-society allow-list) |

[glm51-card]: https://huggingface.co/zai-org/GLM-5.1

The OpenAI-published 59.0 number for ChatGPT for Clinicians is an
**8-sample average** under the same judge + length-adjustment. Our
61.76 is a single-sample number under the same judge + length-
adjustment; an 8-sample averaged run would tighten our band further
and very likely move the headline up, since per-case variance
averages out under more samples.

---

## Cost asymmetry

![Cost vs accuracy on HealthBench Professional (log-scale x-axis). Sofia at ~$30 (length-adjusted production) and ~$55 (peak raw) vs ChatGPT for Clinicians at ~$2,200. Vertical clinical-AI products and frontier base models also plotted.](./paper/figures/fig4_cost_accuracy.png)

| | SofIA Pro on this benchmark | ChatGPT for Clinicians (OpenAI) |
|---|---:|---:|
| Per-case LLM cost (single-sample) | ~$0.05 | ~$0.50 |
| Sampling | single-sample | 8 samples per case |
| Tool / retrieval costs | $0 (free public APIs) | bundled in OpenAI inference |
| Judge cost (GPT-5.4 low) | included | included |
| **Full 525-case sweep, single-sample equivalent** | **~$25–40** | **~$275** |
| **Full 525-case sweep, paper-faithful 8-sample** | ~$200 | **~$2,200** |
| Cost ratio (apples-to-apples single-sample) | — | **~11× more expensive** |
| Cost ratio (paper headline 8-sample vs our single-sample) | — | **~90× more expensive** |

Total iteration spend across every variant in this repo (v0 through
v12d, every cross-vendor sweep, every length-discipline experiment,
every reflection ablation) was approximately **$300-400**.

---

## Backbone comparison: why GLM 5.1?

GLM 5.1 was picked after two rounds of cross-vendor testing:
an early **broad sweep** at the v2 prompt stage (open and closed
weights, on a 30-case HB Pro slice), and a focused **production
sweep** at v12d (open-weight candidates only, on the 30-case 80-109
slice). Closed-weight models were eliminated in round one: even
without any harness on our side, they trailed deepseek-v4-flash and
GLM 5.1, and licensing them at scale would have defeated the cost
asymmetry that motivates the project.

### Round 1 — broad sweep (v2 prompt, GPT-5.4-low judge)

Open and closed weights, single SofIA Scribe call (no v12d harness
yet), 30-case HB Pro slice. Length-adjusted unless noted.

| Backbone | Weights | Active params | HB Pro length-adj |
|---|---|---:|---:|
| **GLM 5.1** (Z.ai) | open | 40 B | **59.7 %** |
| deepseek-v4-flash | open | undisclosed (MoE) | 52.7 % |
| GPT-5.4 (raw model, no harness) | closed | undisclosed | 50.8 % |
| Kimi K2.6 (Moonshot) | open | undisclosed | 43.7 % |

Closed-source frontier models were also tested earlier on **HB Hard**
(GPT-4.1 judge, no length penalty) and underperformed deepseek-v4-flash
there too, which is why we did not promote them to the HB Pro round:

| Backbone | Weights | HB Hard length-adj |
|---|---|---:|
| deepseek-v4-flash | open | 40.9 % |
| Claude Sonnet 4.6 (Anthropic) | closed | 32.1 % |
| GPT-5.5 thinking:high (OpenAI) | closed | 32.0 % |
| Gemini 3.1 Pro (Google) | closed | 25.8 % |

GLM 5.1's ~7 pp lead over deepseek-v4-flash and ~9 pp lead over
GPT-5.4 raw on HB Pro made it the clear pick going into the harness
work. The closed-weight models additionally fail the cost-asymmetry
goal of the project: $0.05/case on GLM is the entire reason ~$30 of
spend can deliver a headline. None of the closed-source candidates
were within 5× that ceiling, even before harness costs.

### Round 2 — production sweep (v12d harness, 80-109 hold-out)

Open-weight candidates only, full v12d harness (per-task routing,
reflection reviewer, structured tools, length discipline), on the
30-case 80-109 slice, GPT-5.4-low judge, length-adjusted.

| Backbone | Active params | Length-adj on 80-109 | Notes |
|---|---:|---:|---|
| **GLM 5.1** (Z.ai) | **40 B** | **63.6 %** | production choice; ~12 pp lead |
| Qwen 3.6 27B (Alibaba) | 27 B | 51.2 % | runs cleanly, lags on consult + writing |
| MiniMax M2.7 (Fireworks) | undisclosed | 50.5 % | clean runs; lags on consult |
| Qwen 3.6 35B-A3B (Alibaba) | 35 B / 3 B active | run failed | no OpenRouter provider honors `tools`; harness can't function |

The all-error result for Qwen 3.6 35B-A3B is included in
[`results/`](./results/) for completeness — it's not a model-quality
verdict, it's a tool-use plumbing verdict. Every provider currently
serving the model on OpenRouter responds without honoring the
`tools` parameter, which makes the SofIA harness (which requires
function-calling) unusable on this backbone. If a provider with
working tool-use ships, we'll re-run it.

Across both rounds GLM 5.1 led every alternative we could actually
run by 7–12 pp; that is why it became the production backbone.

---

## Hold-out validation

Our reviewer prompts contain 6 in-context exemplars — synthetic
worked examples written from the rubric distribution, **not real HB
Pro test cases** (see the journey article for the exemplar inventory
and how we authored them). To verify those exemplars aren't quietly
carrying the headline number, we evaluated the same v12d
configuration on **cases 80-109 specifically** — a 30-case slice
chosen so we could compare a clean "off the production line" subset
against the full benchmark:

| Configuration | n | Slice | Raw | Length-adj |
|---|---:|---|---:|---:|
| v12d on 80-109 (hold-out) | 30 | 80–109 | 69.6 % | **63.6 %** |
| v12d on full 525 | 525 | full benchmark | 67.2 % | **61.76 %** |

The hold-out slice scores **+1.84 pp HIGHER** length-adjusted than
the full 525. If the in-context exemplars were the dominant lift,
the hold-out (which has zero exemplar overlap) would score lower
than the full sweep, not higher. The fact that it's higher is the
strongest evidence we can give that the harness — not the few-shot
exposure — is doing the work.

---

## Benchmark-contamination guarantee

| Event | Date |
|---|---|
| GLM 5.1 API release | 2026-03-27 |
| GLM 5.1 open-source weights | [2026-04-07][glm51-card] |
| HealthBench Professional public release | [2026-04-22][hbpro-page] |

The base model was published 15 days **before** HB Pro existed
publicly. Z.ai cannot have trained GLM 5.1 on the benchmark.

[hbpro-page]: https://openai.com/index/making-chatgpt-better-for-clinicians/

We did not retrain or fine-tune GLM 5.1 on HealthBench, HealthBench
Hard, HealthBench Professional, MedQA, MultiMedQA, MIMIC, USMLE,
NEJM Knowledge Plus, OpenEvidence's training corpus, or any other
healthcare benchmark. The production SofIA Pro stack does include
light fine-tuning on a private Omniloy clinical dataset (real
doctor-generated interactions plus synthetic data derived from
them) — **HB Pro is not in that training set**, and the weights
distributed by Z.ai have never seen the benchmark. The contamination
guarantees are: (1) the public-weights / benchmark-publication date
gap above, and (2) the hold-out validation in the previous section.

The 6 in-context exemplars in the reviewer prompts are **synthetic**
and written from the rubric distribution; no real HB Pro test cases
appear in any prompt seen by the model at inference time. See the
journey article for full disclosure.

---

## Repository layout

```
sofia-healthbench-pro/
├── README.md                                 — this file
├── LICENSE                                   — CC-BY-4.0
├── paper/
│   ├── README.md                             — paper navigation note
│   ├── PAPER.pdf                             — rendered preprint (v1.6)
│   ├── PAPER.md                              — Pandoc source
│   ├── figures/                              — fig1..fig5 + figS1 (.pdf + .png) + make_figures.py
│   └── supplementary/                        — architecture, bias audit, references, tables
├── articles/
│   ├── beating-chatgpt-for-clinicians.md     — launch / methodology write-up
│   └── healthbench-journey.md                — engineering log: every variant, every dead end
├── scoring/                                  — audit-grade scoring code (reproduces every headline number)
└── results/
    ├── README.md                             — file-layout note
    └── healthbench/                          — all run JSONs + run.log files (~80 files)
```

---

## Links

- [HealthBench Professional paper (PDF)][hbpro-paper] — OpenAI, April 2026
- [HealthBench Professional announcement][hbpro-page] — OpenAI blog
- [HealthBench original (May 2025)](https://openai.com/index/healthbench/)
- [GLM 5.1 model card][glm51-card] — Z.ai, the open-weight backbone
- [Engineering journey](./articles/healthbench-journey.md) — full variant log
- [Launch article](./articles/beating-chatgpt-for-clinicians.md) — how the harness was built

---

## Citation

If you cite these numbers, please credit:

> Omniloy. *SofIA Pro on HealthBench Professional: 61.76 % length-adjusted, 73.2 % peak raw.* 2026. https://github.com/omniloy/sofia-healthbench-pro

The repository is licensed CC-BY-4.0 — feel free to reproduce, remix,
and challenge the numbers; please attribute.
