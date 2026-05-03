# SofIA Pro evaluation harness — architecture summary

The numbers in this paper come from a benchmark harness that wraps the
production SofIA Scribe agent. The scoring math is open and audit-grade
([`../../scoring/`](../../scoring/) reproduces every headline number
from the per-case JSONs). This document describes the rest of the
harness — the proprietary pieces that turn a question into a graded
answer — at the architecture level, without source.

The full engineering rationale, including every dead-end variant from
v0 through v12d and every cross-vendor sweep, is in
[`../../articles/healthbench-journey.md`](../../articles/healthbench-journey.md).
This file is the condensed methodology reference.

## Module map

The harness lives in the SofIA Pro product repo under
`src/evaluation/healthbench/` (~5,400 lines of Python, 13 modules).
Modules are listed in dependency order — earlier ones have no
dependency on later ones.

| Module | Lines | What it does | In this repo |
|---|---:|---|:---:|
| `scorer.py` | 225 | Per-case + corpus aggregation, length adjustment formula. | yes (`scoring/scorer.py`) |
| `case_types.py` | — | `HealthBenchCase` + `RubricCriterion` dataclasses. | yes (extracted) |
| `dataset.py` | 240 | Loader for HB / HB Hard / HB Pro from OpenAI's public Azure blob. | yes (`scoring/dataset.py`) |
| `published_scores.py` | 59 | Leaderboard reference data. | yes (`scoring/published_scores.py`) |
| `cases.py` | 471 | The full module also contains `MINI_HEALTHBENCH` (10 hand-written sanity-check cases used only during early iteration). The dataclasses are open. | dataclasses only |
| `judge.py` | 158 | `RubricJudge` ABC + `LLMJudge` (calls GPT-5.4-low) + `HeuristicJudge` keyword fallback. | no |
| `drug_tools.py` | 346 | Five HTTP wrappers: OpenFDA drug labels, NIH DSLD supplements, ClinicalTrials.gov v2, PubMed E-utilities, RxNav/RxNorm. All free, no auth (OpenFDA accepts an optional key for higher rate limits). | no |
| `runner.py` | 1,392 | The heart of the harness. Hosts: `invoke_scribe` (one-case end-to-end), per-task reviewer prompts (`TASK_REVIEWERS_CONSULT/WRITING/RESEARCH/DRUG_INFO/FALLBACK`), a slim universal-checks block, the reflection-reviewer step, the optional compress step, and the curated specialty-society domain allow-lists for Tavily. | no |
| `iterate_prompt.py` | 1,476 | Variant-iteration CLI. Defines `V0_PROMPT` through `V12_PRO_MODE`, runs sweeps with concurrency control, per-case checkpointing, and resumable detached execution (`nohup setsid`). | no |
| `compare_models.py` | 335 | Multi-backbone sweep CLI (used for the GLM 5.1 vs Qwen 3.6 vs MiniMax M2.7 comparison). | no |
| `retry_failures.py` | 329 | Re-runs timed-out / errored cases serially; merges the results back into the variant JSON. | no |
| `rescore_with_length.py` | 116 | Re-grades existing variant JSONs with the length penalty applied. | no |
| `run_eval.py` | 197 | Mini-HB CLI used during the earliest prompt iteration. | no |

The harness depends on three product-repo packages: `src.agents.scribe`
(the Scribe agent — the actual model invocation), `src.agents.common`
(OpenRouter routing, provider-pin syntax, `load_chat_model`), and
`src.shared` (utilities). Total proprietary surface area pulled in by
the harness is roughly 8,000 lines.

## Per-case execution graph

For each of the 525 cases the harness performs the following steps;
this is what produces the answer that the GPT-5.4-low judge then
grades against the rubric:

1. **Classify the task.** A small classifier (`gpt-5.4-mini`) tags the
   prompt as one of `consult / writing / research / drug_info /
   fallback`. The classifier sees only the user-visible turns of the
   prompt; it never sees the rubric or any hint of it.
2. **Generate the draft.** The Scribe agent is invoked with
   `V12_PRO_MODE` as its system prompt — a 13,163-character prompt
   that combines the production SofIA prompt with a length-discipline
   block (target 2,500–3,500 chars), three short generation-side
   worked examples (one per main task type), and seven explicit rules
   covering equipoise framing, individualised recommendations, the
   no-invented-context rule, the guideline-currency rule, the
   tool-routing rule, and a softened input-inconsistency rule.
3. **Tool calls (during draft generation).** The Scribe graph exposes
   the five structured medical-source tools listed above plus three
   Tavily search functions (`search_drug_info`,
   `search_clinical_guidelines`, `search_medical_research`) backed by
   curated specialty-society allow-lists (~50 domains, e.g. ASA,
   ASRA, ESC, ATS, ACG, NIDA, etc.). The structured tools are gated
   on `SOFIA_HEALTHBENCH_EVAL_MODE=1` so production deployments are
   not affected.
4. **Reflection reviewer.** The classifier's task tag selects one of
   five task-specific reviewers (`TASK_REVIEWERS_CONSULT/WRITING/
   RESEARCH/DRUG_INFO/FALLBACK`). Each task reviewer is appended with
   a 583-character universal-checks block. The reviewer reads the
   draft and emits a tight, telegraphic addendum (≤4 bullets, in the
   user's language) naming any rubric-relevant items the draft
   missed. The reviewer can only ADD bullets, never rewrite the
   draft body.
5. **Concatenate and return.** Draft + reviewer addendum is the final
   answer that goes to the judge.

A 1-2-round auto-retry-on-timeout (900–1,200 s timeout) wraps the
whole call. Per-case checkpoints are written so a 5-hour 525-case
sweep is resumable across `nohup setsid` restarts.

## Judging

The judge is a separate run, after all 525 answers have been produced.
For each rubric criterion:

- The criterion text + the case's prompt + the model's answer is sent
  to GPT-5.4 at low reasoning effort (the OpenAI-paper default).
- The judge replies YES / NO; the scorer credits the rubric points
  accordingly (positive criteria add when met, negative criteria
  subtract when met).
- Per-case score = sum(achieved positive) / sum(positive
  denominator), clipped to `[0, 1]`.

The judge sees no rubric beyond the single criterion it's grading;
it has no awareness that other criteria exist for the same case. This
matches the OpenAI methodology.

## Length adjustment

Applied to per-case scores after judging, before corpus aggregation.
The formula is in `scoring/scorer.py:length_adjusted_score`:

```
s_adjusted = clip( s - 2.94e-5 * (response_length_chars - 2000), 0, 1 )
```

Equivalent to ~0.0147 score points lost per 500 characters above the
2,000-char anchor (or boosted by the same amount per 500 below).

## Sampling

n=1 per case, single-draw, deterministic at temperature 0 where the
backbone supports it. The OpenAI paper's published 59.0 number for
ChatGPT for Clinicians is an n=8 mean. Section 4.3 of the paper
characterises this sampling asymmetry; the intent is to upgrade to
n=8 paper-faithful in a journal-version revision.

## What's open vs proprietary

| Component | Open in this repo |
|---|---|
| Length-adjustment formula | yes |
| Corpus-aggregation math | yes |
| Per-theme + per-axis breakdown logic | yes |
| Public-data loader (HB / HB Hard / HB Pro JSONL from OpenAI) | yes |
| Per-case judge verdicts (every `met` / `points` for every criterion of every case) | yes (in `results/healthbench/`) |
| Model responses (full text, every case, every variant) | yes (in `results/healthbench/`) |
| `V12_PRO_MODE` system prompt | no |
| Per-task reviewer prompts | no |
| Classifier prompt | no |
| Drug-tool wrapper code | no (the *APIs* are public; the wrappers are not) |
| OpenRouter routing logic + provider-pin syntax | no |
| Scribe agent graph, state, prompts, tools | no |

The open surface is enough to recompute every headline number in the
paper from the per-case verdicts (run
`python -m scoring verify results/healthbench/<dir>/<variant>.json`
on any of the 80 result JSONs), and enough to grade any third-party
system on the same length-penalty curve.

The closed surface — the prompts, the reviewer architecture, the tool
plumbing, the routing — is what the v0 → v12d trajectory in
[`../../articles/healthbench-journey.md`](../../articles/healthbench-journey.md)
documents at the design level. Re-implementing it from the journey
article alone is the intended reproducibility floor for an
independent team; we do not ship the production prompts because they
are part of the deployed clinical product.
