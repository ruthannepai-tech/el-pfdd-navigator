---
name: elpfdd-funding-industry
description: >-
  Funding & Industry-Engagement Strategy for a patient-led nonprofit funding an
  Externally-Led Patient-Focused Drug Development (EL-PFDD) meeting. Sizes the
  external-funding ask against the budget need (from elpfdd-plan-budget's
  profile['budget']) and returns a TIERED funding strategy, a sponsor-prospect map
  (industry / foundations / grants / community, as a table + figure), editable
  outreach templates, a sponsorship-liaison playbook, and INDEPENDENCE GUARDRAILS as
  explicit policy language (sponsors may fund but do NOT shape the patient input,
  agenda, speaker selection, or report). Use whenever the user asks about "sponsors",
  "how do we fund the meeting", "industry engagement", "grants", "sponsorship", "keep
  sponsors from influencing the meeting", or an "independence policy" for an EL-PFDD or
  PFDD meeting; also fits sponsorship for any patient-org event. Prospect names are
  SYNTHETIC placeholders, never real companies. Outputs are TIERED OPTIONS the leader
  reviews; not financial/legal advice; not FDA-endorsed.
---

# Funding & Industry-Engagement Strategy

Helps a patient-organization leader answer **"how do we pay for this, and how do we
keep sponsors from shaping it?"** It sizes the external-funding need against the
budget, maps who might fund the meeting, drafts the outreach, and writes the
**independence guardrails** as explicit policy language — all as **tiered options the
leader chooses from**, never a prescription.

**Audience:** a patient-org leader — expert in their community, usually not a
scientist or a fundraiser. Write for them.

## What an EL-PFDD is (frame every output this way)

An EL-PFDD meeting is planned and hosted by a patient organization, modeled on FDA's
own PFDD process, about the **disease** — patient experiences, symptoms, and needs —
**not** about any specific drug or product. FDA is explicit that an externally-led
meeting and its products are **not FDA-sponsored or FDA-endorsed**. Say this on the
face of every deliverable. Sponsorship never changes it: a sponsor's dollars do not
buy a say in the meeting, and no sponsor product is promoted.

## The independence principle (the load-bearing idea)

Sponsors may **fund** the meeting; they do **not shape** it. This is not just good
practice — it is what makes the patient voice credible to FDA and the community. It
is grounded in a **disclosed real example**: a Phelan-McDermid EL-PFDD Voice-of-the-
Patient report stated that its named sponsors *"did not have any input in design,
planning, coordination, or execution of the meeting or in the writing of this
report"* (CureSHANK PMS VOP report; verified 2026-07-24 — see `SESSION_LEDGER.md`).
The `independence_policy()` helper turns that principle into ready-to-adapt clauses.

## Integrity rules (non-negotiable)

1. **Never name or imply a real company as a sponsor.** Prospects are **types and
   channels** (e.g. "disease-area gene-therapy developer", "rare-disease
   foundation", "public grant program"). The worked example uses fictional
   placeholders ("Gene-therapy developer A (synthetic)"). Do not slot a real company
   name into a prospect map.
2. **Never invent a cost, ratio, or statistic as fact.** Funding-share ratios (how
   much of each tier needs external money) are **planning heuristics**, not sourced
   figures. Only the ~$80,000 whole-meeting scale is anchored to a disclosed real
   example; every figure carries a "your number will vary" caveat.
3. **Independence guardrails on the face of every funding deliverable**, plus a
   reference to `SESSION_LEDGER.md`.
4. **Not financial or legal advice.** Point the leader to a grants advisor and, for
   sponsorship agreements and conflict-of-interest rules, to counsel.
5. **Tiered options, never a prescription.** The funding strategy scales with the
   budget tier the leader chose; present it as options they adjust.
6. **Log** any assumption (assumed budget tier, assumed sponsors, chosen liaison) to
   the project `SESSION_LEDGER.md`.

## The shared profile object

This skill reads and writes `elpfdd_project_profile.json` (schema in the project
blueprint §3). Relevant fields:

- **reads** `budget.tier` and `budget.total_estimate` (written by **elpfdd-plan-budget**
  — run that first so the funding ask is sized to a real budget), and `org` for
  labeling.
- **writes** `budget.sponsorship_liaison`, `budget.sponsors`, and a new **`funding`**
  key holding `plan`, `prospect_categories`, `prospect_map`, `independence_policy`,
  and `provenance`.

Use `load_profile()` / `save_profile(...)`. Never re-ask what the profile already
contains — if a budget is on file, size the ask to it rather than asking the leader
how much they need.

## Helper functions (kernel.py — already loaded when this skill loads)

Run these in the **`python` tool**. For the deliverable prospect-map figure, first
load the `figure-style` skill and call `apply_figure_style()`.

- `funding_plan(profile=None, budget_tier=None)` → dict: the tier, the budget range,
  the **external funding to raise** (budget × external-share heuristic), the target
  number of sponsors, the funding **posture**, and the prioritized channel mix. Reads
  `profile['budget']`; `budget_tier` overrides it.
- `prospect_map(profile=None, budget_tier=None)` → DataFrame of SYNTHETIC prospect
  **types** (category, synthetic example, why they might fund, typical vehicle,
  relative effort, independence-sensitive flag, fits-tier flag). Never real companies.
- `render_prospect_map(profile=None, budget_tier=None, out_csv=..., out_fig=...)` →
  `{"csv":..., "fig":...}`. CSV carries the synthetic + not-advice caveats in a header;
  the optional figure encodes outreach effort with tier-fit (★) and
  independence-sensitivity (⚠) markers and a synthetic/not-FDA-endorsed caption.
- `outreach_templates()` → dict of editable DRAFTS (`industry_sponsor`,
  `foundation_grant`, `followup`, `decline_with_thanks`), each stating independence up
  front. Fill in the `[BRACKETS]`; a human reviews before sending.
- `independence_policy(profile=None)` → `{"clauses": [(heading, text), ...],
  "markdown": str}` — the guardrail language grounded in the disclosed EL-PFDD
  example. `write_independence_policy(profile, out_path=...)` writes the markdown doc.
- `liaison_playbook()` → ordered list of sponsorship-liaison steps (designate one
  liaison, identify sponsors early, lead with the policy, seek a slate not one funder,
  put it in writing, disclose every sponsor).
- `load_profile(path=...)` / `save_profile(profile, plan=, prospects=, liaison=,
  sponsors=, policy_path=, prospect_map_path=, path=)` → read/write the shared profile.

## Workflow

1. **Load context.** `profile = load_profile()`. If `profile['budget']` is empty, tell
   the leader the funding ask is best sized after a budget — offer to run
   **elpfdd-plan-budget** first — then proceed with a tier default and note the
   assumption.
2. **Size the ask.** `plan = funding_plan(profile)`. Walk the leader through how much
   external funding the chosen tier needs and how many sponsors to aim for. Lead with
   the honest framing: the **Lean** path may need little or no external money.
3. **Map prospects.** Load `figure-style`, call `apply_figure_style()`, then
   `render_prospect_map(profile, out_fig="prospect_map.png")`. Present the map as a
   menu of prospect **types** to pursue — reminding the leader these are synthetic
   placeholders they replace with real names off-platform.
4. **Independence FIRST.** `write_independence_policy(profile)` — produce the policy
   before any outreach, and tell the leader to share it up front with every prospect.
   This is the guardrail that protects the patient voice.
5. **Outreach.** `outreach_templates()` — hand the leader the editable drafts. Every
   template states independence in the ask itself. A human edits and reviews before
   sending; these are AI-drafted starting points, not vetted correspondence.
6. **Liaison playbook.** `liaison_playbook()` — recommend designating one sponsorship
   liaison before any sponsor is approached.
7. **Write back + save.** `save_profile(profile, plan=plan, prospects=<df>,
   liaison=<name>, sponsors=<list>, policy_path=..., prospect_map_path=...)`, then
   `save_artifacts([...])` for the prospect-map CSV + figure and the independence
   policy. Reference `SESSION_LEDGER.md` and log any assumptions.

## Tiered funding strategy

The strategy scales with the **budget tier** the leader chose in elpfdd-plan-budget:

- **Lean** — little or no external funding needed. FDA states planning need not be
  resource-intensive, so a folded-in, volunteer-run meeting can proceed on in-kind
  support and small grants; seek sponsors only for specific line items (e.g.
  captioning). A legitimate path, not a compromise.
- **Standard** — modest sponsorship covers most of a standalone virtual/hybrid
  meeting. Aim for a small slate (2–4) so no single funder dominates.
- **Comprehensive** — external funding carries most of an in-person, multi-partner
  meeting (the ~$80k disclosed-example scale). Spread the ask across several sponsors,
  foundations, and grants; formalize independence in writing up front.

## Assets (Tier-1, no compute)

For a leader who wants the documents without running code, `assets/` ships editable
templates: `independence_policy_template.md`, `outreach_templates.md`, and
`sponsorship_liaison_playbook.md`. They carry the same caveats the helpers produce.

## Worked example

`examples/` bundles a runnable SYNTHETIC Meridian Syndrome (MDS) example: the
prospect-map CSV + figure, the independence policy document, a funding playbook, and
the seeded `elpfdd_project_profile.json` with the `funding` block written back
(comprehensive tier, ~$33k–$94k external ask). Everything is fictional and labeled
*synthetic / illustrative — not real data, not real companies*. Run
`examples/run_mds_example.py` to regenerate it.

## Reuse beyond EL-PFDD

The sponsorship-strategy + independence-guardrail pattern applies to **any** patient-
org event or program that takes outside money — a conference, a registry launch, a
natural-history study. Swap the prospect categories and the budget source; the
independence policy and liaison playbook hold.
