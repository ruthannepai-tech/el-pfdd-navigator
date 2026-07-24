---
name: elpfdd-speaker-support
description: >-
  Speaker Recruitment & Support Toolkit for a patient-led nonprofit planning an
  Externally-Led Patient-Focused Drug Development (EL-PFDD) meeting with the FDA.
  Builds a REPRESENTATIVE-recruitment plan and a representation matrix spanning ages,
  disease subtypes, severities, and caregiver-vs-patient voices; speaker-prep and
  story-telling coaching; an accessibility checklist (captioning, interpretation,
  sensory & cognitive needs, format access); and emotional-support guidance for people
  sharing difficult lived experience. Use whenever the user asks to "recruit
  speakers", "find panelists", "prep our speakers", "coach patient storytellers",
  "make the panel representative", "accessibility for our meeting", or "support
  speakers sharing hard experiences" for an EL-PFDD/PFDD meeting or any patient-voice
  event. Outputs are TIERED options (by panel size/format) the leader reviews, never a
  prescription; emotional-support guidance is peer-support/logistics, NOT clinical
  care; the meeting is NOT FDA-endorsed.
---

# Speaker Recruitment & Support Toolkit

Helps a patient-organization leader recruit a **representative** panel of patient and
caregiver speakers for an EL-PFDD meeting and support them well — with a recruitment
plan and representation matrix, story-telling coaching, an accessibility checklist,
and emotional-support guidance. Everything is **tiered options the leader chooses
from**, never a prescription.

**Audience:** a patient-org leader — expert in their community, usually not a
scientist or engineer, small budget, high stakes. Write for them.

## What an EL-PFDD is (frame every output this way)

An EL-PFDD meeting is planned and hosted by a patient organization, modeled on FDA's
own PFDD process, about the **disease** — patient experiences, symptoms, and needs —
**not** any specific drug or product. FDA is explicit that an externally-led meeting
and its products are **not FDA-sponsored or FDA-endorsed**. Say this on the face of
every deliverable. The two FDA topics your speakers address are (1) most significant
symptoms & daily-life impacts, and (2) treatment approaches & preferences.

**Why representation is the whole game.** Active, deliberate outreach is the key to a
representative meeting. A panel drawn only from the most-engaged families under-counts
the community. The representation matrix is a **planning target the leader adapts —
never a quota**: it spans a range of ages, disease subtypes, severities, and
caregiver-vs-patient (and sibling/family) voices, plus access-equity dimensions
(rural/urban, language, historically under-represented families).

## Integrity rules (non-negotiable)

1. **Never invent a real person, quote, statistic, or date.** The bundled roster is
   SYNTHETIC (fictional Meridian Syndrome) and labeled as such on its face. Real
   recruitment fills the matrix with the leader's own community.
2. **Tiered options, never a prescription.** Panel sizes and formats are planning
   defaults the leader compresses or extends.
3. **Emotional-support content is PEER-SUPPORT and LOGISTICS guidance — NOT clinical
   care, therapy, or mental-health treatment**, and not medical, legal, or financial
   advice. Every emotional-support output carries the professional-support disclaimer
   and points to qualified professionals (a clinician, a licensed counselor, or a
   crisis line such as 988 in the US). Keep that disclaimer.
4. **Protect speaker privacy and consent.** Only recruit/quote people who consent;
   consent is revocable; explain what is public vs. private. De-identify where asked.
5. **Accessibility is core, not optional** — if a family cannot get in the room, their
   voice is missing. Budget for it from the start.
6. **Caveats on the face of every artifact**, plus a reference to `SESSION_LEDGER.md`.
   Log any assumption (assumed panel size, chosen tier) to the ledger.

## The shared profile object

This skill reads and writes `elpfdd_project_profile.json` (schema in the project
blueprint §3). Relevant fields:

- reads `org.name`, `org.disease`, `meeting.format`
  (`virtual|hybrid|in_person`), `meeting.topics`.
- writes back a **`speakers`** key: `panel_size`, `tier`, `representation_gaps`,
  `roster`, `recruitment_plan`, `accessibility_format`, `artifacts`, `provenance`.

Use `load_profile()` / `save_profile(...)` (below). Never re-ask what the profile
already contains.

## Helper functions (kernel.py — already loaded when this skill loads)

Run these in the **`python` tool**. For deliverable figures, first load the
`figure-style` skill and call `apply_figure_style()`; the matrix renderer uses its
`META_GREY`.

- `representation_matrix(profile=None, panel_size=None, tier="medium")` -> dict with
  `dimensions` (the diversity axes), `target` (aim to cover every category at least
  once), a SYNTHETIC filled `roster`, `coverage` (counts per category from the
  roster), `gaps` (uncovered categories to recruit for), and `caveat`. Picks the tier
  from `meeting.format` if present.
- `write_matrix_csv(matrix, out_csv=...)` -> CSV of the roster (speaker, voice type,
  age band, subtype, severity, topic, access/equity, status, consent) with a synthetic
  caveat header. Blank this out to hand the leader an empty template.
- `render_matrix(matrix, profile=None, out_path=...)` -> `(fig, path)`. Publication-
  grade coverage figure across the four core axes, with a synthetic/not-FDA-endorsed
  caption. Load `figure-style` + `apply_figure_style()` first.
- `recruitment_plan(profile=None, tier="medium")` -> dict with a non-prescriptive,
  gap-first outreach plan whose coaching step aligns with the plan-budget ~4-7 month
  coaching workstream.
- `speaker_prep_materials()` -> story-telling coaching modules (your-story-matters,
  pick-one-focus, 3-5 min structure, concrete-over-clinical, say-only-what-you-choose,
  practice+accessibility, care-for-yourself).
- `speaker_prep_onepager(profile=None, out_path=...)` -> a printable prep + support
  one-pager (markdown).
- `accessibility_checklist(format="virtual")` -> dict of checklist items (essential /
  recommended) tiered by format (`virtual|hybrid|in_person`).
- `accessibility_checklist_md(format="virtual", out_path=...)` -> the checklist as a
  fillable markdown table.
- `emotional_support_guidance()` -> before / during / after peer-support guidance plus
  the professional-support `disclaimer`. NOT clinical care.
- `load_profile(path=...)` / `save_profile(profile, matrix=, recruitment=,
  accessibility=, artifacts=, path=)` -> read/write the shared profile.

## Two ways to work — offer both as options

### Tier 1 — templates + how-to (no compute)
For a leader who wants to plan by hand. Point them to the bundled assets (this skill's
`assets/`):
- `representation_matrix_template.csv` — a blank roster to fill with their own
  community across every diversity axis.
- `accessibility_planning_checklist.md` — a fillable checklist covering all formats.
No code needed.

### Tier 2 — build it from the profile (kernel helpers)
The sidecar auto-loads on `skill({skill:"elpfdd-speaker-support"})`. Standard sequence:

```python
profile = load_profile()
m   = representation_matrix(profile)                 # target grid + synthetic roster + gaps
rp  = recruitment_plan(profile, tier=m["tier"])      # gap-first outreach plan
ac  = accessibility_checklist(profile.get("meeting",{}).get("format","virtual"))
# figures: load figure-style + apply_figure_style() first
fig, fig_path = render_matrix(m, profile)
csv_path      = write_matrix_csv(m)
prep_path     = speaker_prep_onepager(profile)
acc_path      = accessibility_checklist_md(ac["format"])
save_profile(profile, matrix=m, recruitment=rp, accessibility=ac,
             artifacts=[csv_path, fig_path, prep_path, acc_path])
```

Then **`save_artifacts`** the matrix CSV + figure, the prep one-pager, the
accessibility checklist, and the recruitment/emotional-support docs; embed the figure
inline; summarize the coverage gaps to recruit for. Restate that the roster is
synthetic, emotional support is peer-support (not clinical), and the meeting is not
FDA-endorsed.

## Panel-size / format tiers

- **Small** — ~7 speakers, virtual. Lean path; every voice gets a longer slot.
- **Medium** — ~12 speakers, hybrid. Standard; balances reach with depth.
- **Large** — ~16 speakers, in-person/hybrid. Comprehensive; widest representation,
  most support and accessibility load. Speaker counts are planning defaults, not rules.

## Reuse beyond EL-PFDD

Representative recruitment + speaker support + accessibility applies to any
patient-voice event, hearing, or conference. Swap the diversity axes and the coaching
modules; the structure and integrity rules hold.
