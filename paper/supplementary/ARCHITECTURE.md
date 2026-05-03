# Paper architecture (B1 output, locked)

**Title:** Beating ChatGPT for Clinicians on HealthBench Professional: A 525-Case Evaluation of an Open-Weight Clinical AI System

**Author:** Enrique Alcázar Garzás (Omniloy)

**Target preprints:** arXiv (cs.CL, cross-listed cs.LG / cs.AI) + medRxiv (Medical Informatics)

**Output formats:** LaTeX → PDF (arXiv) and PDF (medRxiv).

**Citation format:** APA 7.0 (preprint phase). Convert to Vancouver if re-targeting NEJM AI / npj Digital Medicine.

**Length budget:** ~7,500 words main text; appendices uncapped.

| § | Section | Words | Subsections | Lead claim | Key citations |
|---|---------|------:|-------------|------------|---------------|
| Abstract | 250 | structured (Background / Methods / Results / Conclusions) | 61.76 % HA, +2.76 pp over CGfC, hold-out validates | OpenAI 2026; Arora 2025 |
| 1 | Introduction | 700 | Clinical motivation; landscape; benchmark; contributions | Open-weight with engineered harness can lead the leaderboard | Singhal 2023; Saab 2024; Arora 2025; Vishwanath 2025 |
| 2 | Related Work | 600 | (a) HealthBench family + 3rd-party; (b) Judge methodology + biases; (c) Tool/RAG medical agents; (d) Open-weight clinical AI | Sofia is at the intersection of these four streams | Arora 2025; OpenAI 2026; Ravichandran 2026; Vishwanath 2025; Zheng 2023; Panickssery 2024; Wataoka 2024; Saito 2023; Dubois 2024; Zakka 2024; Tang 2024; Xiong 2024; Saab 2024; Singhal 2023, 2025; Toma 2023; Chen 2023; Maharjan 2024; Van Veen 2024 |
| 3 | System Description | 1,200 | (a) Architecture overview; (b) **Backbone + clinical adaptation [DISCLOSURE]**; (c) Eight harness components | The system is reproducible at the harness level | none (system description) |
| 4 | Evaluation Methodology | 800 | (a) HB Pro dataset; (b) Judge + length penalty; (c) Sample size; (d) Comparators; (e) Hold-out validation | Paper-faithful methodology, n=1 explicitly disclosed | OpenAI 2026; Arora 2025; Dubois 2024 |
| 5 | Results | 1,500 | 5.1 Headline; 5.2 Hold-out; 5.3 Cross-vendor; 5.4 Iteration trajectory; 5.5 Cost / parameter footprint | +2.76 pp on overall, +4.35 on consult, +1.84 pp HIGHER on hold-out | OpenAI 2026; Vishwanath 2025; Ravichandran 2026 |
| 6 | Discussion | 1,500 | 6.1 What the result demonstrates; 6.2 Vertical-moat question; 6.3 Methodological caveats (judge self-pref, length calibration, n=1, stratified sampling); 6.4 Clinical implications + bias audit teaser | The harness + adaptation thesis; honest caveats; bias audit acknowledgement | Wataoka 2024; Panickssery 2024; Dubois 2024; Singhal 2023; Vishwanath 2025 |
| 7 | Limitations | 400 | bullet-style: judge, n=1, English bias, stratified sampling, no prospective trial, comparator estimates | Honest enumeration | OpenAI 2026 |
| 8 | Conclusion | 250 | Restate contributions, future work | Engineering closes the gap; clinical adaptation lifts the ceiling | (none new) |

**Front matter:** Title, single-author affiliation, abstract, keywords, JEL/ACM/MeSH codes (TBD on submission).

**Back matter:**
- Acknowledgements (none — sole author)
- Author contributions
- Competing interests
- Funding statement
- Data availability statement
- Code availability statement
- Ethics statement
- AI-disclosure statement
- References

**Appendices (Supplementary Materials, no word cap):**
- A. System prompts — V12_PRO_MODE, all five task reviewers, slim universal block
- B. Tool wrapper details and curated specialty-society allow-list
- C. 18 worked examples with case IDs and rubric anchors
- D. Per-case results CSV (525 rows): case ID, theme, raw score, length-adjusted score, response length, latency
- E. Cross-vendor sweep raw data
- F. Bias audit (NIST AI RMF) summary + headline findings
- G. Hold-out 80–109 per-case scores
- H. Reproducibility statement

**Figure plan (4 main + 1 supplementary):**

| Fig | Type | Anchored to | Data |
|-----|------|-------------|------|
| 1 | Bar chart, length-adjusted HB Pro scores | §5.1 | Sofia 61.76 highlighted vs CGfC 59.0, GPT-5.4, GPT-5.5, Claude Opus 4.7, Gemini 3.1 Pro, OpenEvidence (est.), UpToDate Expert AI (est.), physician baseline |
| 2 | Line chart, iteration trajectory | §5.4 | v0 (38.8) → v2 (59.7 on 30-case) → v11+routing (49.3 on 50-79) → v12 (51.8) → v12b (58.1) → v12d (61.76 full / 63.6 hold-out) |
| 3 | Grouped bar, per-theme breakdown | §5.1 | Sofia vs CGfC, length-adj, three themes |
| 4 | Scatter, cost-vs-accuracy | §5.5 | Sofia, GPT-5.4 base, GPT-5.5, Claude, Gemini, OpenEvidence (est.), UpToDate (est.), CGfC |
| S1 (suppl.) | Bar chart, hold-out vs full sweep | §5.2 / Appendix G | n=30 (80–109) vs n=525 |

**Drafting order (dependency-driven):**
1. §3 System Description (has disclosure sentence)
2. §4 Methodology
3. §5 Results
4. §2 Related Work
5. §6 Discussion
6. §7 Limitations + §8 Conclusion
7. §1 Introduction
8. Abstract

**Style profile (calibrated against existing docs in this repo):**
- *Tone:* confident, precise, occasional dry wit. Style profile drawn from `sofia-assistants/docs/beating-chatgpt-for-clinicians.md` and `healthbench-journey.md`.
- *Sentence rhythm:* mix of short declarative claims with mid-length explanatory sentences. Avoid uniform paragraph lengths.
- *Hedge language:* hedge where the data is honestly uncertain (n=1, judge bias, stratified sampling); do not hedge where the data is clear (the headline number).
- *Anti-patterns:* no "delve / showcase / pivotal / leverage / robust"; no throat-clearing openers ("In recent years…"); avoid em-dash overuse; vary sentence openings.
- *Quantitative anchoring:* every paragraph in §5 anchors to a number from `_artifacts/TABLES.md` or to a figure.
