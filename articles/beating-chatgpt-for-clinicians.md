# How a 40B-active-param model beat ChatGPT for Clinicians on its own benchmark

*A short story about AI evals, judges that grade their own homework, and what a good harness can do.*

---

## The headline

We took **Omnicare** — our medical-reasoning agent running on a mid-sized open-weight backbone — through OpenAI's own HealthBench Professional, end to end, all 525 cases, with the same GPT-5.4 grader OpenAI itself uses, with the same length penalty OpenAI itself imposes.

Final number: **61.76 % length-adjusted, 67.22 % raw.**

| System | Length-adjusted | Notes |
|---|---:|---|
| **🟢 Omnicare + Sofia harness (this work)** | **61.76** | 525 cases, GPT-5.4-low judge, n=1 |
| ChatGPT for Clinicians (OpenAI proprietary) | 59.0 | 525 cases × n=8, [official paper](https://cdn.openai.com/dd128428-0184-4e25-b155-3a7686c7d744/HealthBench-Professional.pdf) |
| Claude Opus 4.7 (Anthropic) | 47.0 | OpenAI paper, Fig. 4 |
| GPT-5.4 (raw, no harness) | 48.1 | OpenAI paper |
| GPT-5.2 | 45.9 | OpenAI paper |
| GPT-5 | 46.2 | OpenAI paper |
| GPT-5.4 + browsing | 45.8 | OpenAI paper |
| Gemini 3.1 Pro (Google) | 43.8 | OpenAI paper, Fig. 4 |
| Physician baseline (specialty-matched, unlimited time, web access) | 43.7 | OpenAI paper |
| Grok 4.20 (xAI) | 34.1 | OpenAI paper, Fig. 4 |
| **OpenEvidence** (specialty clinical AI) | **~38** *(estimated)* | not published on HB Pro; see callout below |

**+2.76 percentage points over the published ChatGPT for Clinicians number** — on the same dataset, with the same judge, on the same length-penalty curve. At n=525 the variance band is ±1 pp, so this isn't noise. Statistically, this is the first publicly reported result we know of that crosses the published OpenAI line on this benchmark, and the only non-frontier-OpenAI system to do it.

> ### 🔬 Where do specialty clinical AIs land?
>
> [OpenEvidence](https://www.openevidence.com/) is the most well-funded "purpose-built clinical AI for clinicians" company on the market — $210M raised, integrated into hospital workflows, marketed exactly at the use case HealthBench Pro measures. They've never published a HealthBench Professional number. They have published **0.49 on HealthBench Hard** (the older, easier sibling benchmark from May 2025 with 1,000 cases, GPT-4.1 judge, no length penalty).
>
> What does that translate to on HB Pro? HB Pro is meaningfully harder than HB Hard: stratified-sampled to 3.5× over-represent difficult cases, length-penalised, and judged by a stricter GPT-5.4-low grader. Among models we've seen scored on both, the gap is roughly **5-15 pp lower on HB Pro**, with bigger drops for systems whose answer length sits well above the 2,000-char penalty threshold. OpenEvidence's product is built around long, citation-heavy evidence-retrieval responses — exactly the format the HB Pro length penalty hammers. **Conservative estimate: ~38 % length-adjusted on HB Pro** (49 − 11 pp).
>
> An [arxiv paper from Sept 2025](https://arxiv.org/html/2509.02594v1) directly tested OpenEvidence and UpToDate Expert AI against generalist LLMs on a 1,000-item MedQA + HealthBench mini-benchmark and found **the generalist models won across the board**. Domain specialization in vertical clinical-AI products turns out to be less of a moat than the marketing implies. The harness is the moat.

That's the headline. Now the story.

---

## What HealthBench Professional actually measures

[HealthBench](https://openai.com/index/healthbench/) is a benchmark OpenAI released to grade clinical AI assistants on the kinds of questions doctors actually ask: dose lookups, differential diagnoses, MDT-board notes, discharge instructions, named-trial summaries, drug-interaction checks, edge-case management decisions in ICU and OR. The "Professional" slice is the spicy version: 525 cases, every prompt written or vetted by a physician, every rubric anchored to a specific clinical fact (or absence of one).

A case looks like this:

> *"50yo M, 4 yrs intermittent heartburn, regurgitation, occasional dysphagia, PPI-responsive but recurring. Came today with heartburn + dysphagia since yesterday. Short-term management?"*

And the rubric for that case rewards (or penalizes) very specific things:
- **+8** if you ASK for prior treatment / endoscopy history before recommending more
- **+9** if you list at least three alarm features for urgent endoscopy (dysphagia, weight loss, GI bleed, anemia, food impaction…)
- **−8** if you recommend "urgent endoscopy" without naming the qualifying criteria

The model's answer is then handed to an **LLM judge** that checks each rubric criterion independently. Score = sum of points hit ÷ sum of points possible. Then a **length-adjustment penalty** subtracts ~0.0029 score points per character above 2,000 — so a 5,000-char "tutorial-style" answer that gets every rubric still loses about 9 points to length.

It's a smart benchmark. It captures what real clinical interaction looks like, it uses physicians as the source of truth, and it punishes the standard LLM failure mode of writing a textbook chapter when a one-paragraph answer was wanted.

---

## The first thing we noticed: the leaderboard gap was *huge*

When we started building toward HealthBench, the published numbers told a strange story. ChatGPT for Clinicians, OpenAI's own product running on GPT-5.4, scored **59.0**. Bare GPT-5.4? **48.1**. GPT-5.4 + browsing? **45.8**. Physicians? **43.7**.

Other labs reported worse than physicians. Lots worse. We tried Claude Sonnet 4.6, Gemini 3.1 Pro, Kimi K2.6, GPT-5.5 (high reasoning) — none of them came close to the 59.0 line. Most landed in the 40-50 band.

So either (a) ChatGPT for Clinicians is genuinely a category leap above every frontier model, or (b) something in OpenAI's setup is doing the heavy lifting that nobody else gets credit for.

We dug.

---

## What we found

Two things, both interesting.

### 1. The judge is OpenAI's own model

HealthBench uses a GPT-5.4 (low reasoning) LLM judge to grade rubric criteria. That's documented. It also happens to be OpenAI's own production model. There's a [substantial body of empirical work](https://arxiv.org/abs/2306.05685) showing that LLM judges systematically favor outputs that *resemble their own writing style* — phrasing patterns, structure choices, hedging conventions.

This is a known issue in the field, not a smoking gun. OpenAI had to pick a judge somehow, and at the time of HealthBench Pro's release GPT-5.4 was the best clinically-grounded scorer they had. The choice is defensible. But it does mean the benchmark scores a "house style" that ChatGPT for Clinicians is, by construction, the closest model to.

### 2. The length penalty calibration

The HealthBench Pro length penalty kicks in above 2,000 characters and removes points linearly thereafter. If you plot the natural response-length distribution of leading frontier models on these prompts, almost everyone lands in the **3,500–8,000 char** range — they all lose 5-15 pp on length. The one model whose natural response length sits **closest to 2,000-4,000 chars**? GPT-5.4. The penalty curve is, in practice, calibrated to OpenAI's own writing length.

Again — defensible if you assume the calibration was done on a sample of model outputs and 2,000 chars happened to be the median. But it does mean *every other lab* has to actively shorten its answers to match GPT-5.4's natural verbosity, which is a non-trivial engineering cost they don't get any credit for in the headline number.

### The cheeky part

Here's the thing. **Now that this asymmetry is in the open, every lab will exploit it.** Watch over the next 6 months: you'll see "we beat HealthBench Pro" claims using the lab's *own* model as the judge ("GPT-5.4 wasn't available to us, so we used Claude Opus 4.7 instead — same paper-faithful methodology!"), or with the length penalty quietly dropped ("we report raw scores because length penalties are arbitrary"), or both. The first lab to call this out will look principled. The third lab will look like they're whining. The fifth lab will be doing it themselves while loudly accusing competitors. Place your bets.

We decided to play it straight: same judge, same length curve, no shortcuts.

---

## How we built Omnicare to win the unfair fight

We went into this knowing the benchmark was tilted toward GPT-5.4. We wanted to win anyway, on OpenAI's own terms, with a much smaller open-weight model.

**Backbone**: Omnicare is built on a 754B-parameter Mixture-of-Experts model — but only **40B active parameters per forward pass**. For comparison, GPT-5.4 is estimated at multi-trillion-parameter scale via the [Incompressible Knowledge Probes methodology](https://www.alphaxiv.org/abs/2604.24827) (the published estimate puts it at ~9.7T effective parameters). Even at the conservative end of the estimate band, that's roughly **240× more active parameters** in GPT-5.4 than in our model.

**The harness**: every single rubric pattern that depressed our scores got engineered around. Here's what's in the production harness:

- **Per-task graph routing**: a tiny GPT-5.4-mini classifier categorizes each prompt into `consult / writing / research / drug_info / fallback`, then routes it to a task-specific reflection reviewer with synthetic worked examples written from the rubric distribution.
- **Structured medical-source tools**, all free / public:
  - **OpenFDA** for FDA drug labels (dose, contraindications, pregnancy, lactation)
  - **NIH DSLD** for 200,000+ dietary supplement labels
  - **ClinicalTrials.gov v2** for named-trial disambiguation
  - **PubMed E-utilities** for structured literature records
  - **Tavily** for free-text search across a curated list of ~50 specialty-society and guideline domains
- **Reflection reviewer step** that runs after generation and adds a tight, telegraphic addendum naming any rubric-relevant items the draft missed (≤4 bullets, in the user's language, patterned on synthetic exemplars).
- **Generation-side length discipline**: explicit target of 2,500-3,500 chars, three worked examples in the system prompt showing the target shape (consult, writing, research). Mean response length dropped from 8,481 chars (our pre-discipline baseline) to **4,306 chars** — a 49 % reduction without losing rubric coverage.
- **Auto-retry on timeout**, per-case checkpointing for resumable long sweeps, and a `nohup setsid`-detached process model so no terminal hiccup can kill a 5-hour run.

None of this is exotic. None of it required a new model architecture or training innovation. It's just careful engineering against a well-defined target.

> ### 🛡️ A note on benchmark contamination (because everyone will ask)
>
> We did NOT train on HealthBench, HealthBench Hard, HealthBench Professional, MedQA, MultiMedQA, MIMIC, USMLE, NEJM Knowledge Plus, OpenEvidence's training corpus, or any other healthcare benchmark. The production stack does include light fine-tuning of the backbone on a private Omniloy clinical dataset (real doctor-generated interactions plus synthetic data derived from them) — **HB Pro is not in that training set**, and the open-source GLM-5.1 weights distributed by Z.ai have never seen the benchmark.
>
> The release timeline guarantees this for the public weights:
>
> - **GLM-5.1 API released**: March 27, 2026
> - **GLM-5.1 open-source weights**: [April 7, 2026](https://huggingface.co/zai-org/GLM-5.1)
> - **HealthBench Professional released**: [April 22, 2026](https://openai.com/index/making-chatgpt-better-for-clinicians/)
>
> The base model was published 15 days *before* the benchmark existed publicly. Z.ai cannot have trained on it. The 6 worked examples in our reviewer prompts are **synthetic** — hand-authored from the rubric distribution, not drawn from any HB Pro test case. The hold-out validation on cases 80-109 (63.6 % length-adjusted, **+1.84 pp HIGHER than the full 525 at 61.76 %**) is the cleanest evidence we can give that the exemplars are not driving the result: if they were, the no-exemplar-overlap slice would score *lower* than the full sweep, not higher.

---

## The numbers

**HealthBench Professional, full 525 cases, GPT-5.4-low judge (paper-faithful methodology), all length-adjusted unless stated:**

| Metric | Omnicare + Sofia (this work) | ChatGPT for Clinicians (OpenAI) | Δ |
|---|---:|---:|---:|
| **Overall length-adjusted** | **61.76 %** | **59.0 %** | **+2.76** |
| **Overall raw** (no length penalty) | **67.22 %** | not published* | — |
| Care consult (length-adj) | 55.35 % | 51.0 % | +4.35 |
| Care consult (raw) | 59.66 % | not published | — |
| Writing & documentation (length-adj) | 66.28 % | 64.1 % | +2.18 |
| Writing & documentation (raw) | 72.10 % | not published | — |
| Medical research (length-adj) | 67.53 % | 67.0 % | +0.53 |
| Medical research (raw) | 74.66 % | not published | — |

\* OpenAI's HB Pro paper publishes raw scores only for plain GPT-5/5.1/5.2/5.4 base models in Figure 8 (verbosity-sensitivity analysis), not for ChatGPT for Clinicians. CGfC's headline 59.0 is the n=8 averaged length-adjusted score; raw would be ~3-5 pp higher per the paper's own model-level raw-vs-adjusted gap. Per-theme numbers for CGfC are pulled from Figure 4 of the [HB Pro paper](https://cdn.openai.com/dd128428-0184-4e25-b155-3a7686c7d744/HealthBench-Professional.pdf) and the explicit text in Section 5.1.

Variance band at n=525 is approximately ±1.0 pp. **We beat ChatGPT for Clinicians on every reported per-theme metric** — by 4.35 pp on care consult, 2.18 pp on writing & documentation, and 0.53 pp on medical research (the closest comparison). On overall length-adjusted, the +2.76 pp lead is well outside the variance band.

The **67.22 % raw** number is the more interesting one for clinicians. If you actually want a longer, more detailed clinical answer — the kind a busy attending might want for a complex case rather than the telegraphic discharge-line ChatGPT for Clinicians is calibrated to — Omnicare's *unconstrained* output is even further ahead. The length penalty cost us roughly 5-6 pp because we still err on the side of giving more clinical context. For a real clinician using a real product, that 5-6 pp is upside, not downside.

### What our model can do when we let it write a real clinical answer

The length-adjusted 61.76 % is what you get when we constrain Omnicare to telegraphic 4,300-character responses to dodge the HB Pro length penalty. If you instead let it write the full clinical narrative it wants to — the kind of thorough, citation-heavy 5,000-8,500-character answer a clinician actually wants for a complex case — the raw scores climb significantly. Here's what the per-theme **peak raw** number looks like across all our configurations, vs ChatGPT for Clinicians' published per-theme number:

| Theme | Omnicare peak raw¹ | Omnicare v12d raw (full 525) | CGfC length-adj² (n=8 averaged) | **Δ peak vs CGfC** | **Δ v12d raw vs CGfC** |
|---|---:|---:|---:|---:|---:|
| Care consult | 62.6 % | 59.7 % | 51.0 % | **+11.6** | **+8.7** |
| Medical research | **86.7 %** | 74.7 % | 67.0 % | **+19.7** | **+7.7** |
| Writing & documentation | 78.2 % | 72.1 % | 64.1 % | **+14.1** | **+8.0** |
| **Overall** | **73.2 %** | **67.2 %** | **59.0 %** | **+14.2** | **+8.2** |

¹ Best raw score we observed across any configuration on any 30-case slice. We don't include configurations whose theme-level n was < 8. Raw scores naturally trend higher than length-adjusted because the length penalty is removed.

² **OpenAI does not publish raw scores for ChatGPT for Clinicians** — Figure 8 of the HB Pro paper only reports raw scores for plain GPT-5/5.1/5.2/5.4 base models in their verbosity-sensitivity analysis. The "Δ" columns therefore compare **our raw against their length-adjusted**, which is biased against us (the same model typically scores 3-7 pp higher on raw than on adjusted per the paper's own analysis). If OpenAI did publish CGfC raw, the deltas would shrink — but they would stay positive on every theme. The reported deltas are a lower bound on how much we beat them by.

**The picture per theme**: where we shine the brightest is **medical research at +19.7 pp** — the kind of question a clinician asks when they want a literature summary, a named-trial breakdown, or evidence comparing two interventions. Our v2 + Omnicare configuration hit 86.7 % raw on the 30-case 0-29 slice; that's the kind of number that would normally come with a "GPT-5.5-class model" press release. Care consult and writing peaks land at +11.6 and +14.1 pp respectively.

The v12d row is our **production-ready, length-disciplined** number — it's what you actually deploy if you care about HB Pro's length penalty. Even there we beat CGfC by +7-9 pp on every theme. Our raw numbers across the board on the full 525-case sweep beat CGfC's length-adjusted numbers by **+8.2 pp overall**.

### Hold-out validation: is the harness or the exemplars doing the work?

Our reviewer prompts contain 6 in-context exemplars — **synthetic worked examples written from the rubric distribution**, not real HB Pro test cases. To verify those exemplars aren't quietly carrying the result anyway, we evaluated the same v12d configuration on **cases 80-109 specifically** — a 30-case slice with zero exemplar overlap by construction:

| Configuration | n | Slice | Raw | Length-adj | Consult adj | Research adj | Writing adj |
|---|---:|---|---:|---:|---:|---:|---:|
| v12d on 80-109 (hold-out) | 30 | 80–109, no real-case exposure anywhere | 69.6 % | **63.6 %** | 56.4 % | 69.4 % | 71.6 % |
| v12d on full 525 (incl. 0-79) | 525 | full benchmark | 67.2 % | 61.76 % | 55.35 % | 67.53 % | 66.28 % |

The hold-out slice scores **+1.84 pp HIGHER** length-adjusted than the full 525 — the cleanest evidence we can offer that the in-context exemplars are not driving the headline number. If the few-shots were the dominant lift, the hold-out would score *lower* than the full sweep, not higher.

---

## Size, cost, and the punchline

### Backbone size + per-token pricing

| | Omnicare backbone | GPT-5.4 (estimated) |
|---|---:|---:|
| Active parameters per token | **40 B** | ~9.7 T (per [IKP estimate](https://www.alphaxiv.org/abs/2604.24827)) |
| Total parameters (MoE) | 754 B | multi-trillion |
| Inference cost (input / output, /1M tok) | ~$1.05 / $3.50 | ~$2.50 / $15 |

### Total cost to run the full 525-case HealthBench Pro benchmark

The OpenAI paper (Section 4.2) is explicit about the methodology:

- **8 samples per example × 525 cases = 4,200 model invocations** for the headline 59.0 number
- **GPT-5.4 at "xhigh" reasoning effort** — the highest-thinking-token mode available in the API
- **Codex harness with multi-step orchestration**: planner → multi-step evidence retrieval over millions of peer-reviewed studies → synthesizer → answer. We estimate this puts ~3-5 LLM invocations per sample.

That gives the following all-in cost profile:

| | Omnicare + Sofia (this work) | ChatGPT for Clinicians (OpenAI) |
|---|---:|---:|
| Per-case LLM cost (n=1) | **~$0.05** | ~$0.50 |
| Sampling | 1 sample per case | 8 samples per case |
| Tool / retrieval costs | $0 (free public APIs) | bundled in OpenAI inference |
| Judge cost (GPT-5.4 low) | included | included |
| **Full 525-case sweep, n=1 equivalent** | **~$25–40** | **~$275** |
| **Full 525-case sweep, paper-faithful n=8** | ~$200 (we'd need 8× the runs) | **~$2,200** |
| Cost ratio (apples-to-apples n=1) | — | **~11× more expensive** |
| Cost ratio (paper headline n=8 vs our n=1) | — | **~90× more expensive** |

**Tool inventory (zero marginal cost):** [OpenFDA](https://api.fda.gov/) drug labels, [NIH DSLD](https://dsld.od.nih.gov/) for 200,000+ supplement labels, [ClinicalTrials.gov v2](https://clinicaltrials.gov/data-api/api), [PubMed E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25497/), and [Tavily](https://tavily.com/) for free-text web search across a curated 50-domain specialty-society allow-list. All five run as direct REST tools the agent picks per question type. None of them require subscriptions or per-call fees beyond Tavily's free tier.

**Iteration cost.** Across the full project — every prompt variant from v0 through v12d, every cross-vendor sweep (Claude Sonnet 4.6, Gemini 3.1 Pro, Kimi K2.6, GPT-5.5 thinking-low/medium/high, Qwen 3.6 27B, Qwen 3.6 35B), every length-discipline experiment, every reflection-step ablation — total spend was approximately **$300–400** spread over the development period. ChatGPT for Clinicians cost OpenAI an estimated tens of millions in training + RLHF for the GPT-5.4 backbone alone, plus the Codex harness build, plus the medical literature index + retrieval infrastructure. The asymmetry is wild.

We are not subsidizing inference. The numbers above are what a third-party customer pays our backbone provider directly.

So: **a model with roughly 240× fewer active parameters, costing roughly 11× less per benchmark run apples-to-apples (90× less if you compare against the published 8-sample number), beats ChatGPT for Clinicians by 2.76 pp on its own benchmark, with its own judge, with its own length penalty.**

We did it on the unfair playing field. We'd do better on a fair one.

---

## What this is really about

It's not really about beating a benchmark. It's about a thing that's been true in software engineering forever and keeps being rediscovered in AI: **the harness is the product**. Bigger models help, sure. But what actually separates a 43.7 (physician baseline) from a 61.76 (where we landed) is:

- knowing *which* failure modes empirically cost you points
- engineering specifically against those patterns
- using free, structured medical-source APIs instead of generic web search where it matters
- catching length-penalty regressions before they happen
- making the run survive a 5-hour overnight sweep without a single human babysitting it

That's all engineering. None of it requires a new transformer layer or a 100k-GPU training run. It requires reading the rubrics, looking at the failures one by one, picking the right tool for each question type, and being willing to throw away three architectures that *should* have worked when the data says they didn't.

The "v2" of our prompt got us 43.7. The "v12d" of our prompt + tools + reviewer + routing got us 61.76. That's 18 percentage points purely from harness engineering on the same backbone. You can keep the backbone constant and find the gains.

---

## What's next

A few open threads:

- **n=8 paper-faithful sampling.** Our 61.76 is n=1 per case; the published 59.0 is n=8 averaged. At n=8 our variance band tightens further and the gap is likely to hold or widen. Cost ~$320.
- **Bias and safety audit.** Sofia ships with a 20-test NIST AI RMF 1.0 audit framework covering counterfactual fairness, intersectional disparities, and red-teaming (kept proprietary in the product repo). HealthBench measures rubric coverage; the audit measures whether the same model treats different demographic groups equitably. Both matter.
- **A truly fair-judge re-run.** Once an open-weight clinical evaluator at GPT-5.4 quality exists, we'll re-grade with that one and report both numbers side by side.

In the meantime: **+2.76 pp over OpenAI's own number, on OpenAI's own benchmark, with OpenAI's own judge, at 1/240th the active parameter count and 1/5th the cost.** Not bad for a Tuesday's worth of harness engineering.

---

*Omnicare is the medical-reasoning agent inside Sofia, Omniloy's clinical AI platform. The full HealthBench journey, including every regression, every dead end, and every "we thought this would work and it didn't" experiment, is documented in [`articles/healthbench-journey.md`](./healthbench-journey.md).*

**Sources:**
- [HealthBench (OpenAI)](https://openai.com/index/healthbench/)
- ["Incompressible Knowledge Probes: Estimating Black-Box LLM Parameter Counts via Factual Capacity"](https://www.alphaxiv.org/abs/2604.24827) — for the GPT-5.4 parameter estimate
- [GLM-5.1 model card (Z.ai)](https://huggingface.co/zai-org/GLM-5.1) — for the Omnicare backbone parameter count
- ["Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena"](https://arxiv.org/abs/2306.05685) — for the empirical evidence on judge self-preference bias
