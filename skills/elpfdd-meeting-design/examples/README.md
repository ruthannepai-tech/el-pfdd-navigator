# Worked example - Meridian Syndrome (MDS)

SYNTHETIC / ILLUSTRATIVE - fictional disease "Meridian Syndrome (MDS)", fictional host
"Meridian Alliance", hybrid meeting format. Not real data; the meeting and its outputs are
NOT FDA-endorsed. See SESSION_LEDGER.md.

Files here, all reproducible from kernel.py helpers:
- `mds_meeting_design_kit.md` - the full Meeting Design Kit: agenda, discussion questions,
  live-polling bank (P1-P10, each tagged to a patient-voice-analysis codebook topic),
  run-of-show cue sheet, moderator brief, and hybrid call-in / written-comment logistics.
  Regenerate: `render_kit_md(profile)`.
- `mds_polling_questions.csv` - the codebook-tagged polling-question bank; the handoff
  artifact patient-voice-analysis consumes (collect responses under these questions ->
  poll_stats()). Regenerate: `polling_bank_csv(profile)`.
- `elpfdd_project_profile.json` - the shared profile after this skill writes back
  meeting.agenda / discussion_questions / polling_questions and outputs.meeting_design_kit.

A run-of-show timeline figure (mds_agenda_timeline.png) is saved as a project artifact
(binary files are not bundled in the skill). Regenerate it from run_of_show(profile);
see SKILL.md.
