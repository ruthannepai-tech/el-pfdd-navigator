---
name: elpfdd-plan-budget
description: >-
  EL-PFDD Project Plan & Budget Builder for patient-led rare-disease nonprofits
  planning an Externally-Led Patient-Focused Drug Development (EL-PFDD) meeting with
  the FDA. Builds an ~18-24 month milestone timeline (Gantt) mapped to the 11-stage
  EL-PFDD lifecycle and back-planned from the meeting date (LOI ~12 months prior), a
  milestone checklist, and a TIERED budget (lean / standard / comprehensive) with
  anchored illustrative cost ranges. Use whenever the user asks to "plan an EL-PFDD",
  "how long does an EL-PFDD take", "how much does a PFDD meeting cost", "build a
  timeline for our patient meeting", "budget for our FDA meeting", or mentions
  timeline / budget / milestones / Gantt / sponsorship sizing for an EL-PFDD or PFDD
  meeting. Also fits any patient-org capacity event needing a back-planned timeline
  plus tiered budget. Outputs are TIERED OPTIONS the leader reviews, never a
  prescription; costs are illustrative ranges, not quotes; the meeting is NOT
  FDA-endorsed.
---

# EL-PFDD Project Plan & Budget Builder

Helps a patient-organization leader size **how long** an EL-PFDD meeting takes and
**how much** it costs — as **tiered options they choose from**, not a prescription.
It produces a back-planned timeline, a milestone checklist, and a three-tier budget,
all grounded in FDA's own EL-PFDD planning guidance.

**Audience:** a patient-org leader — expert in their community, usually not a
scientist or engineer, small budget, high stakes. Write for them.

## What an EL-PFDD is (frame every output this way)

An EL-PFDD meeting is planned and hosted by a patient organization, modeled on FDA's
own PFDD process, about the **disease** — patient experiences, symptoms, and needs —
**not** about any specific drug or product. FDA is explicit that an externally-led
meeting and its products (surveys, reports) are **not FDA-sponsored or FDA-endorsed**.
Say this on the face of every deliverable.

**Two anchors, not one fixed lead time.** The *meeting date* is the back-planning
anchor for downstream deadlines (agenda lock, speakers, VOP report). But active
**build-out begins at FDA ACCEPTANCE** of the meeting request (t0) — the
LOI→acceptance gap varies with FDA's quarterly review cycle, so don't hard-code a
fixed lead time. If acceptance isn't known yet, the timeline estimates it ~3 months
after the LOI and flags that as an assumption to re-plan once FDA responds.

**Stories start early and run throughout.** Collecting patient/participant stories is
a cross-cutting workstream that begins at acceptance and runs to the meeting (feeding
testimonials and data collection) — it is not just speaker prep at the end. AV
planning (captioning, tech rehearsal, platform/vendor) runs for **all** formats;
story-telling coaching for speakers sits ~4–7 months out; and location selection &
event planning appear **only** for in-person or hybrid formats.

**FDA's honesty about resources (the reason Lean is real):** FDA states planning need
NOT be resource-intensive and discourages hiring event planners, consultants, or
scientific writers when resources are limited — begin early instead, and consider
folding the session into an existing annual meeting. So the **Lean tier is a
legitimate, FDA-endorsed path, not a compromise.** Reflect this honestly.

## Integrity rules (non-negotiable)

1. **Never invent a cost, date, or statistic as fact.** Costs are ILLUSTRATIVE
   RANGES anchored to disclosed real examples (e.g., a Phelan-McDermid EL-PFDD was
   reported by its sponsor as an ~$80,000 investment; others ran leaner by folding
   into existing events), each with a "your number will vary" caveat. Never present a
   single invented cost as fact.
2. **Tiered options, never a prescription.** Present lean / standard / comprehensive
   and let the leader choose. Timeline dates are planning defaults they can compress
   or extend.
   Present FDA-attributed guidance (e.g. "planning need not be resource-intensive")
   as **stated in the blueprint and pending re-verification against primary FDA
   sources** — not as settled fact — until the reviewer pass confirms it (see the
   `SESSION_LEDGER.md` open item).
3. **Caveats on the face of every artifact**, plus a reference to `SESSION_LEDGER.md`.
4. **Not financial, legal, or medical advice.** Point to professionals (accountant,
   grants advisor) for real budgeting.
5. **Log** any assumption you make (e.g., an assumed meeting date, a chosen tier) to
   the project `SESSION_LEDGER.md`.

## The shared profile object

This skill reads and writes `elpfdd_project_profile.json` (schema in the project
blueprint §3). Relevant fields:

- reads `org.name`, `org.disease`, `loi.meeting_date_target`,
  `loi.fda_acceptance_date`, `meeting.format`,
  `meeting.folded_into_existing_meeting` (a boolean you may add for the lean path),
  `budget.tier`.
- writes back `budget.tier`, `budget.total_estimate`, `loi.fda_acceptance_date`, and
  `outputs.plan_timeline` (meeting date, LOI date, acceptance date, milestones).

Use `load_profile()` / `save_profile(...)` (below). Never re-ask what the profile
already contains.

## Helper functions (kernel.py — already loaded when this skill loads)

Run these in the **`python` tool**. For deliverable figures, first load the
`figure-style` skill and call `apply_figure_style()` — the renderers use its
`META_GREY` and styling.

- `build_timeline(profile=None, meeting_date=None, acceptance_date=None)` -> dict with
  `meeting_date`, `loi_date`, `acceptance_date` (+ `acceptance_estimated` flag),
  `format`, `stages` (11-stage lifecycle), `workstreams` (cross-cutting + conditional),
  `milestones`, and `caveats`. Downstream deadlines back-plan from the meeting date;
  build-out stages/workstreams anchor to FDA acceptance (t0). Reads
  `loi.meeting_date_target`, `loi.fda_acceptance_date`, and `meeting.format`
  (`virtual|hybrid|in_person`). If the meeting date or acceptance date is unknown it
  assumes one and flags it in `caveats` — log that assumption to the ledger. In-person/
  hybrid formats add the location & event-planning workstream and milestone.
- `render_gantt(timeline, profile=None, out_path="elpfdd_timeline_gantt.png")` ->
  `(fig, path)`. Publication-grade Gantt colored by lifecycle phase, with LOI and
  MEETING marker lines and a synthetic/not-FDA-endorsed caption.
- `build_budget(profile=None, tier="standard")` -> dict with `line_items` (each
  tagged essential/optional, with a low-high range and a note), `total_low`,
  `total_high`, `tier_description`, and `caveat`. Pass `tier="all"` for all three.
- `render_budget_table(profile=None, tiers=(...), out_csv=..., out_fig=...)` ->
  `{"csv":..., "fig":...}`. CSV of all tiers with essential/optional tags and notes;
  optional comparison figure (range bars per tier with the ~$80k anchor marked).
- `milestone_checklist(timeline, profile=None)` -> markdown checklist with target
  dates (LOI, liaison, sponsors, survey, agenda, speakers, meeting, VOP report).
- `load_profile(path=...)` / `save_profile(profile, timeline=, budgets=, tier=, path=)`
  -> read/write the shared profile JSON.

## Workflow

1. **Load context.** `profile = load_profile()`. If empty or missing key fields
   (disease, meeting date, format), make reasonable defaults and note them; do not
   interrogate the leader — this skill is about sizing, not discovery.
2. **Timeline.** `tl = build_timeline(profile)`. Load `figure-style`, call
   `apply_figure_style()`, then `render_gantt(tl, profile)`. Show the leader the
   milestone checklist alongside it.
3. **Budget.** `render_budget_table(profile, out_fig="elpfdd_budget_tiers.png")`
   writes the 3-tier CSV + comparison figure. Walk the leader through the tiers,
   leading with Lean as a real FDA-endorsed option.
4. **Write back + save.** `save_profile(profile, timeline=tl, tier=<chosen>, budgets=build_budget(profile,"all"))`,
   then `save_artifacts([...])` for the Gantt PNG, budget CSV, budget figure, and
   checklist. Reference `SESSION_LEDGER.md` and log any assumptions.
5. **Frame as options.** Present tiers as a table the leader picks from. Restate that
   figures are illustrative ranges and the meeting is not FDA-endorsed.

## Tier definitions

- **Lean** — folded into an existing meeting, virtual, volunteer-run. FDA's
  "not resource-intensive" path; legitimate, not a compromise.
- **Standard** — standalone virtual or hybrid meeting with modest sponsorship.
- **Comprehensive** — in-person, multi-partner, professionally supported.

## Reuse beyond EL-PFDD

The back-planned-timeline + tiered-budget engine works for any patient-org capacity
event — a natural-history study kickoff, a registry launch, a scientific conference.
Swap the lifecycle stages and line items; the structure and integrity rules hold.
