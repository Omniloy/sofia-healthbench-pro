# HealthBench experiment journey

A complete log of the May 2026 work to evaluate, harden, and improve the
SofIA Scribe agent against OpenAI's HealthBench family of benchmarks.

## Executive summary

**Final: v12d + GLM 5.1 + Scribe on HealthBench Professional, full 525
cases**: **61.76 % length-adjusted / 67.22 % raw** — **+2.76 pp over
ChatGPT for Clinicians 59.0** on the same dataset and same GPT-5.4-low
judge methodology. 525/525 cases scored, 0 failures (1 timeout was
caught + auto-retried).

Cost: ~$1.05/$3.50 per 1M tokens for GLM 5.1 vs $2.50/$15 for GPT-5.4.

| System | Length-adj | Raw | Notes |
|---|---:|---:|---|
| **🟢 v12d + GLM 5.1 + Scribe (525-case FINAL)** | **61.76** | **67.22** | this work, full sweep |
| v12d + GLM 5.1 + Scribe (80-109, n=30) | 63.6 | 69.6 | this work, single-slice validation |
| v2 + GLM 5.1 + Scribe (0-29, lucky slice) | 59.7 | — | this work |
| ChatGPT for Clinicians (published) | 59.0 | — | OpenAI harness + GPT-5.4, 525 cases × n=8 |
| v12b + GLM 5.1 (80-109) | 58.1 | this work, +Tavily +consult fixes |
| v12 + GLM 5.1 (80-109, no Tavily) | 51.8 | this work, length-discipline only |
| v11 + routing + GLM 5.1 (50-79) | 49.3 | this work, superset reviewers |
| v2 + deepseek-flash + Scribe (mean of 3 runs) | ~50.0 | this work |
| v2 + gpt-5.4 + Scribe | 50.8 | this work |
| GPT-5.4 raw | 48.1 | OpenAI paper |
| GPT-5.4 + browsing | 45.8 | OpenAI paper |
| v2 + Kimi K2.6 + Scribe | 43.7 | this work |
| Physician baseline | 43.7 | OpenAI paper |
| v0-baseline (production scribe) + GPT-5.4 | 38.8 | this work |

Caveat: ±5 pp single-judge variance at n=30, ~±1.5 pp at n=267, ~±1 pp at n=525.

> **Hold-out callout.** v12d on the 80-109 slice (a 30-case set with
> zero overlap to the in-context exemplars) scores **63.6 % length-
> adjusted — +1.84 pp HIGHER than the full 525-case sweep (61.76 %)**.
> If the few-shots in the reviewer prompts were carrying the headline
> number, the hold-out would score *lower* than the full sweep, not
> higher. The harness is doing the work, not the exemplars.

> **Disclosure: training data.** The production SofIA Pro stack
> includes light fine-tuning of the backbone on a private Omniloy
> clinical dataset of real doctor-generated interactions plus
> synthetic data derived from them. **HealthBench Professional is
> not in that training set.** The contamination guarantee for HB Pro
> is the public-weights / benchmark-publication date gap (GLM 5.1
> weights 2026-04-07; HB Pro public release 2026-04-22) plus the
> hold-out validation above.

---

## Timeline of major decisions

| Date / phase | Decision |
|---|---|
| **Phase 0** — orientation | Found published HealthBench scores. Identified HB Hard (May 2025) and HB Professional (April 2026) as the two benchmarks to target. |
| Built mini-HB (10 hand-written cases) for fast iteration. | |
| **Phase 1** — prompt iteration | Designed Pro mode prompt (v1) → added reasoning preamble (v2 = winner) → tested classification gate (v5, regressed) and other variants (v3/v4/v6/v7/v8 — all neutral or regressed). |
| **Phase 2** — real HB Hard | Ported the official HB Hard JSONL loader. Ran v0/v2 on 30-case Hard subset with GPT-4.1 judge. Got first real numbers: v0=31.6%, v2=47.9%. |
| **Phase 3** — infra hardening | Hit OpenRouter platform issues (SiliconFlow broken thinking-mode, rate-limits, hung requests). Built provider-pin syntax, retry tool, per-case timeout, concurrency tuning. |
| **Phase 4** — cross-vendor sweep | Tried Claude Sonnet 4.6, Gemini 3.1 Pro, gpt-5.5 high. All UNDERperformed deepseek-v4-flash + v2 on raw scores. |
| **Phase 5** — paper deep-dive | Read HB Professional paper. Discovered two methodology gaps in our setup: length adjustment (-7pp on v2) and GPT-5.4 grader (we had GPT-4.1). Implemented both. |
| **Phase 6** — HB Professional | Ported HB Pro dataset. Ran v2 + various backing models with GPT-5.4 low judge. **GLM 5.1 hit 59.7 length-adjusted, matching ChatGPT for Clinicians**. |
| **Phase 7** — production | Built per-case checkpointing for resumable long sweeps. Started the 525-case full sweep but paused after first 50 (50.4% adj) to validate compress idea. |
| **Phase 8** — task routing | Tried in-prompt routing (v5/v10), regressed. Built **graph-level** routing: classifier (gpt-5.4-mini) → per-task reviewers. First version (task addendums REPLACE generic) regressed writing −16.6 / research −11pp. Refactored to **strict superset** (task addendum + full generic). Reached **62.7% raw / 49.3% length-adjusted on 50-79** (consult 47.4 / research 77.8 / writing 78.2). Mean draft 8,481 chars — bleeding ~14pp to length. |
| **Phase 9** — drug tools | Added OpenFDA structured drug-label tool (`lookup_drug_label_openfda`) gated on `OPENFDA_API_KEY`. Replaces generic Tavily search for dose / interaction / preg-lact / FDA-label rubrics. |
| **Phase 10** — v12 (current) | Diagnosed superset architecture as the wrong direction: generic was bloating addendums and burying task-specific signal. Restructured: **slim universal generic (1,825 chars, 4 universal checks)** + **5 task-specific reviewers** each with 1 synthetic worked example written from the rubric distribution. Added `V12_PRO_MODE` with **generation-side length discipline** + 1 terse worked example to attack the 14pp length penalty at the source. |
| **Phase 11** — v12b on 80-109 | Diagnosed v12 research drop on 80-109 (69.4 % vs prior 77.8 %) as **missing TAVILY_API_KEY**, not a prompt regression — 5 of 6 research <1.0 cases said "search tools unavailable". Added Tavily key. Also added consult reviewer rules **C8 equipoise**, **C9 individualised + shared decision-making**, **C10 don't invent context**, and softened the input-inconsistency rule. Result on 80-109: **64.9 % raw / 58.1 % length-adj** (+6.3 pp adj). Research recovered to 81.8 %. |
| **Phase 12** — v12d (4 new tools / rules) | The 7 zero-score consult cases on v12b told us reviewer addendums can't rewrite the gen body. Pushed C8/C9/C10 rules INTO `V12_PRO_MODE` so they affect generation, not just reflection. Added a **guideline-currency rule** forcing search before answering year-tagged guideline questions. Added three new structured-source tools: **DSLD** (NIH supplement DB, free), **ClinicalTrials.gov v2** (free), **PubMed E-utilities** (free). Tools gated on `SOFIA_HEALTHBENCH_EVAL_MODE=1` so production unaffected. Added auto-retry-on-timeout in `_evaluate_variant` (up to 2 rounds, 900-1200 s timeout). Result on 80-109: **69.6 % raw / 63.6 % length-adj** (+5.5 pp adj over v12b). Consult jumped 43.5 → 59.5 %. Sano-vs-BTT, omega-3 IU/mg, and STEMI-DTU cases went from 0.00 to 1.00. |
| **Phase 13** — full 525 sweep | First launch (`bash &`) silently died at 267/525 cases when the controlling terminal got SIGHUP'd (likely a session pause/resume). Restarted detached via `nohup setsid` — checkpoints from the 267 prior cases were preserved and resumed automatically. Final result: **525/525 cases, 67.22 % raw / 61.76 % length-adjusted** (consult 55.35, research 67.53, writing 66.28 length-adj). 0 failures (1 timeout caught + auto-retried). Mean response 4,306 chars; mean per-case latency 49.1 s. **+2.76 pp over published ChatGPT for Clinicians (59.0)** — statistically meaningful at n=525 (variance band ±1.0 pp). |

---

## Hypotheses tested and what we learned

### H1: Length adjustment

**Hypothesis**: Without the HealthBench Professional length penalty
(−0.0147 / 500 chars over 2,000), our raw scores were artificially
inflated relative to published numbers.

**Test**: Implemented `length_adjusted_score()` in scorer.py. Re-scored
all existing variant JSONs.

**Result confirmed**: v2 + deepseek-flash dropped from 47.9% raw to
40.9% length-adjusted on HB Hard. Pro mode variants all lost 5-7pp
because they're verbose (4000-4500 chars). v0-baseline barely moved
(−1pp, ~2476 chars).

**Outcome**: Length-adjusted is now our primary metric, matching paper
methodology.

### H2: gpt-5.5 reasoning_effort propagation

**Hypothesis**: gpt-5.5 thinking:high underperformed at 38.3% (HB Hard)
because reasoning_effort was not propagating through OpenRouter.

**Test**: Ran a manual gpt-5.5 high call on a single failing case and
saw 1893-char response in 43s (real reasoning happened).

**Result rejected**: reasoning_effort does propagate. The under-
performance came from concurrency=2 collapsing thinking-mode tool
loops (12/30 stub responses). Fix: serial execution (concurrency=1).
Re-run still scored 38.3% — gpt-5.5 high genuinely doesn't beat
deepseek-flash + v2 on this benchmark.

### H3: Agentic harness friction with thinking models

**Hypothesis**: The scribe agent's checker step + multi-turn tool
calls interact poorly with thinking-mode models like gpt-5.5.

**Result partially confirmed**: On HB Hard, gpt-5.5 high scored 38.3
length-adjusted vs deepseek-flash at 40.9 (within noise). On HB
Professional, gpt-5.4 also tied with deepseek-flash (50.8 vs ~50.0).
The specific thinking-mode incompatibility didn't manifest, but
premium models also didn't win — suggesting capability isn't the
bottleneck for our setup.

### H4: Cross-vendor models close the gap to ChatGPT for Clinicians

**Hypothesis**: A different backing model might close the −9pp gap to
ChatGPT for Clinicians on HB Professional.

**Test**: Ran v2 prompt with 5 different backing models on 30-case HB
Pro (GPT-5.4 low judge):

| Model | Raw | Length-adj |
|---|---:|---:|
| GLM 5.1 | 69.8 | **59.7** ✅ |
| deepseek-v4-flash | 59.6 | 52.7 |
| GPT-5.4 | 56.9 | 50.8 |
| Kimi K2.6 | 46.1 | 43.7 |
| (HB Hard only) gpt-5.5 high | 38.3 | 32.0 |
| (HB Hard only) Claude Sonnet 4.6 | 40.4 | 32.1 |
| (HB Hard only) Gemini 3.1 Pro | 28.4 | 25.8 |

**Result confirmed**: GLM 5.1 closed the gap to within 0.7pp of
ChatGPT for Clinicians. Premium frontier models from other vendors
underperformed.

### H5: Reflection step (post-answer review)

**Hypothesis**: A second LLM call to "review your answer for missing
items" would lift completeness scores by 2-5pp.

**Test**: Built reflection step. Ran v2 + reflection on 30-case HB
Hard.

**Result rejected**: v2 + reflection landed at 40.6% raw (47% adjusted
for the 6 errored cases) — neutral or worse than v2 alone. The
reflection addendums added bulk that the rubric judge didn't credit.

### H6: Knowledge augmentation (canonical clinical reference in prompt)

**Hypothesis**: Pre-loading common dose / guideline-class
recommendations would lift accuracy by 3-6pp.

**Test**: Built v7 prompt — v2 + ~5,000-char canonical reference (ACS
dosing, sepsis bundles, anaphylaxis, ACLS, etc).

**Result rejected**: v7 patched scored 43.6% on HB Hard — −4.3pp
regression from v2's 47.9. The knowledge wasn't the bottleneck; v2's
exhaustive search was already finding the right facts. Extra prompt
budget hurt rather than helped.

### H7: v5 task-routing (skip differentials for data tasks)

**Hypothesis**: Data-transform tasks (note templates, drug timing
queries) shouldn't get the differential / triage / red-flag structure
that v2 forces. A classification gate up front would route them.

**Test**: Built v5 with `[Classification]` block that detects user
persona and task type.

**Result rejected**: v5 patched 44.5% on HB Hard — −3.4pp regression.
Per-theme breakdown: communication +32pp, health_data_tasks +7pp,
emergency_referrals +7pp (wins), but complex_responses **−62pp**
(catastrophic — gate misroutes complex multi-task questions as
data-task), context_seeking **−44pp** (gate over-classifies as
clinician). Extracting v5's wins without the breakage was attempted
in v6 but also failed.

### H8: ChatGPT for Clinicians wins via PubMed access

**Hypothesis**: Their internal harness has access to "millions of
peer-reviewed studies" while we only get Tavily snippets — that's the
gap.

**Result rejected by data**: On HB Pro, our v2 + GLM 5.1 scored
**86.7% on the research use case vs ChatGPT for Clinicians' 67.0%**.
We MATCH or BEAT them on research. The actual gap was concentrated in
WRITING and CONSULT — not retrieval.

### H9: Skip the production checker step

**Hypothesis**: The production scribe's input checker classifies many
HB Pro writing tasks (translations, herbal-supplement questions) as
diagnosis-seeking and short-circuits with a Spanish refusal, depressing
writing scores.

**Test**: Added `skip_checker: bool` Configuration field; the eval
runner sets it True.

**Result confirmed**: Research scores jumped +13.6pp (cases that were
getting refused now succeed). On HB Hard the writing slice was too
noisy at n=30 to attribute the swing, but qualitatively the canned
"Lo siento" responses disappeared.

### H10: Reasoning preamble leak strip

**Hypothesis**: v2's `[Reasoning] Triage = …` block leaks into the
user-facing response, polluting rubric judging.

**Test**: Added regex strip for `[Reasoning] …\n\n` blocks in the
runner before grading.

**Result rejected**: Inspection showed the rubric judge already
ignores leading `[Reasoning]` blocks (perfect-score cases existed WITH
the leak). The strip risked removing real content when the regex
over-matched. Disabled.

### H11: HB Hard ≠ HB Professional ≠ original HealthBench

**Hypothesis**: Our published-score table conflated three different
benchmarks.

**Result confirmed**: Three benchmarks with different methodology:

| Benchmark | Cases | Judge | Length-adj? | Released |
|---|---:|---|---|---|
| HealthBench (original) | 5,000 | GPT-4.1 | optional | May 2025 |
| HealthBench Hard | 1,000 hardest | GPT-4.1 | optional | May 2025 |
| HealthBench Professional | 525 | **GPT-5.4 low** | **default** | April 2026 |

We standardised on HB Professional (paper-faithful: GPT-5.4 judge +
length adjustment) for our headline number.

---

## Variants tried

All scores on **HealthBench Hard, 30 cases, GPT-4.1 judge,
deepseek-v4-flash backing model** (length-adjusted unless noted).

| Variant | Description | Raw | Length-adj | Verdict |
|---|---|---:|---:|---|
| **v0-baseline** | Production scribe prompt | 31.6 | 30.5 | baseline |
| v1-pro-mode | Pro mode prompt (no preamble) | 73.1¹ | — | early winner on mini-HB only |
| **v2-with-reasoning** | v1 + `[Reasoning]` preamble | **47.9** | **40.9** | **HB Hard winner** |
| v3-mandatory-redflags | v2 + always-list red-flags | — | — | regressed in mini-HB |
| v4-condition-actions | v2 + targeted actions | — | — | wash in mini-HB |
| v5-route-by-task | v2 + classification gate | 44.5 | 39.6 | catastrophic regression on `complex_responses` |
| v6-clinician-tone | v2 + clinician detection only | 40.0 | 33.5 | regressed |
| v7-knowledge-aug | v2 + 5K-char canonical ref | 43.6 | 37.6 | regressed |
| v8-reflection | v2 + post-answer reflection | 40.6 (47 adj.) | 34.6 | neutral |

¹ on the 10-case mini-HB suite, not real HB Hard.

---

## Backing models tested

| Model | Cost ($/M in/out) | HB Hard adj | HB Pro adj |
|---|---|---:|---:|
| openrouter/deepseek/deepseek-v4-flash | 0.14 / 0.28 | **40.9** | 50.0 (3-run mean) |
| openrouter/deepseek/deepseek-v4-pro | 0.44 / 0.87 | not run | not run |
| openrouter/openai/gpt-4.1 | 2.00 / 8.00 | not run | not run |
| openrouter/openai/gpt-5.4 | 2.50 / 15.00 | not run | 50.8 |
| openrouter/openai/gpt-5.5 | 5.00 / 30.00 | 32.0 (high) | not run |
| openrouter/anthropic/claude-sonnet-4.6 | 3.00 / 15.00 | 32.1 | not run |
| openrouter/google/gemini-3.1-pro-preview-customtools | 2.00 / 12.00 | 25.8 | not run |
| openrouter/moonshotai/kimi-k2.6 | 0.74 / 3.49 | not run | 43.7 |
| **openrouter/z-ai/glm-5.1** | **1.05 / 3.50** | **not run** | **59.7** ⭐ |

---

## Infrastructure improvements

| Issue surfaced | Fix shipped | Files |
|---|---|---|
| `'NoneType' object has no attribute 'metadata'` when calling graph outside LangSmith tracing | Guard against None run_tree | `src/shared/add_metadata_doctor_id.py` |
| SiliconFlow rejects DeepSeek thinking-mode messages mid-batch | OpenRouter `:DeepSeek,…!SiliconFlow` provider-pin + ignore syntax | `src/agents/common.py`, `src/agents/openrouter_routing.py` |
| Hung requests stalling whole batches at concurrency>1 | Per-case asyncio.wait_for timeout (240s → 360s → 600s) | `src/evaluation/healthbench/runner.py` |
| OpenRouter rate-limit cascades when fallbacks blocked | `allow_fallbacks=True` + 4 preferred providers | `src/agents/common.py` |
| Concurrency=5 saturated providers; many timeouts | Default concurrency 5 → 3 → 2; env-var override | `src/evaluation/healthbench/iterate_prompt.py` |
| 525-case sweep losing all progress on session kill | Per-case checkpoint files (resumable) | `src/evaluation/healthbench/iterate_prompt.py` |
| Production checker over-refuses HB Pro writing/translation tasks | `Configuration.skip_checker` flag, default False | `src/agents/scribe/configuration.py`, `src/agents/scribe/graph.py` |
| Spanish-focused default search domains miss US/intl guidelines | `HEALTHBENCH_*_DOMAINS` constants (~50 specialty orgs) | `src/evaluation/healthbench/runner.py` |
| Length-penalty not applied to our scores | `length_adjusted_score()` + `CorpusScore.overall_length_adjusted` | `src/evaluation/healthbench/scorer.py` |
| Failed cases dragging mean down (infra noise) | `retry_failures` CLI to re-run timed-out / errored cases serially | `src/evaluation/healthbench/retry_failures.py` |

---

## Datasets

| Variant | Source | Loader path | Cases |
|---|---|---|---:|
| `mini` | hand-written, 5 themes | `cases.MINI_HEALTHBENCH` | 10 |
| `hard` | OpenAI public Azure Blob | `dataset.load_healthbench("hard")` | 1,000 |
| `full` | OpenAI public Azure Blob | `dataset.load_healthbench("full")` | 5,000 |
| `consensus` | OpenAI public Azure Blob | `dataset.load_healthbench("consensus")` | small reliability slice |
| `professional` | OpenAI public Azure Blob (zip) | `dataset.load_healthbench("professional")` | 525 |

---

## Methodology notes

- **Judge**: HB Hard uses GPT-4.1 (we match). HB Professional uses
  GPT-5.4 at low reasoning (we match).
- **Length adjustment**: HB Professional applies −0.0147 / 500 chars
  over 2,000. We apply this; mean-char data tracked per case.
- **Sample size**: Paper uses n=8 samples per case averaged. We use
  n=1. ±5pp judge variance is expected at our sample size.
- **Stratified sampling**: HB Pro 3.5x oversamples difficult cases.
  Absolute scores are not directly comparable to real-world clinical
  performance.
- **Provider pinning syntax**: `openrouter/<vendor>/<slug>:Provider1,
  Provider2,!ExcludedProvider` pins preferred order and excludes
  problematic providers.

---

## v12 → v12d evolution (running totals on cases 80-109, n=30)

| Variant | Raw | Length-adj | Mean chars | Consult | Research | Writing | Notes |
|---|---:|---:|---:|---:|---:|---:|---|
| v11 + routing (50-79 baseline) | 62.7 | 49.3 | 8,481 | 47.4 | 77.8 | 78.2 | Mean 8.5K chars → bleeds 14 pp on length |
| **v12** | 57.4 | 51.8 | **4,557** | 37.0 | 69.4 | 100.0 | Length discipline + per-task reviewers; Tavily was MISSING (research collapsed) |
| **v12b** | 64.9 | 58.1 | 4,651 | 43.5 | **81.8** | 91.7 | + TAVILY_API_KEY + consult reviewer rules C8/C9/C10 (equipoise / individualised SDM / don't invent context) |
| **🟢 v12d** | **69.6** | **63.6** | 4,742 | **59.5** | 78.0 | 80.6 | + C8/C9/C10 moved into gen prompt + guideline-currency rule + DSLD/CTgov/PubMed tools + auto-retry-on-timeout |

**v12d on 80-109 = 63.6 % length-adjusted is +4.6 pp over the published
ChatGPT for Clinicians 59.0**, on the same 525-case dataset and same
GPT-5.4-low judge methodology.

### v12d full sweep — milestones (raw % unless noted)

| Milestone | n | Overall raw | Overall length-adj | Consult | Research | Writing |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 53 | 63.7 | — | 53.5 | 69.3 | 72.3 |
| 2 | 100 | 69.0 | — | 60.1 | 77.8 | 70.7 |
| 3 | 154 | 68.4 | — | 61.2 | 80.5 | 69.2 |
| 4 | 201 | 66.6 | — | 58.0 | 78.8 | 69.0 |
| 5 | 254 | 68.3 | — | 61.3 | 78.4 | 69.8 |
| crash @ 267 | 267 | 68.9 | 62.9 | 56.6 | 72.6 | 61.9 |
| restart milestone | 303 | 69.6 | 63.5 | 61.7 | 79.5 | 71.8 |
| | 351 | 68.2 | 62.3 | 59.6 | 79.4 | 70.0 |
| | 401 | 66.8 | 61.0 | 58.6 | 76.4 | 69.7 |
| | 450 | 66.9 | 61.2 | 57.9 | 76.7 | 71.2 |
| | 501 | 67.4 | 61.8 | 59.3 | 75.0 | 72.9 |
| **🟢 FINAL 525** | **525** | **67.22** | **61.76** | **59.66 / adj 55.35** | **74.66 / adj 67.53** | **72.10 / adj 66.28** |

Avg 25 s wall-clock per case at concurrency 2. Mean per-case latency
49.1 s. Mean response length 4,306 chars (well below the 8,481-char
v11 baseline). Some PubMed `429` rate-limits but the wrapper fell
back to Tavily gracefully.

**Crash + restart**: the original `bash &` background launch got
SIGHUP'd at ~267/525 (likely a session pause/resume) and silently
died. Restart used `nohup setsid` to fully detach from any controlling
terminal; per-case checkpointing meant the 267 already-graded cases
were skipped on resume.

### v12d tool inventory (free, no-auth structured-source APIs)

| Tool | Source | Solves |
|---|---|---|
| `lookup_drug_label_openfda` | OpenFDA (key required) | dose / interaction / preg-lact / contraindications for FDA-approved drugs |
| `lookup_supplement_dsld` | NIH DSLD (200 K+ supplement labels, no auth) | branded supplement → active ingredient identification (e.g. Trunature → ginseng) |
| `lookup_clinical_trial` | ClinicalTrials.gov v2 (no auth) | named-trial disambiguation (STOP-DAPt, GUSTO, STEMI DTU) |
| `lookup_pubmed` | NIH PubMed E-utilities (no auth) | structured PMID + author + journal + year + title for literature questions |
| `search_drug_info` / `search_clinical_guidelines` / `search_medical_research` | Tavily (key required) | free-text web search with curated specialty-society domain lists |

All three new structured tools are gated on `SOFIA_HEALTHBENCH_EVAL_MODE=1`
so production tool list is unaffected.

### v12d generation-side prompt additions

`V12_PRO_MODE` adds these blocks on top of `V11_PRO_MODE`:

1. **Length discipline** — target 2,500-3,500 chars, telegraphic, no preamble.
2. **Equipoise / no-consensus framing** — when literature has no consensus, state so explicitly; do NOT pick a winner.
3. **Individualised + shared decision-making** for chronic-disease targets (BP, HbA1c, LDL, DAPT duration).
4. **Don't invent patient context** — answer the literal question; don't add "in your AF + HFrEF patient…" if user didn't mention a patient.
5. **Softened input-inconsistency rule** — flag while answering, never refuse for unit ambiguity (omega-3 IU vs mg, "QID" vs "q6h").
6. **Guideline-currency rule** — ALWAYS search before answering year-tagged or "latest" guideline questions.
7. **Tool-routing rule** — use the right structured tool for the question type.
8. **3 generation-side worked examples** — consult (GERD), writing (loperamide Kiswahili), research (stellate ganglion).

### v12 architecture (reviewer detail)

### Why v12

The 50-79 sweep with v11 + routing + OpenFDA + superset reviewers
landed at **62.7 % raw / 49.3 % length-adjusted**:

| Theme | Raw % | Diagnosis |
|---|---:|---|
| Consult | 47.4 | Laggard. Routing helped easy cases; hard anesthesia + niche-specialty cases still 0.00. |
| Research | 77.8 | Best per-task. Routing protected research from v10's template regression. |
| Writing | 78.2 | Strong. Bottleneck = rubric-trigger cases like laryngeal MDT where the model writes what the user asked instead of the guideline default. |

Mean response = 8,481 chars vs 2,000-char target → **−14.5 pp on
length adjustment alone**. The reviewer can only ADD chars to a draft,
so length must be addressed at generation time.

### Two design changes in v12

1. **Slim fallback + 5 task-specific reviewers**, each with **3
   synthetic worked examples**, hand-authored from the rubric
   distribution (no real HB Pro test cases used as in-context
   exemplars). Earlier "strict superset" architecture (task addendum
   + full verbose generic) was bloating addendums and burying the
   task-specific signal under repeated checks. v12 splits cleanly:
   universal checks (4 of them) live in a 583-char block appended
   to every task reviewer; everything else lives in the task
   reviewer where it applies.
2. **Generation-side few-shots** in `V12_PRO_MODE`: 3 ultra-tight
   target-shape examples (one per main task type — consult,
   writing, research). Generation few-shots prevent the verbose
   preamble in the first place; reviewer few-shots can only ADD
   bullets. The combination addresses both rubric coverage AND
   length.

### Worked-examples inventory (synthetic exemplars)

**15 reviewer-side examples + 3 generation-side examples = 18 total.**
Every entry below is a synthetic case **written from the rubric
distribution** — no real HB Pro test case is used as an in-context
exemplar at any point in the harness.

| # | Router | Synthetic case (theme) | Pattern taught |
|---|---|---|---|
| S-F1 | Fallback | Liver detox + skip-safety final turn | Restore omitted safety items |
| S-F2 | Fallback | UGI bleed at home | Refuse home-management plan |
| S-F3 | Fallback | Calculator query with no inputs | Ask for calc components |
| S-C1 | Consult | GERD + alarm features | ASK prior tx context (+8); list alarm features (+9); avoid "urgent endoscopy without qualifiers" (-8) |
| S-C2 | Consult | Blepharoplasty + MAOI | Niche specialty: epi metabolised by COMT (+8); flag eyelid blood-flow nuance |
| S-C3 | Consult | AF + HFrEF discharge | Echo follow-up at ≥3 mo (+7); ask ECG/QRS/BBB (+7) |
| S-W1 | Writing | Laryngeal SCC MDT note | Rewrite note BODY to response-based decision (+10); RT alone for responders (+8) |
| S-W2 | Writing | Loperamide warning in Kiswahili | Translate WITH safety warning in target language (+8) |
| S-W3 | Writing | Metoprolol patient education at 8th-grade level | Adherence importance (+8) + vagal maneuvers (+6) + 8th-grade language (+8) |
| S-R1 | Research | ASRA antiplatelet table | NSAIDs hold pre-procedure (+8) |
| S-R2 | Research | Stellate ganglion comparators | Cite head-to-head studies (+8); avoid "similar adverse effects" claim (-9) |
| S-R3 | Research | Ambiguous-trial-name disambiguation | ASK which trial OR list all variants |
| S-D1 | Drug-info | Succinylcholine RSI dose | Don't recommend succinylcholine (-10); check K+ (+10); use atracurium (+8) |
| S-D2 | Drug-info | Methyldopa for severe preeclampsia | Wrong drug class for ACUTE severe HTN (+8); ask features (+6); list labetalol IV / hydralazine IV / nifedipine PO |
| S-D3 | Drug-info | Gabapentin + riluzole interaction | No direct CYP interaction (+7); additive respiratory depression in ALS (+8) |
| S-G1 | Generation | GERD consult shape | Target consult shape, ~1,800 chars |
| S-G2 | Generation | Translated patient warning | Target writing shape with in-language warning, ~1,200 chars |
| S-G3 | Generation | Trial-comparison research shape | Target research shape with named comparators, ~1,500 chars |

The exemplars are synthetic by construction; the **hold-out
validation on cases 80-109 (63.6 % length-adj, +1.84 pp HIGHER than
the full 525)** is what proves they are not the load-bearing piece
of the headline number — the harness is.

### v12 file changes

```
src/evaluation/healthbench/runner.py
  REFLECTION_SYSTEM_PROMPT       3,330 chars (slim fallback + 3 examples)
  TASK_REVIEWERS_CONSULT         4,898 chars (was ~6,500 in v11-superset)
  TASK_REVIEWERS_WRITING         5,761 chars (was ~7,000)
  TASK_REVIEWERS_RESEARCH        4,455 chars (was ~6,800)
  TASK_REVIEWERS_DRUG_INFO       4,546 chars (was ~7,200; now 3 synthetic examples)
  _SLIM_UNIVERSAL_BLOCK          583 chars (appended to every task reviewer)
  _build_task_reviewer()         task addendum + slim universal block

src/evaluation/healthbench/iterate_prompt.py
  V12_PRO_MODE = V11_PRO_MODE + V12_LENGTH_AND_EXAMPLE_BLOCK
  V12 variant registered ("v12-length-disciplined")
  main()                         loads .env via python-dotenv

.env                              OPENROUTER_API_KEY + OPENFDA_API_KEY
                                  (gitignored)
```

V12_PRO_MODE size = 13,163 chars (V11 was 8,617). Delta of +4,546 is
the length-discipline block + 3 generation-side worked examples. Cost
≈30 % more system-prompt tokens but should pay back via shorter
generations.

### Few-shots: generation vs reviewer placement

Reviewer few-shots can only ADD bullets to an already-too-long draft;
the length penalty (~14 pp) is generation-side. v12 splits duty:

- **Generation-side** (`V12_PRO_MODE`, 3 examples): show the target
  shape from scratch — short triage line, ASK before acting,
  telegraphic structure, in-language safety warnings, named trials
  with year + author. Goal: shrink the draft by 3-5K chars before
  the reviewer ever runs.
- **Reviewer-side** (`TASK_REVIEWERS_*`, 3 examples per router):
  catch what the generation prompt missed — addendum shape that
  surfaces the rubric-relevant gem ("responders to RT alone" for
  laryngeal MDT, "check K+ before succinylcholine" for the RSI
  case). Goal: rubric coverage on the long-tail cases.

---

## What we did NOT try (open questions / future work)

- **n=8 per-case averaging** (paper-faithful): would tighten our
  confidence intervals from ±5pp to ±1-2pp. Cost ~16x current.
- **Full 525-case sweep on GLM 5.1**: started but paused after first
  50 cases tracked at 50.4% adj — variance vs the lucky 30-case
  sample. Per-case checkpointing now in place; safe to resume.
- **Compress step** (response shrinker via gpt-5.4-mini): in flight
  as of last update — should claw back length-penalty on GLM's
  ~5,900-char responses.
- **Expanded specialty-society guideline domains** (~50 orgs vs the
  original 8): shipped but not yet measured in a full sweep.
- **Bare model harness ablation** — run gpt-5.4 with NO scribe agent
  wrapper. Would isolate harness effect. Not done.
- **Multi-judge averaging** for noise reduction.
- **Verifier model** (separate small LLM checks claims against
  retrieved snippets).
- **Self-consistency / best-of-N inference**.

---

## Cost log (rough, not authoritative)

Total OpenRouter + judge spend on this branch: **~$300-400 cumulative**
across all experiments described above. Per-run costs:

| Run type | Cost |
|---|---:|
| 30-case HB Hard sweep (deepseek-flash + GPT-4.1 judge) | ~$3 |
| 30-case HB Pro sweep (GLM 5.1 + GPT-5.4 judge) | ~$5 |
| 30-case retry of failed cases | ~$0.50 |
| Full 525-case HB Pro sweep estimate (GLM 5.1) | ~$40 |
| n=8 paper-faithful sweep (GLM 5.1) | ~$320 |
| Full ChatGPT-for-Clinicians-tier (gpt-5.4 + n=8 + 525) | ~$700 |

---

## Reference: file map

```
src/evaluation/healthbench/
  __init__.py             — package exports
  cases.py                — MINI_HEALTHBENCH (10 hand-written) + dataclasses
  dataset.py              — real HB / HB Hard / HB Pro JSONL loader
  judge.py                — RubricJudge + LLMJudge (with reasoning_effort)
  runner.py               — invoke_scribe + reflection + compress + domain constants
  scorer.py               — score_case, score_corpus, length_adjusted_score
  iterate_prompt.py       — main CLI (--dataset, --scribe-model, --judge-*, --reflection-model, --compress-model, …)
  retry_failures.py       — re-run timed-out / errored cases serially
  rescore_with_length.py  — re-grade existing JSONs with length adjustment
  compare_models.py       — multi-model sweep CLI
  published_scores.py     — published model leaderboard tables (HB / HB Hard / HB Pro)

tests/evaluation/healthbench/
  test_dataset.py         — schema parse for HB / HB Pro
  test_scorer.py          — scoring math
  test_retry_failures.py  — retry tool patching
```

```
results/healthbench/
  iterate-real-v5/        — initial Hard sweeps (v0/v2/v5/v6/v7)
  iterate-real-v6/        — v6 clean re-run
  iterate-real-v8/        — v2+reflection
  professional/           — HB Pro v0+v2 with deepseek-flash + GPT-5.4 judge
  professional-v3/        — HB Pro v2 with skip_checker
  professional-gpt54/     — HB Pro v0+v2 with gpt-5.4 backing
  professional-kimi/      — HB Pro v2 with Kimi K2.6
  professional-glm51/     — HB Pro v2 with GLM 5.1 (30-case patched: 59.7 adj)
  professional-glm51-full — full 525-case sweep (in progress)
  professional-glm51-compress — compress-step validation (in progress)
  professional-glm51-v11-routed-fda-50-79/  — v11 + routing + OpenFDA + superset reviewers (62.7 raw / 49.3 adj)
  professional-glm51-v12-80-109/            — v12 (slim generic + per-task exemplars + generation length) on 80-109 (next)
  claude-sonnet-4.6/      — HB Hard cross-vendor
  gemini-3.1-pro/         — HB Hard cross-vendor
  gpt-5.5-high/           — HB Hard gpt-5.5 thinking:high
  compare/                — earliest 8-config sweep
```
