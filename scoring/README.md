# scoring/

Audit-grade scoring code, lifted from the SofIA Pro evaluation harness
with the proprietary judging / inference paths stripped out. Pure
Python 3.11+, no third-party dependencies.

What's here:

| File | Purpose |
|---|---|
| `scorer.py` | `length_adjusted_score`, `score_corpus`, `CaseScore`, `CorpusScore` — the math behind every number on the README and in the paper. |
| `case_types.py` | `HealthBenchCase` and `RubricCriterion` dataclasses (matches the official HB JSONL schema). |
| `dataset.py` | Downloader + loader for the official HealthBench / HB Hard / HB Professional JSONL files from OpenAI's public Azure Blob. Caches under `~/.cache/sofia-healthbench/`. |
| `published_scores.py` | Reference leaderboard data (HealthBench, HB Hard, HB Pro) used by the paper figures. |
| `verify.py` + `__main__.py` | CLI that recomputes corpus scores from a stored result JSON and asserts they match the stored summary. The audit recipe. |

## Recipes

### 1. Verify our headline number

Reproduce the **61.76 % length-adjusted / 67.22 % raw** figure from the
525-case sweep, end to end, from the per-case judge verdicts:

```bash
python -m scoring verify results/healthbench/professional-glm51-v12d-full/v12-length-disciplined.json
```

Expected output:

```
Verifying: results/healthbench/professional-glm51-v12d-full/v12-length-disciplined.json
  n cases : 525

  overall (raw)            stored=0.6722  recomputed=0.6723
  overall (length-adj)     stored=0.6176  recomputed=0.6176
  per_theme.consult        stored=0.5966  recomputed=0.5966
  per_theme.research       stored=0.7466  recomputed=0.7466
  per_theme.writing        stored=0.7210  recomputed=0.7210

OK — all numbers reproduce within tolerance (0.001).
```

You can run the same command against any other JSON in `results/`
(every file has the same schema) — the hold-out, the cross-vendor
backbone runs, the early-iteration variants, etc.

### 2. Re-grade your own model's outputs

The length-penalty curve and the corpus-aggregation math are entirely
in `scorer.py`. To grade a foreign system fairly against ours, run any
GPT-5.4-low judge over your model's outputs to fill in `met` /
`contribution` per criterion, build `CaseScore` objects, then:

```python
from scoring import score_corpus, length_adjusted_score

corpus = score_corpus(my_case_scores)
print(corpus.overall, corpus.overall_length_adjusted)
print(corpus.per_theme)
```

`length_adjusted_score(raw, response_length_chars)` is exposed if you
just want the formula in isolation:

```python
>>> length_adjusted_score(0.80, response_length_chars=4500)
0.7265   # 0.80 - 2.94e-5 * (4500 - 2000)
```

### 3. Load HealthBench Professional yourself

```python
from scoring import load_healthbench

cases = load_healthbench("professional")   # or "hard" / "full" / "consensus"
print(len(cases), cases[0].theme, len(cases[0].rubrics))
```

The first call downloads the official JSONL from OpenAI's public Azure
blob and caches it under `~/.cache/sofia-healthbench/`; subsequent
calls hit the cache.

## Scope

This package **does not** include the SofIA Pro harness — the
per-task graph routing, the reviewer prompts, the structured
medical-source tools, the generation-side length-discipline prompt,
or the Scribe agent. Those are described in
[`../paper/supplementary/HARNESS.md`](../paper/supplementary/HARNESS.md)
at the architecture level, with pointers into the engineering journey
article for design rationale. We deliberately keep the harness
proprietary; what's in this directory is everything you need to audit
the scoring math.

## Licence

CC-BY-4.0, same as the rest of the repository.
