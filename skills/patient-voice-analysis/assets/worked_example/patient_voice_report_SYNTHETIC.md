# Patient-Voice Analysis — Worked Example (SYNTHETIC)
## Meridian Syndrome (MDS) EL-PFDD meeting · Meridian Alliance

> **SYNTHETIC / ILLUSTRATIVE — NOT REAL PATIENT DATA.** Meridian Syndrome, the
> Meridian Alliance, and the MDS Family Foundation are fictional. Every name,
> quote, and number below is invented to demonstrate the pipeline.
>
> **AI-GENERATED CODING.** Themes were assigned by an LLM against a codebook and
> are labeled *computational / AI-generated — not a validated clinical finding*.
> They passed an (illustrative) human-review checkpoint. Polling figures are
> **descriptive statistics only** on a convenience sample — not evidence of
> efficacy, prevalence, or a powered study.
>
> This deliverable references the project **SESSION_LEDGER.md**. Not medical,
> legal, or financial advice. The meeting is about the disease, not any product,
> and is **not FDA-endorsed**.

## Inputs
- **18** patient/caregiver testimonials (synthetic).
- **62** live-poll respondents (synthetic; 31 patients, 31 caregivers).

## Method (reproducible)
`patient-voice-analysis` Tier 2 pipeline: `build_codebook()` → `code_testimonials()`
(LLM-assisted, review-gated) → `mark_reviewed()` → `theme_frequency()` /
`poll_stats()` → `theme_figures()`. Codebook: 5 topics, 32 codes. See kernel.py.

## Headline signals (illustrative)
- **Most burdensome symptom:** Muscle weakness (24 of 62; 39%).
- **Symptom themes in testimonials:** muscle weakness led (5 of 18), followed by swallowing and mobility loss.
- **Treatment priorities:** patients/caregivers weighted *reducing daily symptoms* and *slowing progression* above *cure*.
- **Route preference:** 55% preferred oral/at-home administration over infusion at a center.
- **Trial willingness:** 56% "Yes" and 32% "Maybe" — access/cost cited as the barrier, not willingness.

## Outputs (feed the VOP report skill)
| File | What it is |
|---|---|
| coded_testimonials_SYNTHETIC.csv | Coded dataset (long format; code, evidence, ai_label, review_status) |
| theme_frequency_SYNTHETIC.csv | Theme frequency table (n testimonials per code, by topic) |
| poll_freq_*_SYNTHETIC.csv | Per-question polling frequencies (count, percent) |
| poll_crosstab_route_by_role_SYNTHETIC.csv | Route preference × role cross-tab |
| patient_voice_synthesis_SYNTHETIC.png | 4-panel synthesis figure |

## Limitations
Small convenience sample; AI-coding is a first pass requiring qualified human
review before any external use; no weighting for representativeness. Report
counts alongside percentages and frame as qualitative signal.
