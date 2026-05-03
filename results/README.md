# Results — file layout

Every directory under `healthbench/` is one experiment / configuration.
Inside each:

| File | Contents |
|---|---|
| `<variant>.json` | Per-case scores + per-rubric breakdown for one prompt variant (e.g. `v12-length-disciplined.json`). The richest per-case file — has the model output, the judge's per-criterion grading, and the computed score. |
| `summary.json` | Aggregate scores for all variants in this directory: overall raw, overall length-adjusted, per-theme breakdowns, mean response length. |
| `run.log` | Stdout / stderr captured during the sweep. Useful for debugging timeouts, retry behaviour, and provider errors. |

Per-case checkpoint files (`_ckpt_*/` subdirectories) are intentionally
**excluded** from this repository — they duplicate the data already in
the variant JSONs and would 5× the repo size.

## Naming convention

Directory names follow `professional-<backbone>-<variant>-<slice>`:

- `professional-glm51-v12d-full/` → GLM 5.1 backbone, v12d harness, full 525-case sweep
- `professional-glm51-v12d-80-109/` → GLM 5.1 backbone, v12d harness, hold-out slice 80-109
- `professional-qwen36-27b-v12d-80-109/` → Qwen 3.6 27B backbone, v12d harness, slice 80-109
- `professional-glm51-v11-routed-50-79/` → GLM 5.1, v11 + task routing, slice 50-79
- `compare/` → earliest cross-vendor sweep (Claude / Gemini / Kimi / GPT-5.5 / Qwen / DeepSeek)
- `iterate/` and `iterate-real-*/` → HB Hard prompt-iteration sweeps from earlier in the project

The variant labels (`v0-baseline`, `v2-with-reasoning`, `v12-length-disciplined`, …) match
the sequence documented in
[`../articles/healthbench-journey.md`](../articles/healthbench-journey.md).

## Headline file

The number on the README is computed from
[`healthbench/professional-glm51-v12d-full/summary.json`](./healthbench/professional-glm51-v12d-full/summary.json)
(525 cases, GPT-5.4-low judge, length-adjusted: 61.76 %).

The hold-out comparison comes from
[`healthbench/professional-glm51-v12d-80-109/`](./healthbench/professional-glm51-v12d-80-109/).
