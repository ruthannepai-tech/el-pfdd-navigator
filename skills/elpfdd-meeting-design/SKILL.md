---
name: elpfdd-meeting-design
description: >-
  Meeting Design Kit for a patient-led rare-disease nonprofit designing an
  Externally-Led Patient-Focused Drug Development (EL-PFDD) meeting with the FDA. Builds, on
  FDA's TWO-TOPIC model (Topic 1 = symptoms & daily-life impacts; Topic 2 = treatment
  approaches & preferences), an agenda template, a bank of discussion questions AND
  structured live-polling questions by topic, a run-of-show, a moderator brief, and call-in
  / written-comment logistics - TIERED by format (virtual / in-person / hybrid). Use
  whenever the user asks to build an "agenda", "run of show", "discussion questions",
  "polling / poll questions", "moderator brief or guide", "meeting design", "facilitation
  plan", or "call-in / written-comment logistics" for an EL-PFDD or PFDD meeting - even
  without the words "meeting design". Polling questions are structured so responses feed the
  patient-voice-analysis skill (its 5-topic codebook). Outputs are OPTIONS the leader
  tailors, never a prescription; examples are synthetic; the meeting is NOT FDA-endorsed.
---

# EL-PFDD Meeting Design Kit

Helps a patient-organization leader design the *day itself* - what happens, in what order,
who leads it, what you ask, and how remote and in-room voices are heard. It produces an
**agenda, discussion-question bank, live-polling bank, run-of-show, moderator brief, and
call-in / written-comment logistics**, all built on FDA's two-topic PFDD model and offered
as **options the leader tailors**, not a prescription.

**Audience:** a patient-org leader - expert in their community, usually not a scientist or
engineer, small budget, high stakes. Write for them.

## What an EL-PFDD meeting is (frame every output this way)

An EL-PFDD meeting is planned and hosted by a patient organization, modeled on FDA's own
PFDD process, about the **disease** - patient experiences, symptoms, daily-life impact, and
what people need from treatment - **not** about any specific drug or product. FDA is
explicit that an externally-led meeting and its products are **not FDA-sponsored or
FDA-endorsed**. Say this on the face of every deliverable, and have the moderator say it
aloud.

## The FDA two-topic model (the spine of the design)

Every EL-PFDD agenda is organized around **two topic areas**, each run as
testimonials -> facilitated discussion -> live polls -> open comment:

- **Topic 1 - Most significant symptoms & daily-life impacts.**
- **Topic 2 - Treatment approaches & treatment preferences.**

The discussion and polling banks are organized under these two topics.

## Integrity rules (non-negotiable)

1. **Options, never a prescription.** Present the agenda, questions, timing, and format
   choices as a menu the leader tailors to their community. Times are planning defaults they
   compress or extend.
2. **Never invent a quote, statistic, or name as fact.** The worked example uses clearly
   **synthetic / illustrative** content (fictional "Meridian Syndrome"); label it as such.
3. **About the disease, not any product.** The moderator brief instructs the facilitator to
   redirect product-specific comments to the underlying experience or need.
4. **Consent, privacy, accessibility.** Only quote people who agreed; de-identify where
   asked; captioning and accessibility are core, not optional. Not medical, legal, or
   financial advice - point to professionals.
5. **Caveats on the face of every artifact**, plus a reference to `SESSION_LEDGER.md`. Log
   any assumption you make (assumed format, chosen start time) to the ledger.

## The shared profile object

This skill reads and writes `elpfdd_project_profile.json` (schema in the project blueprint
Section 3):

- reads `org.name`, `org.disease`, `meeting.format`
  (`virtual` | `in_person` | `hybrid`), `meeting.topics`.
- writes back `meeting.agenda`, `meeting.discussion_questions`,
  `meeting.polling_questions`, `meeting.topics`, and
  `outputs.meeting_design_kit` (paths to the kit markdown + polling CSV).

Use `load_profile()` / `save_profile(...)`. Never re-ask what the profile already contains;
if a field is missing, choose a sensible default (format `virtual`), note it, and log it.

## Helper functions (kernel.py - already loaded when this skill loads)

Run these in the **`python` tool**.

- `agenda_template(profile=None)` -> dict with `format`, `total_minutes`, `topics`,
  `segments` (each `minutes`/`item`/`lead`/`block`), and `logistics_notes`. Built on the
  two-topic model; tiered by `meeting.format`.
- `discussion_questions(topic)` -> list of open discussion prompts. `topic` is `"topic1"`
  or `"topic2"` (also accepts `"1"`/`"2"`).
- `polling_questions(topic)` -> list of structured live-poll dicts (`id`, `question`,
  `options`, `poll_type`, `codebook_topic`, `fda_topic`). Accepts an FDA topic
  (`"topic1"`/`"topic2"`) OR a single patient-voice-analysis codebook topic
  (`symptoms`, `daily_life_impacts`, `treatment_experiences`, `unmet_needs`,
  `treatment_preferences`). **Every poll is tagged to a codebook topic** - this is the
  handoff to patient-voice-analysis.
- `run_of_show(profile=None, start_time="10:00")` -> cue sheet: running clock, lead, tech
  cue, poll cue per segment.
- `moderator_brief()` -> markdown brief (facilitation, emotional-moment handling,
  product-neutrality, consent).
- `polling_bank_csv(profile=None, out_path=...)` -> writes the live-poll bank as a CSV
  tagged to the codebook (the chaining artifact patient-voice-analysis consumes).
- `render_kit_md(profile=None, out_path=...)` -> assembles the whole kit (agenda +
  questions + polls + run-of-show + moderator brief + logistics) as one markdown file with
  caveats on its face.
- `load_profile()` / `save_profile(profile, agenda=, discussion=, polling=, kit_path=, poll_csv=)`.

## Workflow

1. **Load context.** `profile = load_profile()`. If `meeting.format` is missing, default to
   `virtual`, note it, and log the assumption. This skill designs the meeting; it does not
   re-run discovery.
2. **Build the kit.** `kit = render_kit_md(profile)` and
   `csv_path = polling_bank_csv(profile)`. Optionally inspect pieces with
   `agenda_template(profile)`, `discussion_questions("topic1")`,
   `polling_questions("topic2")`, `run_of_show(profile)`.
3. **Present as options.** Walk the leader through the agenda and the two-topic question
   banks as a menu to tailor - trim polls, reword prompts, adjust timing. Lead with the
   format they chose and show what changes across virtual / in-person / hybrid.
4. **Write back + save.**
   `save_profile(profile, agenda=agenda_template(profile), discussion={...}, polling=[...], kit_path=kit, poll_csv=csv_path)`,
   then `save_artifacts([kit, csv_path])`. Reference `SESSION_LEDGER.md`.
5. **Frame the handoff.** Tell the leader the polling CSV is structured so meeting responses
   feed the `patient-voice-analysis` skill next (see below).

## Tiers - by meeting format (the leader chooses)

- **Virtual** - webinar platform + live captioning; dial-in number + chat + moderated
  raise-hand for open-mic; online comment form alongside the FDA docket. Lowest-cost path.
- **In-person** - room mics so every voice reaches the transcript; on-site captioning;
  a remote comment line so people who cannot travel still speak; paper + online comment
  cards; on-site accessibility (step-free, quiet room, ASL on request).
- **Hybrid** - stream the room; one moderator bridges in-room and online so remote voices
  are equal; merged comment queue; duplicate captioning. Highest coordination load.

`agenda_template()` and `polling_bank_csv()` read `meeting.format` and adjust the logistics
notes automatically.

## Handoff to patient-voice-analysis (design for analysis from the start)

The live-polling questions are deliberately structured so the meeting's poll responses can be
analyzed with **no rework**. Each poll carries a `codebook_topic` that maps to one of the
five patient-voice-analysis codebook topics:

| FDA topic | Poll codebook topics |
|---|---|
| Topic 1 | `symptoms`, `daily_life_impacts` |
| Topic 2 | `treatment_experiences`, `unmet_needs`, `treatment_preferences` |

After the meeting, collect responses under these questions into a table (one row per
respondent, one column per question id) and pass it to
`patient-voice-analysis.poll_stats(df)` for frequencies and cross-tabs; the
`codebook_topic` tags let the coded testimonials and the poll results line up on the same
five topics in the Voice-of-the-Patient report. The `polling_bank_csv` output is the
question definition that anchors that pipeline.

## Worked example

A runnable synthetic example (fictional "Meridian Syndrome (MDS)", hosted by the fictional
"Meridian Alliance", hybrid format) is bundled under `examples/`: the full Meeting Design
Kit markdown and the codebook-tagged polling-questions CSV that `patient-voice-analysis`
could consume. Everything there is fictional and labeled *synthetic / illustrative - not
real data*.

## Reuse beyond EL-PFDD

The agenda + question-bank + run-of-show + moderator-brief structure works for any
structured community-input event (a listening session, a registry-launch town hall, a
survey-design focus group). Swap the two topics and the poll bank; the format tiers,
accessibility logistics, and integrity rules hold.
