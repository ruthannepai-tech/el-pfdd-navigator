---
name: patient-voice-analysis
description: |
  Analyze patient-voice data from an EL-PFDD meeting or any patient-community input — testimonials, transcripts, live-poll results, docket comments, survey open-ends. Produces a coded dataset, theme-frequency tables, descriptive polling statistics (frequencies and cross-tabs), and synthesis figures that feed a Voice-of-the-Patient report. Two tiers: Tier 1 ships a codebook template, coding spreadsheet, and plain-language thematic-analysis guide (no compute); Tier 2 runs LLM-assisted coding against the codebook with a mandatory human-review checkpoint, then computes stats and figures. Use whenever the user wants to "analyze testimonials", "code the transcript", "what themes came out of the meeting", "polling results", "docket comments", "survey open-ends", "symptom burden", or "treatment preferences" — even without the words qualitative coding. Every AI-assigned code is labeled AI-generated, never a validated clinical finding.
---

# Patient-Voice Data Analysis (tiered)

Turns patient/caregiver testimonials, transcripts, live-poll results, and docket
comments into a **coded dataset, theme-frequency tables, polling statistics, and
synthesis figures** — the analysis inputs a Voice-of-the-Patient report needs.

Built for a patient-organization leader (expert in their community, usually not a
scientist). It is part of the **EL-PFDD Navigator** suite and reads/writes the
shared `elpfdd_project_profile.json`.

## Non-negotiables (project integrity rules)
- **AI coding is labeled AI-generated, always.** Every code assigned by the LLM
  carries `ai_label` and starts `review_status = UNREVIEWED`. It is a
  *computational first pass*, never a validated clinical or experimental finding.
  A **human-review checkpoint** (`mark_reviewed`) stands between coding and any
  downstream use — do not skip it, and do not present unreviewed codes as results.
- **Polling output is descriptive statistics** on whoever answered — frequencies
  and cross-tabs, not prevalence, efficacy, or a powered study. With small N,
  report counts alongside percentages and say so.
- **Not medical/legal/financial advice.** Protect consent and privacy — only
  quote people who agreed; de-identify where asked. The meeting is about the
  disease, not any product, and is **not FDA-endorsed**.
- Every deliverable references **SESSION_LEDGER.md** and carries caveats on its face.

## Two tiers — offer both as options; the leader chooses

### Tier 1 — templates + how-to (no compute)
For a small community or a leader who wants to code by hand. Point them to the
bundled assets (in this skill's `assets/`):
- `codebook_template.csv` — the editable coding contract: 5 topics
  (symptoms, daily-life impacts, treatment experiences, unmet needs, treatment
  preferences), 32 starter codes. They add/remove codes for their disease.
- `coding_spreadsheet_template.csv` — one row per idea found (testimonial ID,
  quote, topic, code, coder initials).
- `thematic_analysis_guide.md` — plain-language walkthrough (topic buckets,
  two-coder reconciliation, counts-not-conclusions honesty rules).

No code needed. The codebook and spreadsheet built here plug straight into Tier 2.

### Tier 2 — automated pipeline (LLM-assisted, review-gated)
The sidecar `kernel.py` auto-loads on `skill({skill:"patient-voice-analysis"})`.
Run in the `python` tool. Standard sequence:

```python
cb = build_codebook()                      # or build_codebook(["symptoms","unmet_needs"])
# --- review/edit cb before coding: it is the analysis contract ---
coded = code_testimonials(texts, cb, ids=..., speaker_types=...)   # LLM, UNREVIEWED
# === HUMAN-REVIEW CHECKPOINT: a person reads the evidence spans here ===
reviewed = mark_reviewed(coded, reviewer="<name>", drop_codes=[("T05","SYM_PAIN")])
tf   = theme_frequency(reviewed)           # n testimonials per code, by topic
ps   = poll_stats(poll_df, id_col="respondent_id", group_col="role")  # freqs + cross-tabs
figs = theme_figures(theme_freq=tf, poll=ps, outdir="pv_figures")
```

Then **`save_artifacts`** the coded dataset, theme table, polling stats, and
figures; embed figures inline; summarize headline counts (with percentages) in
your reply. For deliverable figures, load `figure-style` and
`apply_figure_style()` first.

## Helper reference (`kernel.py`)
- `build_codebook(topics=None)` → DataFrame (topic, code, label, definition). The
  analysis contract; edit before coding.
- `code_testimonials(texts, codebook, ids=None, speaker_types=None, model=None)`
  → long-format coded DataFrame (one row per assigned code) with `evidence`,
  `ai_label`, `review_status="UNREVIEWED"`. LLM-assisted; prints the review
  checkpoint banner. Uses `host.reasoning_model()` by default.
- `mark_reviewed(coded, reviewer=None, drop_codes=None)` → the review gate; sets
  `review_status` and drops reviewer-rejected `(testimonial_id, code)` pairs.
- `theme_frequency(coded)` → per-code count of distinct testimonials, by topic.
- `poll_stats(df, id_col=None, group_col=None)` → `{n, frequencies:{col:df},
  crosstabs:{col:df}}`. Frequencies carry count + percent; cross-tabs by group.
- `theme_figures(theme_freq=None, poll=None, outdir=..., title_prefix=...)` →
  list of PNG paths (theme frequency per topic, poll frequency per question).

## Output contract (feeds the Voice-of-the-Patient report skill)
The VOP report generator consumes these, written under
`elpfdd_project_profile.json → outputs.patient_voice_analysis`:
- **coded_dataset** — long-format CSV: `testimonial_id, speaker_type, topic,
  code, label, evidence, ai_label, review_status`.
- **theme_frequency** — CSV: `topic, code, label, n_testimonials`.
- **polling_stats** — per-question frequency CSVs (`<col>, count, percent`) and
  cross-tab CSVs.
- **figures** — synthesis PNGs (theme frequency, symptom burden, treatment
  preferences).
- **review_status** — the reviewer + date string from `mark_reviewed`.
- **provenance** — model used, that data may be synthetic, and that coding is
  AI-assisted and not validated.

## Worked example
`assets/worked_example/` bundles the full Tier-2 run on SYNTHETIC Meridian
Syndrome data (18 testimonials + 62 live-poll responses): the raw testimonials
and live-poll CSVs, the coded dataset, the theme-frequency table, per-question
polling stats + a cross-tab, the seeded `elpfdd_project_profile.json`, and the
worked-example report. The synthesis PNGs are reproducible from that data — run
`theme_figures(theme_freq, poll)` on the bundled CSVs to regenerate them (each
figure carries the AI-assisted / not-validated caveat on its face). Everything
here is fictional and labeled *synthetic / illustrative — not real patient data*.

## Notes
- Small samples (N<15–20): report counts, not just percentages; frame as
  qualitative signal, not evidence of efficacy or prevalence.
- Reuse: works on any patient-community qualitative + polling data — surveys,
  interviews, registry free-text, community forums. (Compare `eoe-survey-analysis`
  for a Google-Forms-specific survey pipeline.)
