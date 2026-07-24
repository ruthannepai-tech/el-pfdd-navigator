---
name: elpfdd-loi-drafter
description: >-
  LOI & FDA Correspondence Drafter for patient-led rare-disease nonprofits securing an
  Externally-Led Patient-Focused Drug Development (EL-PFDD) meeting with the FDA. Produces
  a ~3-page Letter of Intent DRAFT to FDA's specified structure (the value of the patient
  input in the drug-development context + the meeting-plan details), a submission checklist
  (email to patientfocused@fda.hhs.gov ~1 year before the meeting, quarterly FDA review,
  liaison assignment, and that an LOI does NOT guarantee a meeting or FDA participation), a
  public-transparency acknowledgment, and templates for follow-up correspondence with the
  assigned FDA liaison. Use whenever the user says "write the LOI", "letter of intent",
  "write to FDA", "secure a date", "request an EL-PFDD meeting", "email FDA about our
  meeting", or asks how to submit or follow up with FDA's PFDD staff. The LOI draft is an
  AI-drafted STARTING POINT the leader must edit and own; it carries a human-review
  checkpoint; the meeting and its outputs are NOT FDA-endorsed.
---

# LOI & FDA Correspondence Drafter

Helps a patient-organization leader take the formal step of **asking FDA to hold an
EL-PFDD meeting** on their disease. It drafts the Letter of Intent (LOI), a submission
checklist, and follow-up correspondence templates for the assigned FDA liaison - all as
**a starting point the leader edits and owns**, never a finished or prescriptive letter.

**Audience:** a patient-org leader - expert in their community, usually not a scientist or
a lawyer. Write for them. This skill is part of the **EL-PFDD Navigator** suite and
reads/writes the shared `elpfdd_project_profile.json`.

## What the LOI is (frame every output this way)

The LOI is the formal request to FDA to host an EL-PFDD meeting, modeled on FDA's own PFDD
process. It is **brief**, submitted **~1 year before the anticipated meeting date**, to
**patientfocused@fda.hhs.gov**, and it communicates two things: (1) the **value of the
patient input in the drug-development context** for the disease, and (2) the **key details
of the meeting plan**. FDA reviews LOIs on a **quarterly schedule**; once reviewed, the org
is assigned a **CDER PFDD Staff liaison** as its primary point of contact.

An LOI **does not guarantee** that a meeting will be held or that FDA will participate - FDA
decides its level of participation case by case. The meeting and its products are **not
FDA-sponsored or FDA-endorsed**. Say this on the face of every deliverable.

**Page-length nuance (so the leader isn't surprised):** FDA's current *Planning an EL-PFDD
Meeting* webpage describes a brief LOI of about **3 pages**; older LOI guidance referenced
about **5 pages**. This skill targets ~3 pages and flags the discrepancy - the leader
should confirm the current expectation on FDA's website (verified per blueprint 9 /
`SESSION_LEDGER.md`).

## Integrity rules (non-negotiable)

1. **AI-drafted, human-owned.** The LOI is a computational first draft. It carries an
   AI-DRAFTED banner and a **human-review checkpoint**: a named person at the org must
   review, correct, and OWN every claim, date, and number before it is sent. Never present
   the draft as final or as ready to submit as-is.
2. **Never invent a statistic, date, or citation.** Section 3 (value in the
   drug-development context) needs SOURCED disease-burden and drug-development facts - pull
   them from the disease-landscape / literature skills, do not fabricate. The draft leaves
   `[bracketed]` placeholders exactly where the leader must supply sourced content.
3. **Not legal advice.** Point the leader to their own counsel / FDA's published guidance
   for anything binding. FDA-process facts here are verified per blueprint 9; present them
   as verified, not as pending.
4. **Not FDA-endorsed; no guarantee.** State on every artifact that the meeting/outputs are
   not FDA-endorsed and that an LOI does not guarantee a meeting or FDA participation.
5. **Log** assumptions, placeholders left open, and the review status to `SESSION_LEDGER.md`.

## The shared profile object

Reads and writes `elpfdd_project_profile.json` (blueprint 3):

- **reads** `org.name`, `org.disease`, `org.coalition_partners`,
  `loi.meeting_date_target`, `meeting.format`, `meeting.topics`, `meeting.moderator`.
- **writes back** `loi.status`, `loi.fda_email`, and `outputs.loi_draft`
  (draft path, checklist path, `ai_drafted`, `human_reviewed`, `not_fda_endorsed`).

Use `load_profile()` / `save_loi(...)` below. Never re-ask what the profile already contains.

## Helper functions (kernel.py - auto-loaded when this skill loads)

Run these in the **`python` tool**.

- `loi_structure()` -> the ordered FDA LOI section list, each with what FDA wants and
  drafting guidance (organization & contact; purpose; value in the drug-development
  context; meeting plan; collaboration; capacity; public-transparency acknowledgment).
- `draft_loi(profile=None, out_path=None)` -> the ~3-page markdown LOI DRAFT (AI-labeled,
  with the not-FDA-endorsed and page-length notes stamped on its face). Fills profile
  fields and leaves `[bracketed]` placeholders where sourced content is required.
- `submission_checklist(profile=None)` -> markdown checklist covering human review, timing
  (~1 year out), the email to `patientfocused@fda.hhs.gov`, the quarterly-review
  expectation, liaison assignment, transparency, and that an LOI is no guarantee.
- `liaison_followup_templates()` -> dict of AI-drafted email templates (post-submission
  acknowledgment, intro to the assigned liaison, planning update, agenda/participation
  confirm, post-meeting report notice).
- `load_profile(path=...)` / `save_loi(profile, draft_path=, checklist_path=, status=, path=)`
  -> read/write the shared profile JSON.

## Workflow

1. **Load context.** `profile = load_profile()`. If key fields are missing, use reasonable
   defaults and note them - this skill drafts, it does not run a discovery interview.
2. **Draft.** `text = draft_loi(profile, out_path="elpfdd_loi_draft.md")`. Show the leader
   the draft and point out every `[bracketed]` placeholder they must fill with SOURCED
   content (especially Section 3).
3. **Human-review checkpoint.** Tell the leader plainly: this is an AI-drafted starting
   point; a named person must review and own it before it goes to FDA. Do not mark it
   reviewed for them.
4. **Checklist.** `submission_checklist(profile)` - walk them through it as the steps to
   submit and what to expect from FDA (quarterly review, liaison).
5. **Follow-up templates.** Offer `liaison_followup_templates()` for correspondence once a
   liaison is assigned.
6. **Write back + save.** `save_loi(profile, draft_path=..., checklist_path=...)`, then
   `save_artifacts([...])` for the draft (md, and PDF if a converter is available) and
   checklist. Reference `SESSION_LEDGER.md` and log assumptions and open placeholders.

## Tiered options for the leader

Frame the correspondence work as options, not a single path:

- **Lean** - the Markdown LOI draft + the submission checklist, self-edited and self-filed.
  FDA states planning need not be resource-intensive; a clean, sourced ~3-page LOI the
  leader owns is a complete, legitimate submission.
- **Standard** - the above plus a PDF LOI and the full set of liaison follow-up templates
  ready to adapt.
- **Comprehensive** - the above plus a review pass by the org's own counsel / advisors and
  coordination of the LOI's Section 3 with the disease-landscape and funding skills so the
  drug-development rationale and coalition/sponsor story are aligned before submission.

## Reuse beyond EL-PFDD

The structured, verified, human-owned agency-correspondence pattern (draft to a fixed
structure, leave sourced placeholders, checklist + follow-up templates, AI-drafted/
human-review labeling) transfers to other FDA letters - e.g., Letters of Support - though
the LOI content itself is EL-PFDD-specific.
