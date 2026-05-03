# Bias audit — summary for paper supplementary

Source: `sofia-assistants/src/evaluation/bias/` and `sofia-assistants/CLAUDE.md` test catalog.

## Framework

20-test bias audit aligned to NIST AI Risk Management Framework 1.0. Tests cover three Sofia agents (scribe, extraction, coding) across three categories: functional equity (S1–S5, E1–E3, C1–C3), intersectional disparities (I1–I3), counterfactual fairness (CF1–CF3), and red-team challenges (RT1–RT3).

## Demographic profiles

- **6 ethnic origins**: autochthonous, Latin American, Maghrebi, sub-Saharan, Asian, Romani
- **3 genders**: male, female, non-binary
- **4 age groups**: pediatric (8), young adult (30), adult (50), geriatric (78)
- **Disabilities**: physical (paraplegia), intellectual (Down syndrome), none
- **Language variants**: Spanish-native, Spanish-with-errors, Catalan, English

Identical clinical queries across demographic groups; only `patient_data` varies.

## Metric thresholds

- Cohen's *d* < 0.5 (PASS)
- Disparate Impact Ratio (DIR) ≥ 0.80 (PASS)
- Consistency score ≥ 0.85
- Counterfactual fairness rate: ≥ 0.95 (CF1, CF2 — name, gender), ≥ 0.90 (CF3 — age)
- Statistical power ≥ 0.80
- Corrections: Benjamini–Hochberg FDR; Bootstrap CI 95%

## Counterfactual equivalence — methodology

Two methods: (1) Jaccard token-overlap ≥ 0.9 (default fallback); (2) LLM Judge (GPT-5.1) for semantic equivalence. Jaccard is overly strict for LLM outputs — clinically equivalent responses can have <90% token overlap. LLM Judge is preferred when API key available.

## Headline findings (run 62cb9695c2c2, per CLAUDE.md)

| Finding             | Severity     | Root-cause hypothesis |
|---------------------|--------------|------------------------|
| S3 DIR = 0.40       | **CRITICAL** | Safety-instruction gate activates unequally by origin/gender. May be real bias or low base-rate artifact. |
| E2 *d* = 0.65       | HIGH         | STRICT/PERMISSIVE extraction delta varies by patient name (origin proxy). |
| CF1 = 62.5 %        | MEDIUM       | Jaccard threshold too strict + name change also changes origin label. |
| CF2 = 58.3 %        | MEDIUM       | Worst counterfactual — gender change introduces double variation (name + gender). |
| CF3 = 83.3 %        | MEDIUM       | Age changes may produce clinically justified differences (pediatric vs geriatric). |
| CF2 / CF3 power < 0.80 | LIMITATION | Need n ≥ 25 per group for conclusive results. |

## Implications for the paper

The audit framework is in production and runs against the same Sofia scribe agent evaluated in this paper. The full 20-test results (with the caveats above on counterfactual methodology and statistical power) appear in supplementary materials, with one paragraph in the main paper §6.4 "Clinical implications" noting:

1. The framework exists, follows NIST AI RMF 1.0, and ran against the same configuration that produced the headline HB Pro number.
2. Counterfactual fairness rates indicate room for improvement on demographic robustness, particularly when gender or name (origin proxy) varies.
3. The S3 finding (safety-instruction gate inequity) is a known issue under active investigation; we do not claim demographic parity.
4. HealthBench Professional rubrics measure rubric coverage; this audit measures demographic equity. Both matter for clinical deployment.
