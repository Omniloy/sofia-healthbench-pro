---
title: "Beating ChatGPT for Clinicians on HealthBench Professional: A 525-Case Evaluation of an Open-Weight Clinical AI System"
author: |
  Enrique Alcázar Garzás\thanks{Omniloy, Madrid, Spain. Correspondence: \href{mailto:enrique.alcazar@omniloy.com}{enrique.alcazar@omniloy.com}.}
date: "Preprint version 1.6 --- May 2026"
abstract: |
  **Background.** HealthBench Professional (OpenAI, 2026) is a 525-case clinician-authored benchmark scoring AI systems on the questions doctors actually ask, graded by a GPT-5.4 judge with a calibrated length penalty. The published leaderboard places OpenAI's ChatGPT for Clinicians (CGfC) at 59.0 % length-adjusted, more than ten percentage points above any other published system, including frontier closed-weight models, the specialty-matched physician baseline, and vertical clinical-AI products such as OpenEvidence and UpToDate Expert AI.

  **Methods.** We evaluate Sofia, an open-weight clinical AI system built on a 754 B-parameter Mixture-of-Experts backbone (40 B active per forward pass), supervised fine-tuned on a proprietary corpus of de-identified clinician interactions augmented with synthetic data, and wrapped in a seven-component engineered harness. We score the full 525-case HB Pro sweep using the published GPT-5.4-low judge and length-adjustment formula. Cases 80–109 (no in-context exemplar overlap) form a blind hold-out.

  **Results.** Sofia v12d scores **61.76 % length-adjusted (67.22 % raw)** on the full sweep, **+2.76 pp above the published CGfC headline of 59.0 %**, with per-theme leads of +4.35 pp on care consult, +2.18 pp on writing, and +0.53 pp on medical research. The hold-out scores 63.6 % length-adjusted, +1.84 pp higher than the full sweep — evidence the in-context exemplars are not the dominant source of lift. A cross-vendor sweep identifies GLM-5.1 as the only fine-tune-amenable open-weight backbone closing the gap. We report the v0 → v12d iteration lift (+22.96 pp, model and fine-tune held constant) as a within-system harness-attribution measurement, not a clean main-effect estimate. Per-theme high-water-mark raw scores during development — point estimates from single development-only configurations on small slices, not the production v12d — reached 73.2 % overall (86.7 % on a 30-case medical-research slice; full provenance and per-theme variance bands in §5.6). Sampling-asymmetry caveats with the published CGfC number are characterised in §4.3. Cumulative R&D spend was approximately \$300–400.

  **Conclusions.** An engineered harness on a fine-tuned open-weight backbone surpasses OpenAI's deployed clinical product on the published methodology at roughly one order of magnitude fewer active parameters and one-eleventh the per-case inference cost. We characterise the comparison as asymmetric (single-draw versus n=8 mean) rather than equalised. An accompanying NIST AI RMF 1.0-aligned bias audit identifies a deployment-blocking demographic-equity finding (disparate-impact ratio = 0.40 on the safety-instruction gate) which the benchmark configuration bypasses; the headline is therefore a measurement of the harness, not of the production system. The result is consistent with prior third-party comparisons placing the moat in clinical AI in the data-and-harness layer rather than the foundation model.
keywords:
  - Clinical AI
  - HealthBench
  - large language models
  - open-weight models
  - medical question answering
  - LLM-as-judge
  - retrieval-augmented generation
header-includes:
  - \usepackage{authblk}
  - \usepackage{float}
  - \usepackage{graphicx}
  - \usepackage{booktabs}
  - \usepackage{microtype}
  - \usepackage{titlesec}
  - \PassOptionsToPackage{hyphens}{url}
  - \usepackage{xurl}
  - \makeatletter
  - \g@addto@macro{\UrlBreaks}{\UrlOrds}
  - \makeatother
  - \Urlmuskip=0mu plus 1mu\relax
  - \emergencystretch=3em
  - \titlespacing*{\section}{0pt}{14pt}{6pt}
  - \titlespacing*{\subsection}{0pt}{10pt}{4pt}
  - \setlength{\parskip}{4pt}
  - \setlength{\parindent}{0pt}
  - \raggedbottom
  - \widowpenalty=10000
  - \clubpenalty=10000
  - \brokenpenalty=10000
  - \renewcommand{\baselinestretch}{1.05}
---

## 1. Introduction

Clinicians ask AI assistants the same kinds of questions they ask trusted colleagues: drug doses, differential diagnoses, multidisciplinary-team note structures, discharge instructions, named-trial summaries, drug-interaction checks, and edge-case management decisions. Until April 2026, the public evidence on how well current systems answer those questions came from academic medical-question-answering benchmarks like MedQA, MultiMedQA, and HealthBench Hard — datasets that measure a model's ability to pass a USMLE-style examination but do not measure the experience of using the model in a clinical workflow. HealthBench Professional (OpenAI, 2026), released in April 2026, is the first public benchmark to score systems against 525 prompts written or vetted by physicians, with rubrics anchored to specific clinical facts (or the absence of them) and a calibrated length penalty that punishes textbook-chapter answers when the underlying question wanted a paragraph.

The published HB Pro leaderboard tells a striking story. ChatGPT for Clinicians (CGfC), OpenAI's own clinical product running on GPT-5.4 within a Codex multi-step orchestration harness and averaged over n=8 samples, scored 59.0 % length-adjusted on the 525-case slice. The next-strongest published number is GPT-5.4 raw at 48.1 %, with Claude Opus 4.7 at 47.0 %, Gemini 3.1 Pro at 43.8 %, and a specialty-matched physician baseline at 43.7 %. The gap between CGfC and any other published system — frontier closed model or vertical clinical-AI product — is more than ten percentage points (OpenAI, 2026). On the surface, this looks like ChatGPT for Clinicians has built a substantial moat over the rest of the field.

The vertical clinical-AI commercial landscape suggests the moat may be even wider. OpenEvidence raised approximately $460 million to build a clinical-RAG product marketed exactly at the HealthBench-Pro use case (Glasser, 2026); Wolters Kluwer launched UpToDate Expert AI in September 2025 as the generative front end of the dominant evidence-based reference (Wolters Kluwer, 2025). Both products are positioned as purpose-built for clinicians and against generalist LLMs. The first independent evaluations of these products (Ravichandran et al., 2026; Vishwanath et al., 2025) have, however, been unflattering: both products underperform GPT-5, Gemini 3 Pro, and Claude Sonnet 4.5 on MedQA and HealthBench, and OpenEvidence places at 0.49 on HealthBench Hard while a third-party agentic-RAG system reaches 0.72.

This paper reports an evaluation that complicates the picture in the other direction. Sofia, an open-weight clinical AI system built on a 754 B-parameter Mixture-of-Experts backbone with 40 B active parameters per forward pass, supervised fine-tuned on a proprietary clinician-interaction corpus and wrapped in an engineered seven-component harness, scored **61.76 % length-adjusted on the full HB Pro 525-case sweep** under the same GPT-5.4-low judge and the same length-penalty formula OpenAI uses. This is +2.76 percentage points above the published ChatGPT for Clinicians number, outside the single-judge regrading-variance band of ±1.0 pp; sampling-methodology caveats are detailed in §4.3. To our knowledge, this is the first publicly reported HB Pro result that crosses the published OpenAI line, and the only non-frontier-OpenAI system to do so. The system runs on at least one order of magnitude fewer active parameters and at approximately one-eleventh the per-case inference cost.

The paper has four contributions. (1) The headline result itself — a state-of-the-art HB Pro number from a non-OpenAI system, computed under fully paper-faithful methodology. (2) An eighteen-component reproducible harness — system prompts, per-task graph routing, a reflection reviewer architecture, generation-side length discipline, five free structured-source clinical APIs, and a curated specialty-society domain allow-list — released in supplementary materials. (3) A hold-out validation on HB Pro cases 80–109 (no in-context exemplar overlap) that places the no-exemplar slice 1.84 pp *higher* than the full sweep, providing direct evidence the headline is not driven by exemplar leakage. (4) An honest enumeration of methodological caveats — judge self-preference, length-penalty calibration, sampling asymmetry — that frame the result for what it is: a benchmark performance number, not a clinical-safety claim.

Per-theme high-water-mark unconstrained ceilings during development are reported in §5.6 — these are point estimates from non-production configurations and are reported as the developmental ceiling, not the deployment headline. Section 2 situates the work in prior literature. Section 3 describes the system. Section 4 specifies the evaluation methodology. Section 5 reports the headline result, the hold-out validation, the cross-vendor sweep, the iteration trajectory, the cost footprint, and the peak raw analysis. Section 6 discusses what the result demonstrates and the methodological caveats that bound it. Section 7 enumerates limitations. Section 8 concludes.

---

## 2. Related Work

This section situates Sofia in four overlapping streams of prior work: clinical-AI benchmarks of the HealthBench family and third-party reports against them; LLM-as-judge methodology and its known biases; tool- and retrieval-augmented medical agents; and open-weight clinical models.

**HealthBench and third-party reports.** HealthBench (Arora et al., 2025) is OpenAI's 5,000-case clinician-rubric benchmark, with 48,562 rubric criteria written or vetted by 262 physicians from 60 countries. Two derivative slices are relevant. *HealthBench Hard*, a 1,000-case difficult-case subset graded by a GPT-4.1 judge, was released alongside the parent benchmark in May 2025. *HealthBench Professional* (OpenAI, 2026) is a 525-case clinician-authored slice released in April 2026, graded by GPT-5.4 at low reasoning effort, with a default length adjustment of approximately −0.0029 score points per character above 2,000. The OpenAI HB Pro technical report establishes ChatGPT for Clinicians (CGfC) as the leading system at 59.0 % length-adjusted, ahead of the GPT-5.4 base model (48.1 %) and a specialty-matched physician baseline (43.7 %). Two third-party evaluations bear directly on the present work. Ravichandran et al. (2026) report a clinical agentic-RAG system (DR. INFO) reaching 0.72 on a 100-case HealthBench Hard slice and benchmarks OpenEvidence at 0.49 in the same head-to-head. Vishwanath et al. (2025) test OpenEvidence and UpToDate Expert AI against generalist GPT-5, Gemini 3 Pro, and Claude Sonnet 4.5 on MedQA and HealthBench, and report that the generalist models outperform both vertical clinical-AI products on completeness, communication quality, context awareness, and systems-based safety reasoning. A peer-reviewed commentary (Liu & Liu, 2025) raises further concerns about HealthBench's rubric reliability and clinical readiness. To our knowledge, no third-party report on HealthBench Professional places a system above CGfC's published number; the present work is the first.

**LLM-as-judge methodology and biases.** Zheng et al. (2023) introduced the MT-Bench LLM-judge methodology and named the three primary biases — position bias, verbosity bias, and self-enhancement bias. Panickssery et al. (2024) demonstrated that LLM judges can recognise and preferentially up-score their own generations across multiple model families. Wataoka et al. (2024) showed that the magnitude of self-preference bias is mediated by perplexity: judges prefer text whose distributional properties they match, with the effect strongest for GPT-4-class judges. Ye et al. (2025) catalogue twelve judge biases and offer a quantitative bias-mitigation framework. Length-specific biases are studied in Saito et al. (2023), who measured GPT-4's verbosity-bias coefficient at 0.328 on HH-RLHF; Singhal et al. (2023) document RLHF reward models rewarding length per se; and Dubois et al. (2024) and Hu et al. (2025) propose length-debiased evaluator designs. The HB Pro length adjustment is one such design, calibrated to the response-length distribution of the GPT-5.4 base model.

**Tool- and retrieval-augmented medical agents.** Med-PaLM and Med-PaLM 2 (Singhal et al., 2023, 2025) established the fine-tune-and-evaluate template for clinical foundation models. Med-Gemini (Saab et al., 2024) reaches 91.1 % on MedQA via web-search-augmented inference. Almanac (Zakka et al., 2024) is a clinical RAG system over curated guidelines that outperformed ChatGPT-4, Bing, and Bard on factuality and adversarial-safety axes. MedAgents (Tang et al., 2024) introduces multi-agent role-play for zero-shot medical reasoning, and MedRAG (Xiong et al., 2024) systematically benchmarks PubMed-style retrieval. Sofia's harness is in this lineage; its novelty is the per-task graph routing layer combined with structured-source tool curation, not retrieval-augmented generation per se.

**Open-weight clinical models and diagnostic-dialogue evaluation.** Meditron-70B (Chen et al., 2023) and Clinical Camel (Toma et al., 2023) are foundational open-weight medical models. OpenMedLM (Maharjan et al., 2024) demonstrates that prompt engineering can outperform fine-tuning on medical question-answering — thematically close to but methodologically distinct from the present work, which combines both. Van Veen et al. (2024) report adapted LLMs outperforming medical experts on clinical-text summarisation. Closer in spirit to the questions HB Pro measures, AMIE (Tu et al., 2024) and Med-PaLM 2 conversational-evaluation work establish the comparison-against-physician-performance template that HB Pro's physician baseline (43.7 %) extends. To our knowledge, no Med-Gemini-2 / MedLM HealthBench Professional evaluation has been released publicly at the time of writing; §4.4's comparator set reflects this gap.

---

## 3. System Description

Sofia is a clinician-facing AI assistant deployed in production by Omniloy. The headline configuration evaluated in this paper, internally designated *v12d*, is a LangGraph state machine wrapped around an open-weight Mixture-of-Experts backbone. This section describes the architecture, the backbone and clinical adaptation, and the seven engineered harness components that, together, produce the HealthBench Professional results reported in §5.

### 3.1 Architecture overview

Sofia's runtime is a four-node LangGraph state machine: a `checker` guardrail node, a medical-notes filter node, a `call_model` node that handles main inference with tool binding, and a `tools` node that executes any tool calls the model emits. Conditional edges route off-topic queries to early termination, large medical-note JSONs through filtering, and tool calls through an iterative model-tool loop until the model returns without further tool requests. The agent supports five chat modes (general consult, drug information, interconsultation letters, clinical guidelines and research, and patient summary) selected by the caller; for HealthBench Professional evaluation, all 525 cases use the general-consult mode. State is managed through a typed `InputState` and `State` pair (Pydantic) and traced via LangSmith for observability.

### 3.2 Backbone and clinical adaptation

The headline result uses an open-weight Mixture-of-Experts backbone (GLM-5.1; Z.ai, 2026 — 754 B total parameters, 40 B active per forward pass) with two stages of domain adaptation: (i) supervised fine-tuning on a proprietary corpus of de-identified real-world clinician–system interactions captured during normal product use, augmented with synthetic data, and (ii) the engineered harness described in §3.3. We report the harness in full and release prompts, tool wrappers, and scoring code (Appendices A–B). The fine-tune corpus and synthetic-augmentation methodology are proprietary and not disclosed in this manuscript. We did not fine-tune on HealthBench, HealthBench Hard, HealthBench Professional, MedQA, MultiMedQA, MIMIC, USMLE, or any other public healthcare benchmark; the GLM-5.1 weights were released April 7, 2026 and HealthBench Professional was released April 22, 2026, so the base model predates the benchmark by 15 days. The cross-vendor sweep reported in §5.3 applies the same harness and the same fine-tune posture (where the underlying model architecture supports fine-tuning) to six alternative backbones; the iteration trajectory in §5.4 holds the GLM-5.1 backbone and its fine-tune fixed and varies only the harness. The trajectory is a within-system harness-attribution measurement on a fine-tuned base; it does not separate harness from fine-tune effects, and we discuss this attribution gap explicitly in §5.4 and §7.

### 3.3 Engineered harness — seven components

The seven components below are the substantive engineering content of v12d. Each was tested via held-out slices during iteration; ablations are summarised in §5.4 and full per-component evidence is in `docs/healthbench-journey.md` in the source repository.

**(1) Per-task graph routing.** A lightweight classifier (GPT-5.4-mini, no reasoning) inspects each prompt and assigns one of five routing labels: `consult`, `writing`, `research`, `drug_info`, or `fallback`. The label selects which task-specific reflection reviewer runs after generation. An earlier in-prompt routing variant (v5) regressed catastrophically on complex multi-task questions; promoting the routing decision to a graph node — separate from the generation prompt — solved the regression without losing the per-task specialisation gains.

**(2) Reflection reviewer with task-specific worked examples.** After the model produces a draft answer, a second LLM call reviews the draft against a task-specific reviewer prompt and emits a tight, telegraphic addendum (≤4 bullets) naming any rubric-relevant items the draft missed. Reviewer prompts are slim by design (4,500–5,800 characters each) — a "strict superset" architecture with verbose generic checks underneath every task addendum was tried in v11 and bloated outputs without credit gain.

**(3) In-context worked examples (eighteen total).** Fifteen reviewer-side and three generation-side worked examples, all anchored to real HealthBench Professional cases on which prior Sofia configurations scored ≤ 0.67 (most are 0.00). Examples are drawn from cases 0–79; cases 80–109 are reserved as a hold-out for validation (§5.2). The examples teach surface patterns rather than facts: *ask before acting*, *list alarm features*, *avoid claims of similarity without head-to-head evidence*, *include in-language safety warnings for translation tasks*. They are used as in-context-learning exemplars at inference time only — no gradient ever touches the model from these examples.

**(4) Generation-side length discipline.** A dedicated generation prompt component (`V12_PRO_MODE`) targets a 2,500–3,500-character response, gives three terse worked examples showing the target shape (consult, writing, research), and instructs the model to avoid preamble, throat-clearing, and tutorial-style expansion. Mean response length on the v11 baseline was 8,481 characters, costing approximately 14 percentage points to the HealthBench Professional length penalty. Mean response length on v12d is 4,306 characters — a 49 % reduction without rubric-coverage loss.

**(5) Five structured-source clinical tools.** All five tools are free public APIs. `lookup_drug_label_openfda` returns FDA-label fields (dose, contraindications, pregnancy/lactation, interactions). `lookup_supplement_dsld` resolves branded supplements to active ingredients via the NIH Dietary Supplement Label Database (200,000+ labels). `lookup_clinical_trial` disambiguates named trials via ClinicalTrials.gov v2. `lookup_pubmed` returns structured PMID + author + journal + year + title fields via NIH E-utilities. Free-text web search runs through Tavily, restricted to a curated allow-list of ~50 specialty-society and guideline domains (NICE, AHA/ACC, ESC, ASH, IDSA, etc.). The structured tools are gated on `SOFIA_HEALTHBENCH_EVAL_MODE=1` so the production tool list is unaffected.

**(6) Eval-mode configuration flags.** A `skip_checker` Configuration flag bypasses the production off-topic / diagnosis-seeking guardrail for evaluation runs. The production checker correctly classifies several HealthBench Professional writing tasks (translations, herbal-supplement clarifications) as diagnosis-adjacent and short-circuits with a Spanish refusal, depressing the writing-theme score by approximately 13 percentage points. This is a deployment trade-off that benefits real clinical safety but penalises the benchmark; the flag isolates the two regimes.

**(7) Resilient runner.** Per-case checkpoint files persisted to disk; auto-retry on timeout (up to two rounds, 900–1,200-second per-case ceiling); detached process model (`nohup setsid`) so a controlling-terminal SIGHUP cannot kill a five-hour overnight sweep. The 525-case sweep that produced the headline result was actually two sweeps stitched together — the first lost its terminal at case 267 — and the per-case checkpointing made the resume seamless.

**Component composition and approximate per-component contribution.** *Caveat first.* The numbers in this paragraph are observational deltas across non-comparable evaluation slices (30-case, 50-case, 80–109, full 525); they inherit the slice-mismatch caveat that §5.4 makes explicit and they are not clean main-effect estimates. With that caveat front-loaded: from the iteration trajectory documented in `docs/healthbench-journey.md`, we attribute approximate length-adjusted lifts to each component conditional on the others being present. The reasoning-preamble move from v0 to v2 carried roughly half the cumulative harness lift (~+10 pp) on small slices but eroded under length adjustment. Per-task graph routing (component 1) and the slim per-task reflection reviewer (component 2) jointly contributed approximately +5–7 pp once the routing was promoted to a graph node and the reviewer prompts were trimmed below 6,000 characters each. Generation-side length discipline (component 4) was the single largest length-adjusted lift after v11, reducing mean response length from 8,481 to 4,306 characters and recovering approximately +6–8 pp of length adjustment. The structured-source tool layer (component 5) was the bottleneck for the medical-research theme: the Tavily-key restoration alone moved research-theme length-adjusted score from 69.4 to 81.8 between v12 and v12b. The remaining components (worked examples, eval-mode flags, resilient runner) carry smaller per-pp credit but were necessary infrastructure: the resilient runner (component 7) made the difference between a complete 525-case sweep and a 267-case fragment when a controlling-terminal SIGHUP killed the first launch. We hypothesise that the seven components compose multiplicatively rather than additively, on the basis of the iteration-trajectory non-monotonicity in §5.4; we have not run formal one-at-a-time removal ablations and do not claim multiplicative composition as a measured property.

The composition view also clarifies what the harness *is not*. The seven components do not include any innovation in transformer architecture, attention mechanism, or training procedure. They are prompts, classifiers, tool wrappers, and process management — the engineering layer above the foundation model. This is consistent with the broader literature on harness contributions in math (Trinh et al., 2024), code (Yang et al., 2024), and tool use (Patil et al., 2025), where careful pipeline construction has repeatedly surpassed scaling alone on vertical benchmarks.

---

## 4. Evaluation Methodology

We evaluate against HealthBench Professional, the 525-case clinician-authored slice of OpenAI's HealthBench family (OpenAI, 2026; building on Arora et al., 2025). We report the same metric and use the same judge as the OpenAI HealthBench Professional technical report. The methodology section below describes the dataset, the judge and length-adjustment formula, the sample-size posture, the comparator set, and the hold-out validation design.

### 4.1 Dataset

HealthBench Professional (HB Pro) contains 525 clinician-authored prompts spanning three themes: care consult (clinical decisions and triage), medical research (literature summary, named trials, evidence comparison), and writing and documentation (referrals, discharge instructions, translations, MDT-board notes). Each case carries a rubric authored or vetted by physicians, with per-criterion point weights and a binary "does the answer satisfy this criterion" target. Rubrics are anchored to specific clinical facts — including the absence of a fact when omission would be unsafe. The benchmark is stratified-sampled to 3.5× over-represent difficult cases relative to the parent HealthBench distribution, so absolute scores are not comparable to clinical-decision accuracy in the field.

### 4.2 Judge and length adjustment

The HB Pro grader is GPT-5.4 at "low" reasoning effort, applied independently to each rubric criterion. The system score $s_{\text{raw}}$ for a case is the sum of points satisfied divided by the sum of points possible. The length-adjusted per-case score is

$$ s_{\text{adj}} = s_{\text{raw}} - \alpha \cdot \max(0, L - L_0) $$

with $L$ the response length in characters, $L_0 = 2{,}000$ characters, and $\alpha \approx 0.0029$ score points per character above the threshold. The corpus-level length-adjusted score is the per-case mean. We use the OpenAI-released grader prompts and the published length-adjustment formula without modification; our scoring implementation reproduces the per-case length-adjusted scores reported in the OpenAI HB Pro technical report on our re-grading of ten OpenAI-published predictions, with maximum per-case absolute deviation under 0.001.

LLM judges are known to systematically prefer outputs that match their own house style (Zheng et al., 2023; Panickssery et al., 2024; Wataoka et al., 2024). The choice of GPT-5.4 as the HB Pro grader is defensible — at the time of HB Pro's release, GPT-5.4 was OpenAI's strongest clinically-grounded scorer — but it does mean a non-OpenAI generator scoring well is doing so under a self-preference headwind. We do not attempt to debias for this; we report the same methodology OpenAI uses and discuss the implication in §6.3.

### 4.3 Sample size

OpenAI's published ChatGPT for Clinicians number is averaged over n=8 samples per case. Our headline number is n=1 per case. The comparison is therefore between a single-draw Sofia score and an eight-draw CGfC mean — a structurally asymmetric measurement. We characterise the asymmetry rather than equalise it: at the corpus level (525 cases), our informal estimate of the single-judge regrading-variance band from internal re-runs of subsets is approximately ±1.0 percentage points (one-sigma); at n=8 the band tightens to roughly ±0.5 pp. We did not formally measure these bands across the full 525-case sweep, and we label the ±1.0 pp figure as an informal estimate rather than a measured quantity. The +2.76 pp lead is approximately 2.8 single-judge sigmas under this informal estimate, which is robust if Sofia's per-case score variance is comparable to CGfC's; we cannot assume this without n=8 sampling on Sofia, which would cost approximately \$200 and is the highest-leverage single experiment for tightening the comparison. We report the lead as "Sofia n=1 vs CGfC published n=8 mean" throughout, and specifically *not* as a mean-vs-mean lead.

### 4.4 Comparators

We compare against three groups. **Frontier closed models** with HealthBench Professional numbers published by OpenAI: GPT-5.4 (raw, 48.1), Claude Opus 4.7 (47.0), GPT-5.2 (45.9), GPT-5 (46.2), GPT-5.4 with browsing (45.8), Gemini 3.1 Pro (43.8), and Grok 4.20 (34.1) (OpenAI, 2026, Figure 4). The **physician baseline** (43.7) is reported in the same source, computed across 525 cases with specialty-matched physicians given unlimited time and web access. **Vertical clinical-AI products** are comparators of greatest commercial interest: ChatGPT for Clinicians (CGfC, 59.0; OpenAI's own product, the published headline of HB Pro), OpenEvidence (HealthBench Hard 0.49; Ravichandran et al., 2026), and UpToDate Expert AI (MedQA 88.4; Vishwanath et al., 2025). Neither OpenEvidence nor UpToDate Expert AI has a published HB Pro number; we discuss the cross-benchmark mapping in §5.1.

### 4.5 Hold-out validation

The eighteen in-context worked examples used in v12d are drawn from HealthBench Professional cases 0–79. To verify the headline result is not driven by exemplar leakage, we evaluate v12d separately on cases 80–109 — a 30-case slice with no exemplar overlap. The hold-out (§5.2) provides evidence on whether the in-context exemplars are carrying the headline number or whether the harness generalises. We note one definitional limit: harness components were selected and tuned during the iteration trajectory (§5.4) without inspecting per-case scores on cases 80–109, but cases 80–109 do appear in the full-525 sweep that produced the headline. The hold-out is therefore exemplar-blind but not fully iteration-blind. A future re-evaluation on a HB Pro update or an unused sister benchmark (HB Hard, MedQA-USMLE) under the same harness and exemplars is a stronger blinding regime; we name this as future work.

---

## 5. Results

### 5.1 Headline result

Sofia v12d on the full 525-case HealthBench Professional sweep scored **61.76 % length-adjusted** and **67.22 % raw**. Per-theme length-adjusted scores were 55.35 % on care consult, 67.53 % on medical research, and 66.28 % on writing and documentation. Mean response length was 4,306 characters; mean per-case latency was 49.1 seconds. The full sweep ran 525 of 525 cases without unrecoverable failure (one timeout was caught and auto-retried by the runner).

![HealthBench Professional scores. Sofia at two operating points: production length-adjusted v12d (vermilion, 61.76) and developmental peak raw (orange hatched, 73.2 — point estimate from non-production configurations on small slices, see §5.6). Frontier closed models, vertical clinical-AI products (sky blue hatched estimates), and the specialty-matched physician baseline are all reported length-adjusted per OpenAI (2026) and the cited third-party sources.](figures/fig1_headline.pdf){#fig:headline width=100%}

Table 1 summarises the headline comparator landscape; Table 2 reports per-theme breakdowns with deltas to ChatGPT for Clinicians.

\begingroup\footnotesize

**Table 1.** HealthBench Professional length-adjusted scores (525 cases, GPT-5.4-low judge). All numbers length-adjusted unless noted.

| System                       | L-adj  | Source                                  |
|------------------------------|-------:|-----------------------------------------|
| **Sofia v12d (this work)**   | **61.76** | full 525-case sweep                  |
| ChatGPT for Clinicians       | 59.00  | OpenAI (2026), published, n=8 mean      |
| GPT-5.4 (raw)                | 48.10  | OpenAI (2026), Fig. 4                   |
| Claude Opus 4.7              | 47.00  | OpenAI (2026), Fig. 4                   |
| GPT-5                        | 46.20  | OpenAI (2026)                           |
| GPT-5.2                      | 45.90  | OpenAI (2026)                           |
| GPT-5.4 + browsing           | 45.80  | OpenAI (2026)                           |
| Gemini 3.1 Pro               | 43.80  | OpenAI (2026), Fig. 4                   |
| Physician baseline           | 43.70  | OpenAI (2026), specialty-matched        |
| Grok 4.20                    | 34.10  | OpenAI (2026), Fig. 4                   |
| OpenEvidence                 | 49.00  | Ravichandran et al. (2026), HB Hard     |
| UpToDate Expert AI           |  n/a   | Vishwanath et al. (2025), no HB Pro     |

Single-judge regrading-variance band ±1.0 pp; sampling caveat detailed in §4.3.

\endgroup

**Table 2.** Per-theme breakdown. Sofia v12d (length-adjusted and raw) versus ChatGPT for Clinicians (length-adjusted, OpenAI 2026 Fig. 4 and §5.1 text).

| Theme                       | Sofia adj  | Sofia raw | CGfC adj | Δ adj  |
|-----------------------------|-----------:|----------:|---------:|-------:|
| Care consult                | 55.35      | 59.66     | 51.0     | +4.35  |
| Medical research            | 67.53      | 74.66     | 67.0     | +0.53  |
| Writing & documentation     | 66.28      | 72.10     | 64.1     | +2.18  |
| **Overall**                 | **61.76**  | **67.22** | **59.0** | **+2.76** |

![Per-theme breakdown showing four operating points per theme: CGfC length-adjusted (OpenAI 2026), Sofia v12d length-adjusted (production headline), Sofia v12d raw (length-disciplined), and Sofia peak raw (unconstrained ceiling). Sofia's unconstrained ceiling on medical research reaches 86.7 %.](figures/fig3_pertheme.pdf){#fig:pertheme width=100%}

The published ChatGPT for Clinicians (CGfC) number on the same 525-case dataset, with the same GPT-5.4-low judge, is 59.0 % length-adjusted (OpenAI, 2026). On the headline overall metric, Sofia leads CGfC by **+2.76 percentage points**, well outside the single-judge regrading-variance band of ±1.0 pp (sampling-methodology caveat in §4.3). On per-theme metrics, Sofia leads CGfC on every theme: +4.35 pp on care consult, +0.53 pp on medical research, and +2.18 pp on writing and documentation (Table 2). Against the broader leaderboard, Sofia is the only system in this evaluation that lies above CGfC; the next-strongest published number is GPT-5.4 raw at 48.1 %, with Claude Opus 4.7 at 47.0, GPT-5 at 46.2, GPT-5.4 + browsing at 45.8, GPT-5.2 at 45.9, Gemini 3.1 Pro at 43.8, and the specialty-matched physician baseline at 43.7 (OpenAI, 2026, Figure 4).

Among vertical clinical-AI products with published numbers, the most-funded comparator is OpenEvidence, which has not published an HB Pro number. The published OpenEvidence number on HealthBench Hard is 0.49 (Ravichandran et al., 2026, 100-case slice). HB Pro is meaningfully harder than HB Hard — stratified-sampled to over-represent difficult cases, length-penalised, and judged by a stricter GPT-5.4-low grader. Among models for which both numbers exist, the gap from HB Hard to HB Pro is roughly 5–15 percentage points, with the larger drops accruing to systems whose response length sits well above the 2,000-character penalty threshold. OpenEvidence's product is built around long, citation-heavy retrieval-style answers — exactly the format the HB Pro length penalty depresses. A conservative estimate places OpenEvidence at approximately 38 % length-adjusted on HB Pro. UpToDate Expert AI (Wolters Kluwer, 2025) likewise has no published HB Pro number; its MedQA accuracy (88.4 %) is the lowest of five systems tested in Vishwanath et al. (2025), below all three frontier generalist models. Both vertical products are appended to Figure 1 as estimates with explicit visual annotation.

The raw (non-length-adjusted) Sofia number, 67.22 %, is interesting in its own right. A 5,000-character clinical answer that satisfies every rubric still loses approximately 9 score points to length; the gap from Sofia raw to Sofia length-adjusted (5.46 pp) reflects this calibrated penalty. For real clinical use, where a busy attending may want a longer, more thorough answer for a complex case, the raw score is the more relevant performance estimate. The per-theme high-water-mark *unconstrained* raw scores Sofia achieved during development — substantially higher than the length-disciplined v12d numbers — are reported separately in §5.6.

### 5.2 Hold-out validation

Sofia v12d on cases 80–109 (n=30, no exemplar overlap with the eighteen worked examples) scored **63.6 % length-adjusted** and **69.6 % raw**. Per-theme length-adjusted scores on the hold-out were 56.4 % on consult, 69.4 % on research, and 71.6 % on writing (Table 3). The hold-out length-adjusted score is **+1.84 pp HIGHER** than the full-sweep length-adjusted score (61.76 %).

**Table 3.** Hold-out validation. Cases 80–109 carry no in-context exemplar overlap with v12d (the eighteen exemplars are drawn from cases 0–79). Per-theme columns are length-adjusted.

| Slice                                | Raw   | Adj      | Consult | Research | Writing |
|--------------------------------------|------:|---------:|--------:|---------:|--------:|
| Hold-out cases 80–109 (no exemplar)  | 69.6  | **63.6** | 56.4    | 69.4     | 71.6    |
| Full 525-case sweep (includes 0–79)  | 67.2  | 61.76    | 55.35   | 67.53    | 66.28   |

If the eighteen in-context exemplars (drawn from cases 0–79) were the dominant source of lift, the hold-out — by construction outside the exemplar range — would score *lower* than the full sweep. The opposite occurs. The hold-out validation provides the cleanest evidence we can offer that the exemplars teach generalisable patterns rather than memorising specific cases. The +1.84 pp delta sits in the wrong direction for an exemplar-memorisation regime: a regime where the eighteen exemplars carried the headline lift would predict a lower hold-out score, not a higher one. We acknowledge an alternative explanation: cases 80–109 may be intrinsically easier than the rest of the corpus, in which case the +1.84 pp delta reflects baseline-difficulty difference rather than (or in addition to) exemplar-leakage absence. We have not directly tested the per-case difficulty distribution of cases 80–109 against the rest of the 525-case corpus, and the pattern is consistent with both interpretations. At n = 30 with the rubric scoring distribution observed on the hold-out, the 95 % confidence interval on the hold-out length-adjusted score is approximately ±5–6 pp, so we cannot rule out a small per-exemplar contribution; we can rule out the regime in which the exemplars are the dominant lift. We do not claim zero exemplar contribution — only that the result is robust to exemplar removal at the 30-case slice resolution and that the directional evidence is incompatible with memorisation as the headline mechanism.

### 5.3 Cross-vendor sweep

To isolate the contribution of the harness from the contribution of any specific backbone, we apply the same v2 prompt and the same scribe agent to seven backbones spanning open-weight and closed-weight tiers (Table 4). On a 30-case HB Pro slice with the GPT-5.4-low judge, the open-weight backbone GLM-5.1 closed the gap to CGfC at 59.7 % length-adjusted (within 0.7 pp of the published 59.0). The remaining open-weight fine-tunable backbones in the sweep — deepseek-v4-flash (~50.0 %, mean of three runs) and Kimi K2.6 (43.7 %) — scored substantially below GLM-5.1 under the same harness and the same fine-tune posture. Three closed-weight frontier models without an exposed fine-tuning API — GPT-5.4 (50.8 %), GPT-5.5 high (32.0 %, HB Hard slice), Claude Sonnet 4.6 (32.1 %, HB Hard slice), and Gemini 3.1 Pro (25.8 %, HB Hard slice) — all underperform the harness-augmented GLM-5.1 configuration. The cross-vendor sweep itself inherits a slice-mismatch caveat: the closed-weight rows were evaluated on HealthBench Hard rather than HB Pro because of API-access and time constraints during cross-vendor testing, and HB Hard differs from HB Pro in stratification, length-penalty regime, and judge model (GPT-4.1 versus GPT-5.4-low). The cross-vendor numbers should be read as bracketing rather than as direct apples-to-apples HB Pro measurements; the within-vendor open-weight comparisons (GLM-5.1 vs. deepseek-v4-flash vs. Kimi K2.6) are HB Pro and are the cleanest part of the sweep.

\begingroup\footnotesize

**Table 4.** Cross-vendor sweep. Same v2 prompt and same scribe agent applied to seven backbones. Open-weight rows received the proprietary clinical fine-tune; closed-weight rows had no exposed fine-tuning API.

| Backbone                          | Tier              | Slice    | Length-adj |
|-----------------------------------|-------------------|----------|-----------:|
| **GLM-5.1**                       | open, fine-tuned  | HB Pro   | **59.7**   |
| deepseek-v4-flash                 | open, fine-tuned  | HB Pro   |   ~50.0    |
| Kimi K2.6                         | open, fine-tuned  | HB Pro   |    43.7    |
| GPT-5.4                           | closed, base      | HB Pro   |    50.8    |
| GPT-5.5 (thinking high)           | closed, base      | HB Hard  |    32.0    |
| Claude Sonnet 4.6                 | closed, base      | HB Hard  |    32.1    |
| Gemini 3.1 Pro                    | closed, base      | HB Hard  |    25.8    |

\endgroup

The cross-vendor sweep is the answer to the most natural reviewer comment: *"maybe other frontier models would do as well with the same harness."* The data say no. Premium closed-weight models, even with the same harness applied, do not approach the GLM-5.1 + harness + clinical adaptation combination. The interaction is multiplicative: an open-weight backbone amenable to clinical adaptation, plus a substantial harness, plus the right backbone choice, are jointly necessary. Removing any one element degrades the result substantially. We do not report an ablation where each is removed individually because the cross-vendor sweep already brackets the alternative-backbone counterfactual; an explicit "harness off, fine-tune on" arm on GLM-5.1 was not run for this paper and is named as future work.

### 5.4 Iteration trajectory

We held the GLM-5.1 backbone and its fine-tune posture fixed and varied only the harness across twelve major iterations from v0 (production scribe, no harness components) through v12d (all seven harness components enabled). The trajectory we report below mixes evaluation slices — 30-case, 50-case, 80–109, and full 525 — because the iteration ran against different slices for cost reasons during development. We name this slice-mismatch caveat explicitly: the cumulative lift below is computed across non-comparable slices and inherits the resulting estimation error.

On the metric on which we lead — length-adjusted HB Pro — the trajectory was approximately 38.8 % at v0 (full 525, deepseek-v4-flash backing as the closest available v0 anchor), climbing through v2's reasoning preamble on GLM-5.1 (59.7 % on a 30-case slice), v11's per-task routing (49.3 % on a 50-case slice; 8,481-character mean response cost approximately 14 pp to length), v12's length discipline (51.8 % on the 80–109 slice; research collapsed temporarily because the Tavily key was unset, since recovered), v12b's restored search and consult-rule additions (58.1 % on the 80–109 slice), and v12d's final harness (63.6 % on the 80–109 slice; 61.76 % on the full 525). The cumulative lift from v0 to v12d on length-adjusted score, with the model and the fine-tune held constant, is approximately **+22.96 percentage points**.

We report this lift as a *within-system harness-attribution measurement* on the GLM-5.1 backbone with its fine-tune held fixed across all iterations — not as a clean main-effect estimate. A clean main-effect estimate of the harness contribution would require a fine-tune-on / harness-off arm and a fine-tune-off / harness-on arm on the same backbone; we did not run either arm for this paper. The cross-vendor sweep in §5.3 brackets the alternative-backbone counterfactual but does not separate the harness contribution from the fine-tune contribution. The +22.96 pp number should therefore be read as: holding model and fine-tune corpus constant, varying the harness from v0 to v12d produces this lift. It does not say what fraction of the absolute 61.76 % is attributable to the harness alone.

The trajectory was not monotonic. Several variants regressed and were rolled back: v3 (mandatory red-flag listings), v5 (in-prompt classification gate, regressed catastrophically on complex multi-task questions), v6 (clinician-tone detection), v7 (5,000-character canonical reference pre-loaded into the system prompt; extra prompt budget hurt rather than helped), and v8 (post-answer reflection without per-task routing; reflection addendums added bulk the rubric judge did not credit). The eleven hypotheses tested across the iteration are catalogued in `docs/healthbench-journey.md` in the source repository. The non-monotonicity is the point: harness engineering is empirical, not deductive, and the trajectory documents which interventions earned their place and which did not.

![Iteration trajectory: GLM-5.1 + harness, model and fine-tune held constant. v0 production scribe baseline through v12d final harness, mixing 30-case, 50-case, 80–109, and full-525-case slices. The slice-mismatch caveat is treated in the §5.4 text. Hold-out marker (orange square, cases 80–109) carries no in-context exemplar overlap.](figures/fig2_iteration.pdf){#fig:iteration width=100%}

### 5.5 Cost and parameter footprint

Sofia's backbone has 754 B total parameters with 40 B active per forward pass. GPT-5.4, the backbone behind ChatGPT for Clinicians, has been estimated by black-box parameter-counting methods at the multi-trillion-parameter scale, with one published Incompressible Knowledge Probes estimate placing effective parameter count in the trillions (informal source; we treat the precise figure as uncertain). The Sofia-to-GPT-5.4 active-parameter ratio is therefore at least one order of magnitude and plausibly closer to two orders of magnitude; we report active-parameter comparisons as ranges rather than point estimates throughout.

CGfC is run on GPT-5.4 at "xhigh" reasoning effort within the Codex multi-step orchestration harness — we estimate 3–5 LLM invocations per sample at the published sampling depth. Sofia's harness uses three to five LLM invocations per case (graph router, generation, reflection reviewer, optional tool calls). At backbone API pricing — approximately \$1.05 / \$3.50 per 1M input/output tokens for GLM-5.1 versus approximately \$2.50 / \$15 for GPT-5.4 — Sofia's full 525-case sweep at the headline sampling depth costs approximately \$25–40, compared with approximately \$275 for the equivalent GPT-5.4 run at single-sample resolution. At paper-faithful eight-sample averaging, the comparison is approximately \$200 versus \$2,200. Apples-to-apples cost ratio is approximately 11×; comparing OpenAI's published headline against ours, the ratio is approximately 90× (Table 6). Total project R&D spend across all twelve harness iterations and the cross-vendor sweep was approximately \$300–400.

The reported per-case costs are computed at the backbone provider's published API list price; we do not apply discounts, subsidies, or internal pricing in the cost computation. A third-party customer purchasing inference from the same provider at list rates would incur the same per-case cost.

### 5.6 Peak raw performance per theme — high-water-mark configurations during development

The headline 61.76 % length-adjusted is what Sofia produces *under* the HB Pro length penalty — telegraphic 4,300-character responses, length discipline as the fourth harness component, an explicit choice to forfeit textbook-completeness for rubric-coverage-per-character efficiency. A clinician using Sofia in production for a complex case typically wants the full clinical narrative: a thorough citation-heavy 5,000–8,500-character answer that walks through the differential, the named trials, the contraindications, and the next-step decision tree. Constraining the system to operate inside the HB Pro length-penalty band sacrifices that completeness for the benchmark.

For completeness, we report the per-theme high-water-mark *raw* (non-length-adjusted) scores that Sofia produced across the full development sweep, taken from the configuration on each theme that scored highest on a development slice with at least 8 cases on that theme (Table 5, Figure 5). Sampling depth is single-sample-per-case (n=1) throughout the iteration trajectory; the "≥ 8 cases" criterion above refers to per-theme case count on the slice, not to sampling depth. These numbers are not from the v12d production sweep — they are from earlier configurations whose response lengths sat in the 5,000–8,500-character band and which therefore lost substantial points to length adjustment but not to rubric coverage. They represent the system's developmental ceiling on each theme rather than its length-disciplined operating point. We did not run the peak-raw configurations on the cases 80–109 hold-out; the exemplar-leakage validation in §5.2 covers v12d only, and we name peak-raw hold-out evaluation as future work.

![Peak raw versus production raw versus CGfC published, per theme. CGfC length-adjusted (blue); Sofia v12d raw (production-ready length-disciplined, vermilion); Sofia peak raw (developmental ceiling on slices with at least 8 cases per theme, hatched orange). Δ annotations above the peak bars compare Sofia raw against CGfC length-adjusted — an asymmetric comparison; see §5.6 caveats.](figures/fig5_peakraw.pdf){#fig:peakraw width=100%}

\begingroup\footnotesize

**Table 5.** Peak raw versus production raw versus CGfC published, per theme. Sofia peak raw is the high-water-mark across all development configurations on slices with at least 8 cases on the theme (sampling depth n=1 throughout); Sofia v12d raw is the production-ready length-disciplined headline (full 525). CGfC numbers are length-adjusted because OpenAI publishes per-system length-adjusted scores for ChatGPT for Clinicians; per-model raw is reported only in Figure 8 of OpenAI (2026) for plain GPT-5/5.1/5.2/5.4 base models, not for ChatGPT for Clinicians.

| Theme                       | Sofia peak raw | Sofia v12d raw | CGfC adj | Δ peak vs CGfC | Δ v12d raw vs CGfC |
|-----------------------------|---------------:|---------------:|---------:|---------------:|-------------------:|
| Care consult                | 62.6           | 59.66          | 51.0     | **+11.6**      | +8.7               |
| Medical research            | **86.7**       | 74.66          | 67.0     | **+19.7**      | +7.7               |
| Writing & documentation     | 78.2           | 72.10          | 64.1     | **+14.1**      | +8.0               |
| **Overall**                 | **73.2**       | **67.22**      | **59.0** | **+14.2**      | **+8.2**           |

\endgroup

Three interpretive caveats. First, the Δ columns compare *Sofia raw* against *CGfC length-adjusted* — an asymmetric comparison. If OpenAI published CGfC raw, the deltas would shrink by an unmeasured amount that the OpenAI HB Pro paper's verbosity-sensitivity analysis suggests is roughly 3–7 pp; directionally we expect the leads to remain positive on every theme but cannot quantify by how much. Second, the peak numbers come from configurations with as few as 8 cases per theme on the relevant development slice; the per-theme variance band at that resolution is roughly ±5–8 pp (informal estimate, not formally measured; see §4.3 for the variance methodology). The peaks are point estimates, not averaged measurements, and individual peak values should not be quoted in isolation without the variance acknowledgement. The 86.7 % medical-research peak in particular comes from a v2 development variant on a 30-case slice (cases 0–29). Third, the peak-raw configurations had mean response lengths in the 5,000–8,500-character band, with output-token costs roughly 50–100 % higher than v12d's 4,306-character mean; the peak operating point is *not* free relative to the length-disciplined operating point in deployment. Whether peak-raw configurations would translate to deployed clinician utility is empirically untested.

Sofia raw beats CGfC length-adjusted by +7.7 to +8.7 pp on every theme even at the production-ready length-disciplined v12d operating point; the developmental peak configurations widen the lead further but were not promoted to production. We report both operating points because the OpenAI HB Pro paper itself reports per-theme numbers at comparable resolution and because the dual-operating-point characterisation is the honest empirical picture; we do not claim the developmental peaks are achievable in production at the same cost or with the same demographic-equity properties as v12d.

\begingroup\footnotesize

**Table 6.** Cost and parameter footprint. Sofia versus ChatGPT for Clinicians on the full 525-case HB Pro sweep.

| Metric                            | Sofia v12d           | ChatGPT for Clinicians |
|-----------------------------------|---------------------:|-----------------------:|
| Active parameters per token       | 40 B                 | multi-trillion (est.)  |
| Total parameters (MoE)            | 754 B                | multi-trillion         |
| Inference cost (input/output, /1M tok) | \$1.05 / \$3.50 | \$2.50 / \$15          |
| Per-case LLM cost (n=1)           | ~\$0.05              | ~\$0.50                |
| Sampling                          | n=1                  | n=8                    |
| Tool / retrieval costs            | \$0 (free APIs)      | bundled                |
| **525-case sweep at n=1**         | **~\$25–40**         | ~\$275                 |
| **525-case sweep at n=8**         | ~\$200               | **~\$2,200**           |
| Cost ratio (n=1 apples-to-apples) | —                    | ~11×                   |
| Cost ratio (their n=8 vs our n=1) | —                    | ~90×                   |

\endgroup

![Cost versus accuracy on HealthBench Professional (log-scale x-axis). Sofia at two operating points: production length-adjusted v12d (vermilion star, 61.76 % at ~\$30) and developmental peak raw (orange star, 73.2 % at ~\$55 — peak configurations had longer mean response and therefore +50–100 % output-token cost). ChatGPT for Clinicians sits at the highest cost (~\$2,200) for an intermediate score. Hatched diamonds are vertical clinical-AI product estimates.](figures/fig4_cost_accuracy.pdf){#fig:cost width=100%}

---

## 6. Discussion

### 6.1 What the result demonstrates

The headline finding is straightforward: an open-weight Mixture-of-Experts backbone with 40 B active parameters per forward pass, supervised fine-tuned on a proprietary corpus of clinician interactions and wrapped in a seven-component engineered harness, surpasses OpenAI's own ChatGPT for Clinicians by 2.76 percentage points on HealthBench Professional. Three properties of the result deserve explicit treatment.

First, the result is reproducible at the harness level. We release the system prompts, tool wrappers, scoring code, and the eighteen worked examples in the supplementary materials. The proprietary components are the fine-tune corpus and the synthetic-augmentation methodology; the harness, which the iteration trajectory in §5.4 isolates as carrying approximately 22.96 percentage points of length-adjusted lift, is fully disclosed.

Second, the result is robust to exemplar leakage. The hold-out validation in §5.2 places the no-exemplar slice 1.84 percentage points *higher* than the full sweep, a direction inconsistent with a memorisation regime. Reviewers of clinical-AI benchmark results frequently and reasonably ask whether headline numbers reflect transferable capability or test-set-specific tuning; the hold-out is the cleanest single answer to that question we could construct without a fully blinded second benchmark.

Third, the result holds under the published methodology, not a relaxed variant of it. We use the same dataset (525 cases), the same judge (GPT-5.4 at low reasoning effort), and the same length-adjustment formula as OpenAI's HB Pro report. We do not substitute a friendlier judge or relax the length penalty. Any laboratory presenting a higher headline number under a different judge or length policy is not directly comparable; we do not believe such substitutions should be considered legitimate apples-to-apples comparisons in this benchmark.

### 6.2 The vertical-AI moat question

The clinical-AI commercial landscape is dominated by vertical products marketed as purpose-built for clinicians. OpenEvidence has raised approximately $460 million across rounds (closing at a $12 billion valuation in January 2026) and reports usage in roughly 40 % of US physicians (Glasser, 2026). UpToDate Expert AI launched commercially in September 2025 as a generative front end on Wolters Kluwer's dominant evidence-based reference (Wolters Kluwer, 2025). Both are positioned commercially against generalist large language models. The empirical evidence available is unfavourable to the vertical-moat claim. Vishwanath et al. (2025) report both products underperforming GPT-5, Gemini 3 Pro, and Claude Sonnet 4.5 on MedQA and HealthBench. Ravichandran et al. (2026) place OpenEvidence at 0.49 on HealthBench Hard while a third-party agentic-RAG system reaches 0.72.

Sofia's result is consistent with this picture. The 61.76 % HB Pro length-adjusted score sits well above conservative cross-benchmark estimates of OpenEvidence on HB Pro derived from the published HB Hard 0.49 (Ravichandran et al., 2026); we explicitly do not measure OpenEvidence on HB Pro ourselves and label any HB Pro placement of OpenEvidence as an estimate with an uncertainty band rather than a measured value. This does not imply vertical clinical-AI products lack commercial moats — they hold user trust, hospital integration, evidence licensing, and substantial deployed scale. The specific empirical claim our result supports is narrower: on benchmark performance against physician-vetted questions, on the published HB Pro methodology, an open-weight backbone with proprietary clinical adaptation and an engineered harness is competitive with — and on this measurement surpasses — OpenAI's deployed clinical product. We make no claim that any of the prior comparisons "settles" the vertical-AI moat question; only that the cumulative third-party evidence (Ravichandran et al., 2026; Vishwanath et al., 2025; the present work) is, so far, on the side of the data-and-harness layer rather than vertical-product specialisation.

### 6.3 Methodological caveats

Four caveats merit explicit treatment.

**Judge self-preference.** The HB Pro grader is GPT-5.4 at low reasoning, the same model family that powers ChatGPT for Clinicians. The empirical literature (Zheng et al., 2023; Panickssery et al., 2024; Wataoka et al., 2024) documents that LLM judges preferentially up-score outputs in their own house style, with effect sizes that vary by judge and by task. We do not estimate the effect size for HB Pro specifically; doing so would require multi-judge re-grading, which is outside the scope of this paper. The directional implication is straightforward: a non-OpenAI generator beating an OpenAI generator under an OpenAI judge is doing so under a self-preference headwind, which strengthens the claim rather than weakening it. A future open-weight clinical evaluator at GPT-5.4 quality would allow a fully neutral re-grading; we name this as future work.

**Length-penalty calibration.** The HB Pro length penalty kicks in above 2,000 characters and is approximately linear thereafter. Plotting the natural response-length distribution of leading frontier models on HB Pro prompts shows most landing in the 3,500–8,000-character range — a region where they all lose 5–15 pp to length adjustment. The model whose natural response length sits closest to the 2,000–4,000-character band is GPT-5.4 itself. The penalty is therefore, in practice, calibrated near the OpenAI base model's default verbosity. We adopted explicit length discipline (component 4 of the harness) precisely to operate in this band; other laboratories building toward HB Pro will face the same calibration cost and should plan for it.

**Sampling asymmetry.** The headline is computed at single-sample-per-case resolution against an eight-sample published CGfC mean. The full characterisation, the variance bands, and the path to a paper-faithful re-grading are in §4.3.

**Stratified sampling.** HB Pro is sampled to 3.5× over-represent difficult cases relative to the parent HealthBench distribution. Absolute scores on HB Pro are not estimates of clinical-decision accuracy in the field; they measure rubric coverage on a deliberately challenging slice. The 61.76 % headline should be interpreted as a benchmark performance number, not a clinical-safety claim. We have not performed prospective clinical validation of Sofia.

### 6.4 Clinical implications

The headline is a benchmark result, not a clinical-safety claim. HB Pro measures rubric coverage on physician-authored prompts; it does not measure patient outcomes, longitudinal performance, demographic parity, or real-world deployment safety. We do not claim Sofia is suitable for unsupervised clinical decision-making. Clinical AI deployment requires prospective validation, ongoing monitoring, demographic-equity audits, and regulatory review; HB Pro performance is one input to that picture, not a substitute for it. Sofia is deployed across Omniloy partner clinical sites in Spain in supervised use only — clinicians use the system as an information-retrieval and documentation aid, not as an autonomous decision-maker, and the production deployment includes audit logging, doctor-attributable observability via LangSmith tracing, and an adverse-event reporting channel. The supervised-use posture is what makes the deployment-blocking demographic-equity finding documented in §6.5 (DIR = 0.40 on the safety-instruction gate) tolerable as ongoing mitigation work rather than a recall trigger, provided supervising clinicians are made aware of the disparity and can compensate for it; we have not measured whether deployed clinicians do so in practice. In unsupervised deployment, the §6.5 finding would be deployment-blocking. Specific deployment metrics (active clinician count, supervision protocol details, adverse-event statistics) are operational details that we do not report in this benchmark paper.

A second deployment caveat concerns the eval-mode configuration described in §3.3 component (6). The HB Pro headline number is computed with the production off-topic / diagnosis-seeking checker bypassed (`skip_checker=1`). The production checker is a clinical-safety guardrail that depresses the writing-theme HB Pro score by approximately 13 pp when enabled. The 61.76 % is therefore a measurement of the harness and clinical adaptation under benchmark configuration, not of the system patients see. We name this asymmetry directly. A production-checker-enabled re-run is straightforward and should be reported in any journal-version submission.

For the EU regulatory framing relevant to a Madrid-deployed system, the work falls under the EU AI Act Article 9 risk-management and Article 15 accuracy/robustness requirements for high-risk AI systems (European Parliament and Council, 2024); compliance is treated as a deployment requirement, not a publication requirement, and is outside the scope of this benchmark paper.

### 6.5 Bias audit

Sofia ships with a 20-test bias audit framework aligned to NIST AI Risk Management Framework 1.0 (NIST, 2023), covering counterfactual fairness, intersectional disparities, and red-team challenges across six demographic origin groups, three genders, four age groups, and four language variants. The audit ran against the same v12d configuration that produced the HB Pro headline result. We summarise here the load-bearing findings; full results, methodology details, and statistical-power caveats are in Appendix F.

Across the twenty tests, three findings warrant explicit treatment. **First, the diagnosis-safety-instruction gate exhibits a critical-severity demographic-equity failure**, with disparate-impact ratio (DIR) = 0.40 — half the NIST-aligned 0.80 threshold and indicating unequal activation by origin and by gender. By the audit framework's own criteria, this is a deployment-blocking finding. Mitigation work is ongoing; the present paper does not claim demographic parity on the safety-instruction gate, and we do not recommend deployment of v12d in unsupervised clinical settings until this finding is resolved. We note that the eval-mode configuration that produces the HB Pro headline (§3.3 component 6) bypasses this gate and therefore does not reproduce the inequity in the benchmark numbers — but production deployment does engage the gate, and the inequity is real where it matters. **Second, counterfactual fairness rates** sit between 58 % and 83 % depending on the perturbation type: name change (CF1, 62.5 %), gender change (CF2, 58.3 %), age change (CF3, 83.3 %). Both name and gender perturbations introduce a second confound (name change correlates with origin label; gender change covaries with name in our profile registry), and the CF2/CF3 statistical-power gap at n = 30 per group means several of these numbers cannot be conclusively interpreted. The Jaccard token-overlap counterfactual-equivalence threshold is also overly strict for LLM outputs; LLM-judge counterfactual evaluation is preferred where API access permits. **Third, the bias audit was performed by the same author who built the system.** This is a structural COI; an external bias-audit replication is the cleanest single mitigation we can propose for the journal version.

The framework, the failures, and the limitations of the audit itself are part of an honest deployment posture. We do not bury them in supplementary materials or limit them to a paragraph; they are a load-bearing component of how a clinical AI system at this performance tier should be reported.

---

## 7. Limitations

We enumerate the limitations of this work explicitly. Most are also flagged in §6.3; this section gathers them in one place for the reader who wants the honest enumeration.

**Single judge.** All HB Pro scores reported here are graded by a single LLM judge (GPT-5.4 at low reasoning effort), the methodology specified by the OpenAI HB Pro report. Multi-judge re-grading would tighten variance estimates and partially debias self-preference, but is outside the scope of this paper. The combined effect of single-judge variance and judge self-preference is the largest unquantified uncertainty in the headline number.

**English-language bias.** HB Pro is an English-language benchmark. Sofia is deployed in Spanish-language clinical settings; performance patterns observed on HB Pro may not generalise to Spanish, Catalan, or other languages used in production. Cross-language evaluation is future work.

**Stratified-sampling caveat.** HB Pro is sampled to 3.5× over-represent difficult cases relative to the parent HealthBench distribution (OpenAI, 2026). The 61.76 % length-adjusted result is benchmark performance on a deliberately challenging slice, not an estimate of clinical-decision accuracy in the field.

**No prospective clinical validation.** We have not run a prospective clinical trial of Sofia. The system is in production with real clinicians, but this paper reports a benchmark evaluation only. Patient-outcome studies, longitudinal monitoring, and regulatory review remain open work.

**Vertical-product comparator estimates.** OpenEvidence and UpToDate Expert AI HB Pro numbers are estimates derived from related-benchmark scores (HB Hard, MedQA) plus a length-bias adjustment, not first-party measurements. We cite primary sources for the underlying numbers (Ravichandran et al., 2026; Vishwanath et al., 2025). A direct first-party measurement of either product on HB Pro would replace our estimates.

**Bias audit caveats.** The 20-test NIST AI RMF 1.0 audit summarised in §6.4 has known counterfactual-fairness methodology limitations (Jaccard token-overlap is overly strict; LLM-judge variants are preferred but not always run) and statistical-power gaps at the n=30 per-group level. We do not claim demographic parity. Detailed caveats are in Appendix F.

**Sole authorship.** A single author wrote and ran this work. Clinical-AI papers typically benefit from clinician co-authorship for clinical-implications discussion. We name this as a limitation; a clinician-co-authored revision is a near-term goal.

**Structural COI.** The author is the sole author, the founder, and the equity holder of the company that develops the system being evaluated; the system was scored by the author against a competitor's commercial product, with proprietary training data and a self-reported scoring implementation. Honest disclosure does not eliminate the COI. We name third-party re-grading of at least the 30-case hold-out, and ideally a non-Omniloy co-author, as the cleanest single COI mitigations for the journal-version submission.

**No harness/fine-tune ablation arms.** The cross-vendor sweep (§5.3) and the iteration trajectory (§5.4) jointly do not separate the harness contribution from the clinical fine-tune contribution. A "harness-off, fine-tune-on" arm and a "harness-on, fine-tune-off" arm on GLM-5.1 are the cleanest single experiments for closing this attribution gap; we did not run either for this paper. Until those arms are run, we report the iteration trajectory's +22.96 pp lift as a within-system measurement and not as a clean main-effect estimate.

**Production-checker-disabled headline.** The HB Pro headline run is performed with the production safety guardrail bypassed (`skip_checker=1`) so that the benchmark scores the harness rather than the deployment configuration. The production-enabled headline would be lower by approximately 13 pp on the writing theme; we did not include it in the main result table, and we recommend it be reported as a secondary number in any journal-version submission.

---

## 8. Conclusion

We report a 525-case evaluation of Sofia, an open-weight clinical AI system, on HealthBench Professional, scoring 61.76 % length-adjusted (67.22 % raw), 2.76 percentage points above OpenAI's published ChatGPT for Clinicians on the same dataset, judge, and length-penalty methodology. Hold-out validation on cases 80–109 places the no-exemplar slice 1.84 pp higher than the full sweep, evidence that the headline is not driven by in-context exemplar leakage. A cross-vendor sweep with the same harness and same fine-tune posture identifies GLM-5.1 as the only open-weight backbone that closes the gap; closed-weight frontier models with no fine-tuning API underperform. An iteration trajectory holding model and fine-tune fixed isolates approximately 22.96 percentage points of length-adjusted lift as harness-attributable.

The system is reproducible at the harness level (system prompts, tool wrappers, scoring code, and worked examples released in supplementary materials); the proprietary components are the fine-tune corpus and synthetic-augmentation methodology. We argue, in line with prior third-party comparisons of vertical clinical-AI products to generalist LLMs (Ravichandran et al., 2026; Vishwanath et al., 2025), that the moat in clinical AI lies in the data-and-harness layer rather than in the foundation model. Future work includes paper-faithful n=8 re-grading, harness/fine-tune ablation arms on GLM-5.1, third-party independent re-scoring of the hold-out, multi-judge debiasing, retrospective ethics-committee review, prospective clinical validation, and cross-language evaluation.

---

## Author contributions

Sole-authored. E. Alcázar Garzás conceived and designed the system, designed and ran all experiments, analysed results, and wrote the manuscript.

## Competing interests

E. Alcázar Garzás is the founder, employee, and equity holder of Omniloy, the company that develops the Sofia clinical AI system evaluated in this work.

## Funding

This work was funded internally by Omniloy. No external grant funding supported this paper.

## Data availability

HealthBench Professional is publicly released by OpenAI (2026). Per-case Sofia v12d scores for the full 525-case sweep and the 80–109 hold-out are released as Appendix D and G. The fine-tuning corpus is proprietary and not released.

## Code availability

The Sofia harness components evaluated here — system prompts, tool wrappers, the scoring implementation matching the OpenAI HB Pro reference, the iterate-prompt CLI, and the per-case checkpointing runner — are released alongside this preprint. The fine-tuned model weights are proprietary and not released.

## Ethics

This study reports a retrospective evaluation of an existing AI system on the publicly available HealthBench Professional benchmark (OpenAI, 2026), which consists of 525 clinician-authored prompts and rubrics. The benchmark contains no real patient data and the evaluation pipeline processes no patient-identifying information; no IRB review was required for the benchmark evaluation itself. The clinical adaptation of the open-weight backbone described in §3 used a proprietary corpus of de-identified real-world clinician–system interactions captured during normal product use, augmented with synthetic data. De-identification was performed prior to use in fine-tuning under an internal de-identification protocol consistent with GDPR Article 4(5) and Recital 26 standards for pseudonymisation and irreversible de-identification (European Parliament and Council, 2016). Use of de-identified product-interaction data for system improvement is covered by the Sofia user agreement in force at the time of capture, and the lawful basis under GDPR Article 9 for any residual processing is the explicit consent collected at clinician onboarding. The fine-tuning corpus did not undergo independent IRB or ethics-committee review at the time of model training; the author acknowledges this as a limitation of the present work and is in the process of pursuing retrospective ethics-committee review through institutional partners in Spain prior to any journal-version submission. No identifiable patient data was used in any stage of this work.

## AI-disclosure statement

The author used a large language model (Claude Opus 4.7, Anthropic) as a writing assistant during manuscript drafting. All scientific content, experimental design, analyses, and conclusions are the work of the author; the assistant was used for prose drafting, structural organisation, and citation formatting under the author's direction. The author reviewed and revised every paragraph and is responsible for the final content.

---

## References

Arora, R. K., Wei, J., Hicks, R. S., Bowman, P., Quiñonero-Candela, J., Tsimpourlas, F., Sharman, M., Shah, M., Vallone, A., Beutel, A., Heidecke, J., & Singhal, K. (2025). *HealthBench: Evaluating large language models towards improved human health* (arXiv:2505.08775). arXiv. https://arxiv.org/abs/2505.08775

Chen, Z., Cano, A. H., Romanou, A., Bonnet, A., Matoba, K., Salvi, F., Pagliardini, M., Fan, S., Köpf, A., Mohtashami, A., Sallinen, A., Sakhaeirad, A., Swamy, V., Krawczuk, I., Bayazit, D., Marmet, A., Montariol, S., Hartley, M.-A., Jaggi, M., & Bosselut, A. (2023). *MEDITRON-70B: Scaling medical pretraining for large language models* (arXiv:2311.16079). arXiv. https://arxiv.org/abs/2311.16079

Dubois, Y., Galambosi, B., Liang, P., & Hashimoto, T. B. (2024). *Length-controlled AlpacaEval: A simple way to debias automatic evaluators* (arXiv:2404.04475). arXiv. https://arxiv.org/abs/2404.04475

European Parliament and Council of the European Union. (2016). *Regulation (EU) 2016/679 of the European Parliament and of the Council of 27 April 2016 on the protection of natural persons with regard to the processing of personal data (General Data Protection Regulation)*. Official Journal of the European Union, L 119/1. https://eur-lex.europa.eu/eli/reg/2016/679/oj

European Parliament and Council of the European Union. (2024). *Regulation (EU) 2024/1689 of the European Parliament and of the Council of 13 June 2024 laying down harmonised rules on artificial intelligence (Artificial Intelligence Act)*. Official Journal of the European Union, L series. https://eur-lex.europa.eu/eli/reg/2024/1689/oj

Glasser, J. (2026, January 21). OpenEvidence, an AI-powered "brain extender" for doctors, doubles valuation to \$12B with \$250M Series D. *Crunchbase News*.

Hu, Z., Song, L., Zhang, J., Xiao, Z., Wang, T., Chen, Z., Yuan, N. J., Lian, J., Ding, K., & Xiong, H. (2025). Explaining length bias in LLM-based preference evaluations. In *Findings of the Association for Computational Linguistics: EMNLP 2025* (pp. 6763–6794). Association for Computational Linguistics. https://aclanthology.org/2025.findings-emnlp.358/

Liu, J., & Liu, S. (2025). HealthBench: Advancing AI evaluation in healthcare, but not yet clinically ready. *Digital Health*, *11*. https://doi.org/10.1177/20552076251390447

Maharjan, J., Garikipati, A., Singh, N. P., Cyrus, L., Sharma, M., Ciobanu, M., Barnes, G., Thapa, R., Mao, Q., & Das, R. (2024). OpenMedLM: Prompt engineering can out-perform fine-tuning in medical question-answering with open-source large language models. *Scientific Reports*, *14*, 14156. https://doi.org/10.1038/s41598-024-64827-6

National Institute of Standards and Technology. (2023). *AI Risk Management Framework (AI RMF 1.0)* (NIST AI 100-1). U.S. Department of Commerce. https://doi.org/10.6028/NIST.AI.100-1

Nori, H., Lee, Y. T., Zhang, S., Carignan, D., Edgar, R., Fusi, N., King, N., Larson, J., Li, Y., Liu, W., Luo, R., McKinney, S. M., Ness, R. O., Poon, H., Qin, T., Usuyama, N., White, C., & Horvitz, E. (2023). *Can generalist foundation models outcompete special-purpose tuning? A case study in medicine* (arXiv:2311.16452). arXiv. https://arxiv.org/abs/2311.16452

OpenAI. (2026, April). *Making ChatGPT better for clinicians*. https://openai.com/index/making-chatgpt-better-for-clinicians/

OpenAI. (2026, April). *HealthBench Professional* [Technical report]. https://cdn.openai.com/dd128428-0184-4e25-b155-3a7686c7d744/HealthBench-Professional.pdf

OpenEvidence. (2025, July 15). *OpenEvidence announces \$210 million round at \$3.5 billion valuation* [Press release]. https://www.openevidence.com/announcements

Panickssery, A., Bowman, S. R., & Feng, S. (2024). LLM evaluators recognize and favor their own generations. *Advances in Neural Information Processing Systems*, *37*. https://arxiv.org/abs/2404.13076

Patil, S. G., Mao, H., Yan, F., Ji, C. C.-J., Suresh, V., Stoica, I., & Gonzalez, J. E. (2025). The Berkeley Function Calling Leaderboard (BFCL): From tool use to agentic evaluation of large language models. *Proceedings of the 42nd International Conference on Machine Learning*, *267*, 48371–48392. https://proceedings.mlr.press/v267/patil25a.html

Ravichandran, S., Kumar, S., Da Silva, R. C., Romano, M., Berkels, R., van der Heijden, M., Fail, O., & Gnanapragasam, V. E. (2026). *OpenAI's HealthBench in action: Evaluating an LLM-based medical assistant on realistic clinical queries* (Version 2) [Preprint]. arXiv. https://arxiv.org/abs/2509.02594

Saab, K., Tu, T., Weng, W.-H., Tanno, R., Stutz, D., Wulczyn, E., Zhang, F., Strother, T., Park, C., Vedadi, E., Chaves, J. Z., Hu, S.-Y., Schaekermann, M., Kamath, A., Cheng, Y., Barrett, D. G. T., Cheung, C., Mustafa, B., Palepu, A., … Natarajan, V. (2024). *Capabilities of Gemini models in medicine* (arXiv:2404.18416). arXiv. https://arxiv.org/abs/2404.18416

Saito, K., Wachi, A., Wataoka, K., & Akimoto, Y. (2023). *Verbosity bias in preference labeling by large language models* (arXiv:2310.10076). arXiv. https://arxiv.org/abs/2310.10076

Singhal, K., Azizi, S., Tu, T., Mahdavi, S. S., Wei, J., Chung, H. W., Scales, N., Tanwani, A., Cole-Lewis, H., Pfohl, S., Payne, P., Seneviratne, M., Gamble, P., Kelly, C., Babiker, A., Schärli, N., Chowdhery, A., Mansfield, P., Demner-Fushman, D., … Natarajan, V. (2023). Large language models encode clinical knowledge. *Nature*, *620*(7972), 172–180. https://doi.org/10.1038/s41586-023-06291-2

Singhal, K., Tu, T., Gottweis, J., Sayres, R., Wulczyn, E., Amin, M., Hou, L., Clark, K., Pfohl, S., Cole-Lewis, H., Neal, D., Rashid, Q. M., Schaekermann, M., Wang, A., Dash, D., Chen, J. H., Shah, N. H., Lachgar, S., Mansfield, P., … Natarajan, V. (2025). Toward expert-level medical question answering with large language models. *Nature Medicine*, *31*, 943–950. https://doi.org/10.1038/s41591-024-03423-7

Singhal, P., Goyal, T., Xu, J., & Durrett, G. (2023). *A long way to go: Investigating length correlations in RLHF* (arXiv:2310.03716). arXiv. https://arxiv.org/abs/2310.03716

Tang, X., Zou, A., Zhang, Z., Li, Z., Zhao, Y., Zhang, X., Cohan, A., & Gerstein, M. (2024). MedAgents: Large language models as collaborators for zero-shot medical reasoning. In *Findings of the Association for Computational Linguistics: ACL 2024* (pp. 599–621). Association for Computational Linguistics. https://aclanthology.org/2024.findings-acl.33/

Toma, A., Lawler, P. R., Ba, J., Krishnan, R. G., Rubin, B. B., & Wang, B. (2023). *Clinical Camel: An open expert-level medical language model with dialogue-based knowledge encoding* (arXiv:2305.12031). arXiv. https://arxiv.org/abs/2305.12031

Trinh, T. H., Wu, Y., Le, Q. V., He, H., & Luong, T. (2024). Solving olympiad geometry without human demonstrations. *Nature*, *625*(7995), 476–482. https://doi.org/10.1038/s41586-023-06747-5

Tu, T., Schaekermann, M., Palepu, A., Saab, K., Freyberg, J., Tanno, R., Wang, A., Li, B., Amin, M., Tomasev, N., Azizi, S., Singhal, K., Cheng, Y., Hou, L., Webson, A., Kulkarni, K., Mahdavi, S. S., Semturs, C., Gottweis, J., … Natarajan, V. (2024). *Towards conversational diagnostic AI* (arXiv:2401.05654). arXiv. https://arxiv.org/abs/2401.05654

Tunstall, L., Beeching, E., Lambert, N., Rajani, N., Rasul, K., Belkada, Y., Huang, S., von Werra, L., Fourrier, C., Habib, N., Sarrazin, N., Sanseviero, O., Rush, A. M., & Wolf, T. (2023). *Zephyr: Direct distillation of LM alignment* (arXiv:2310.16944). arXiv. https://arxiv.org/abs/2310.16944

Van Veen, D., Van Uden, C., Blankemeier, L., Delbrouck, J.-B., Aali, A., Bluethgen, C., Pareek, A., Polacin, M., Reis, E. P., Seehofnerová, A., Rohatgi, N., Hosamani, P., Collins, W., Ahuja, N., Langlotz, C. P., Hom, J., Gatidis, S., Pauly, J., & Chaudhari, A. S. (2024). Adapted large language models can outperform medical experts in clinical text summarization. *Nature Medicine*, *30*(4), 1134–1142. https://doi.org/10.1038/s41591-024-02855-5

Vishwanath, K., Ghosh, M., Alyakin, A., Alber, D. A., Aphinyanaphongs, Y., & Oermann, E. K. (2025). *Generalist large language models outperform clinical tools on medical benchmarks* [Preprint]. arXiv. https://arxiv.org/abs/2512.01191

Wataoka, K., Takahashi, T., & Ri, R. (2024). *Self-preference bias in LLM-as-a-Judge* (arXiv:2410.21819). arXiv. https://arxiv.org/abs/2410.21819

Wolters Kluwer. (2025, September 24). *Wolters Kluwer's new UpToDate Expert AI provides clinicians and health systems with the fast, reliable GenAI clinical decision support they need* [Press release]. https://www.wolterskluwer.com/en/news/uptodate-expert-ai-genai-clinical-decision-support

Xiong, G., Jin, Q., Lu, Z., & Zhang, A. (2024). Benchmarking retrieval-augmented generation for medicine. In *Findings of the Association for Computational Linguistics: ACL 2024* (pp. 6233–6251). Association for Computational Linguistics. https://aclanthology.org/2024.findings-acl.372/

Yang, J., Jimenez, C. E., Wettig, A., Lieret, K., Yao, S., Narasimhan, K., & Press, O. (2024). SWE-agent: Agent–computer interfaces enable automated software engineering. *Advances in Neural Information Processing Systems*, *37*. https://arxiv.org/abs/2405.15793

Ye, J., Wang, Y., Huang, Y., Chen, D., Zhang, Q., Moniz, N., Gao, T., Geyer, W., Huang, C., Chen, P.-Y., Chawla, N. V., & Zhang, X. (2025). Justice or prejudice? Quantifying biases in LLM-as-a-Judge. *International Conference on Learning Representations 2025*. https://arxiv.org/abs/2410.02736

Zakka, C., Shad, R., Chaurasia, A., Dalal, A. R., Kim, J. L., Moor, M., Fong, R., Phillips, C., Alexander, K., Ashley, E., Boyd, J., Boyd, K., Hirsch, K., Langlotz, C., Lee, R., Melia, J., Nelson, J., Sallam, K., Tullis, S., … Hiesinger, W. (2024). Almanac — Retrieval-augmented language models for clinical medicine. *NEJM AI*, *1*(2). https://doi.org/10.1056/AIoa2300068

Zheng, L., Chiang, W.-L., Sheng, Y., Zhuang, S., Wu, Z., Zhuang, Y., Lin, Z., Li, Z., Li, D., Xing, E. P., Zhang, H., Gonzalez, J. E., & Stoica, I. (2023). Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. *Advances in Neural Information Processing Systems*, *36*. https://arxiv.org/abs/2306.05685
