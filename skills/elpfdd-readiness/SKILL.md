---
name: elpfdd-readiness
description: >-
  EL-PFDD Readiness & Decision Assessment for patient-led rare-disease nonprofits
  deciding WHETHER and WHEN to run an Externally-Led Patient-Focused Drug Development
  (EL-PFDD) meeting with the FDA. Turns the leader's own self-ratings across five
  dimensions (need, community readiness, coalition, organizational capacity, funding)
  into a scored, NON-PRESCRIPTIVE snapshot - each framed as "you have this" / "you'd
  need to build this" - plus a go / build-first / hand-to-capacity-engine
  recommendation with reasons and TIERED next moves. Use whenever the user asks
  "should we do an EL-PFDD", "are we ready", "is it worth it", "should we run a PFDD
  meeting", or wants a go/no-go check before drafting an LOI. Proposes (never forces)
  a handoff to patient-org-capacity-engine when foundational capacity is thin. Scores
  are self-assessment - NOT an FDA metric and NOT validated; the meeting is NOT
  FDA-endorsed. Also a readiness pattern for any big capacity undertaking.
---

# EL-PFDD Readiness & Decision Assessment

Helps a patient-organization leader decide **whether and when** to run an EL-PFDD
meeting - the very first stage of the lifecycle (blueprint Stage 1). It turns the
leader's own self-ratings into a **non-prescriptive readiness snapshot** across five
dimensions and a **go / build-first / hand-to-capacity-engine** recommendation with
reasons and tiered next moves. It does not decide for the leader; it gives them a
structured, honest picture and options they choose from.

**Audience:** a patient-org leader - expert in their community, usually not a
scientist or engineer, small budget, high stakes. Write for them.

## What this is (and is not)

An EL-PFDD meeting is planned and hosted by a patient organization, modeled on FDA's
own PFDD process, about the **disease** - patient experiences, symptoms, and needs -
**not** any specific drug or product. FDA is explicit that an externally-led meeting
and its products are **not FDA-sponsored or FDA-endorsed**. Say this on the face of
every deliverable.

**Scores are a self-assessment, not a test.** The five dimension scores come from the
leader's own 0-4 ratings of plain-language statements. They are a *decision aid the
leader owns* - **NOT an FDA metric, NOT validated, and NOT a pass/fail**. There is no
threshold FDA recognizes; the bands ("you have this" / "you'd need to build this")
describe where the org stands, honestly, so the leader can decide.

## Integrity rules (non-negotiable)

1. **The score is the leader's, not a verdict.** Present it as a self-assessment
   snapshot the leader reviews and owns. Never present it as an FDA metric, a
   validated instrument, or a go/no-go the tool made for them.
2. **Non-prescriptive.** The recommendation is a proposal with reasons and TIERED
   options (lean / standard / comprehensive). The leader decides.
3. **The capacity-engine handoff is PROPOSED, never forced.** When foundational
   capacity (org capacity, funding) is thin, offer a handoff to
   `patient-org-capacity-engine` as one option alongside proceeding lean or waiting -
   the leader chooses.
4. **FDA's lean path is legitimate, not a compromise.** FDA states planning need not
   be resource-intensive; a thin-funding org still has a real, FDA-endorsed route
   (fold into an existing meeting, virtual, volunteer-run). Reflect this honestly in
   the funding dimension and the next moves (FDA PFDD/LOI guidance,
   media/152029; see SESSION_LEDGER.md).
5. **Caveats on the face of every artifact**, plus a reference to `SESSION_LEDGER.md`.
   Log any assumption (e.g. dimensions the leader skipped, a rating you inferred).
6. **Not medical, legal, or financial advice.** Point to professionals for the
   decisions that need them.

## The shared profile object

This skill reads and writes `elpfdd_project_profile.json` (blueprint 3):

- reads `org.name`, `org.disease`, `org.coalition_partners`, `org.maturity` (context
  only - never a substitute for the leader's own ratings).
- writes back a `readiness` key: per-dimension pct/band, overall, decision, reasons,
  and tiered next moves.

Use `load_profile()` / `save_profile(...)`. Never re-ask what the profile already
contains, but the self-ratings must come from the leader.

## Five readiness dimensions

Two are **foundational** (starred) - if either reads as "you'd need to build this",
the recommendation proposes building the foundation first:

1. **Identified need** - is there drug-development activity and a patient-voice gap?
2. **Community readiness** - can you reach and turn out a representative range?
3. **Coalition** - are there aligned partners to plan jointly (FDA encourages this)?
4. **Organizational capacity** *(foundational)* - staff/volunteer time and an owner?
5. **Funding outlook** *(foundational)* - a sponsor/grant path, or a viable lean plan?

Each dimension has 3 plain-language statements the leader rates 0 (not at all) to 4
(fully in place). Call `readiness_dimensions()` to see them.

## Helper functions (kernel.py - already loaded when this skill loads)

Run these in the **`python` tool**. For the deliverable figure, first load the
`figure-style` skill and call `apply_figure_style()` - the renderer uses its
`META_GREY`.

- `readiness_dimensions()` -> the five dimensions with their statements and
  have/build framing. Use it to collect the leader's ratings.
- `score_readiness(answers, synthetic=False)` -> per-dimension score/pct/band with
  have-or-build framing + overall. `answers` maps dimension key -> a single 0-4 number
  OR a list of 0-4 per-statement ratings. Missing dimensions are flagged, not guessed.
  **Leave `synthetic=False` for a real leader's self-assessment** so outputs are not
  falsely stamped SYNTHETIC; pass `synthetic=True` only for the demo/worked example.
  `render_readiness(...)` and `readiness_report(...)` reuse the caveat carried on the
  `scores` dict, so the label follows the data automatically.
- `recommend(scores)` -> `{decision, decision_label, reasons, next_moves}`. Decision
  is `go` | `build_first` | `hand_to_capacity_engine`; `next_moves` is tiered
  (lean/standard/comprehensive). The capacity-engine handoff is a PROPOSAL.
- `render_readiness(scores, profile=, recommendation=, out_path=)` -> `(fig, path)`.
  Radar snapshot with the have-threshold ring marked, points colored by band,
  foundational dimensions starred, and a synthetic/self-assessment caveat on its face.
- `readiness_report(scores, recommendation, profile=, out_path=)` -> a plain-language
  markdown report (snapshot table + recommendation + tiered next moves) with caveats
  and the ledger reference on its face.
- `load_profile(path=...)` / `save_profile(profile, scores=, recommendation=, path=)`
  -> read/write the shared profile JSON (writes the `readiness` key).

## Workflow

1. **Collect the leader's self-ratings.** Show `readiness_dimensions()` and have the
   leader rate each statement 0-4 (or rate each dimension as a whole). These are
   their judgments - do not fabricate them. If the leader skips a dimension, leave it
   unassessed (it is flagged, not guessed) and log that to the ledger.
2. **Score.** `sc = score_readiness(answers)`. Walk the leader through each
   dimension's band in have/build language - none is a pass or fail.
3. **Recommend.** `rec = recommend(sc)`. Present the decision as a proposal with its
   reasons. If it proposes a capacity-engine handoff, frame it as one option
   (alongside proceeding lean or waiting) - the leader decides.
4. **Snapshot + report.** Load `figure-style`, call `apply_figure_style()`, then
   `render_readiness(sc, profile, recommendation=rec)` and
   `readiness_report(sc, rec, profile)`. Show both.
5. **Write back + save.** `save_profile(profile, scores=sc, recommendation=rec)`, then
   `save_artifacts([...])` for the snapshot PNG and the report. Reference
   `SESSION_LEDGER.md` and log any assumptions.
6. **Frame as options.** Restate that the score is the leader's self-assessment, the
   recommendation is a proposal, and the next moves are tiered options they choose
   from. The meeting is not FDA-endorsed.

## Decision logic (transparent, not a black box)

- **hand_to_capacity_engine** - a *foundational* dimension (org capacity or funding)
  reads as "you'd need to build this". Building that base first sets an 18-24 month
  effort up to succeed. Proposed, never forced.
- **go** - overall >=67% and no dimension in the "build" band, with no foundational
  gaps. A strong footing to begin planning (draft the LOI, run `elpfdd-plan-budget`).
- **build_first** - in between: a few addressable gaps, no foundational hole.
  Strengthen them, then revisit the go decision.

The bands are self-assessment thresholds for a decision aid, not FDA criteria.

## Handoff to the rest of the suite

- **go** -> `elpfdd-plan-budget` (timeline + tiered budget), then the LOI drafter.
- **hand_to_capacity_engine** -> propose `patient-org-capacity-engine` to build the
  foundation, with the EL-PFDD as the target milestone; return to the Navigator once
  foundational capacity and a funding path are in place.

## Reuse beyond EL-PFDD

The readiness-scoring pattern (self-rated dimensions -> have/build snapshot ->
tiered, non-prescriptive recommendation) works for any big capacity undertaking - a
registry launch, a natural-history study, a biobank. Swap the dimensions and
statements; the framing and integrity rules hold.

## Worked example

A runnable SYNTHETIC example (fictional "Meridian Syndrome (MDS)" / Meridian
Alliance) is saved as artifacts: the readiness snapshot figure, the readiness report,
and the seeded profile. In that example the org has a strong identified need but thin
foundational capacity and funding, so the tool proposes building the foundation first
(a capacity-engine handoff) - one option the leader reviews, not a directive.
Everything is fictional and labeled *synthetic / illustrative - not real data*.
