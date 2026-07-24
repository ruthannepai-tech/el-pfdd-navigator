---
name: voice-of-the-patient-report
description: Generate a Voice of the Patient (VOP) report for an Externally-Led Patient-Focused Drug Development (EL-PFDD) meeting from patient-voice-analysis outputs (themes, quotes, polling stats, figures), meeting metadata, and the shared elpfdd_project_profile.json. Produces an FDA-structured VOP report (executive summary; meeting overview; Topic 1 symptoms & daily-life impacts; Topic 2 treatment approaches & preferences; themes with quotes; polling results; conclusion/next steps; methodology & limitations), plus docket-filing guidance and a peer-review publication-adaptation path. Use whenever the user says "write the VOP report", "voice of the patient", "file with FDA", "submit to the docket", or "turn our EL-PFDD meeting into a report or paper". Downstream of patient-voice-analysis; hands off to paper-narrative / agentic-campaign-manuscript. The report is patient experience input, NOT FDA-endorsed, and any AI-assisted synthesis is labeled with a human-review checkpoint.
---

# Voice-of-the-Patient Report Generator

Turns the analyzed output of an EL-PFDD meeting into a **templated Voice of the Patient
(VOP) report** modeled on FDA's own VOP series, plus **docket-filing guidance** and a
**publication-adaptation path**. This is the report-out stage (blueprint Stage 11) of the
EL-PFDD Navigator suite.

**Audience:** a patient-organization leader — expert in their community, usually not a
scientist. Present outputs as options to review, never as a prescription. The leader decides.

## Non-negotiables (inherited from the project CLAUDE.md)

- The report is **patient experience input, not an FDA document** — not FDA-endorsed or
  FDA-sponsored. It is about the **disease and lived experience, not any product**. `render_report`
  stamps this disclaimer on the face of every report; keep it.
- **Label all AI-assisted synthesis** as computational — never as a clinical or validated
  finding. Themes coded with AI carry an "(AI-generated)" tag and the report carries a
  **human-review checkpoint** that blocks filing until a named human has reviewed. Do not
  remove either.
- **Never invent** a quote, statistic, date, theme, or citation. Every quote and number must
  come from the analysis input (the patient-voice-analysis skill's output). If a field is
  missing, leave the placeholder and note it in `SESSION_LEDGER.md` — do not fabricate.
- Not medical, legal, or financial advice; deidentify quotes; protect participant privacy and
  consent. Every deliverable references `SESSION_LEDGER.md` and carries its caveats on its face.

## Inputs

1. **`profile`** — the shared `elpfdd_project_profile.json` (blueprint §3). Reads
   `org`, `meeting`, and writes results back under `outputs.vop_report` /
   `outputs.docket_submission` / `outputs.publication`.
2. **`analysis`** — the patient-voice-analysis output dict (blueprint §4.2). Call
   `vop_analysis_schema()` to see the exact expected shape: `meta`, `themes` (each with
   `topic` = `topic1|topic2`, `frequency`, `representative_quotes`, `ai_generated`), `polls`,
   `figures`, and a `review` block (`human_reviewed`, `reviewer`, `date`).

If you only have raw meeting materials (transcript, poll CSVs, docket comments) and no
analysis yet, **run the `patient-voice-analysis` skill first** — this skill consumes its
output, it does not do the coding itself.

## Workflow

The helpers below are auto-loaded into your kernel when this skill loads (`kernel.py`).

0. **Bridge from patient-voice-analysis** — if your inputs are that skill's raw outputs
   (the long-format coded table + `poll_stats()` dict), convert them first:
   `analysis = analysis_from_pv(reviewed_coded_df, poll_stats=ps, review={"human_reviewed": True, "reviewer": "<name>", "date": "<YYYY-MM-DD>"})`.
   This collapses the analysis skill's five codebook topics to the two FDA VOP topics
   (symptoms/daily-life → topic1; treatment/unmet-needs → topic2; pass `topic_map=` to
   override), computes per-theme frequency and percent, and packs de-identified quotes.
   **Pass the REVIEWED table** (output of `mark_reviewed`), not the UNREVIEWED coding.
   If you already have an analysis dict in the `vop_analysis_schema()` shape, skip this.

1. **Assemble** — `sections = assemble_vop(profile, analysis)` returns an ordered dict
   `{section_title: markdown}` covering all eight FDA VOP sections. AI-generated themes are
   tagged; the human-review status is surfaced in the executive summary and methodology.
2. **Human-review checkpoint** — before rendering for filing, confirm a named human has
   reviewed the AI-assisted themes and quotes for accuracy and de-identification. Set
   `analysis["review"] = {"human_reviewed": True, "reviewer": "<name>", "date": "<YYYY-MM-DD>"}`.
   If not reviewed, the report renders with a visible "REVIEW PENDING — do not file" banner.
3. **Render** — `render_report(sections, profile=profile, out_path="vop_report.md", fmt="md")`
   (or `fmt="html"`). Returns the path. Save it with `save_artifacts`. For PDF, convert the
   HTML/Markdown with the environment's available tool (e.g. pandoc/weasyprint); if none is
   available, Markdown or HTML is an acceptable deliverable.
4. **Docket guidance** — `docket_checklist(profile)` returns an ordered list of filing steps
   (confirm docket number on Regulations.gov, assemble the package, submit, notify the FDA
   liaison / patientfocused@fda.hhs.gov, log receipts). Present as a checklist the leader
   works through.
5. **Publication path** — `publication_path()` returns the VOP→manuscript section mapping and
   the hand-off to `paper-narrative` / `agentic-campaign-manuscript` (draft + render to DOCX)
   and `synthetic-peer-review` (review before submission). Offer this as an optional next step.
6. **Write back + ledger** — record the artifact paths under `profile["outputs"]` and log any
   assumptions, missing fields, or the review status to `SESSION_LEDGER.md`.

## Tiered options for the leader

Frame the report-out as options, not a single path:

- **Lean** — Markdown VOP report + the docket checklist, self-filed. FDA states planning need
  not be resource-intensive; a clean Markdown/PDF report filed to the docket is a complete,
  legitimate deliverable.
- **Standard** — HTML/PDF VOP report with embedded figures + docket filing + a short
  community-facing summary.
- **Comprehensive** — the above plus the peer-reviewed manuscript adaptation
  (`publication_path()` → paper skills) for lasting reach.

## Report structure (fixed FDA VOP order)

`assemble_vop` always emits these sections in this order:

1. Executive summary
2. Meeting overview
3. Topic 1: Symptoms and daily-life impacts
4. Topic 2: Treatment approaches and preferences
5. Themes with representative quotes
6. Polling results
7. Conclusion and next steps
8. Methodology and limitations

## Provenance & reproducibility

The `kernel.py` helpers are deterministic (no AI calls inside — the AI-assisted coding
happens upstream in patient-voice-analysis and is labeled there). Ship the report alongside
the analysis artifacts and the profile so the chain is reproducible. A runnable synthetic
worked example (fictional "Meridian Syndrome") is in `examples/`.
