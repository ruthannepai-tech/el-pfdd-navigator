"""kernel.py for elpfdd-meeting-design - Meeting Design Kit for an EL-PFDD meeting.

Helpers: agenda_template, discussion_questions, polling_questions, run_of_show,
moderator_brief, plus render_kit_md / polling_bank_csv / load_profile / save_profile.
Built on FDA's two-topic PFDD model: Topic 1 = most significant symptoms & daily-life
impacts; Topic 2 = treatment approaches & preferences. Live-poll questions are tagged to
the patient-voice-analysis 5-topic codebook (symptoms, daily_life_impacts,
treatment_experiences, unmet_needs, treatment_preferences) so meeting responses feed that
skill directly. All outputs are OPTIONS the leader tailors (not a prescription); examples
are SYNTHETIC/ILLUSTRATIVE; the meeting & its outputs are NOT FDA-endorsed. See SKILL.md.
"""
import json

# FDA two-topic model -> patient-voice-analysis codebook topics (the handoff contract).
FDA_TOPICS = {
    "topic1": {"title": "Most significant symptoms & daily-life impacts",
               "codebook_topics": ["symptoms", "daily_life_impacts"]},
    "topic2": {"title": "Treatment approaches & treatment preferences",
               "codebook_topics": ["treatment_experiences", "unmet_needs", "treatment_preferences"]},
}

DISCUSSION = {
 "topic1": [
  "Which symptoms have the most significant impact on daily life for you (or your loved one)?",
  "Of those, which are most bothersome, and how do they change over the course of a typical day?",
  "How have your symptoms and their impact changed over time as the condition has progressed?",
  "What activities that matter to you are limited or prevented by the condition?",
  "How does the condition affect your family, work or school, and your ability to care for yourself?",
  "Are there symptoms or daily-life impacts we have not yet captured that we should hear about?"],
 "topic2": [
  "What are you currently doing to treat or manage the condition, including non-drug approaches?",
  "How well do your current treatments address the symptoms that matter most to you?",
  "What are the biggest downsides, burdens, or side effects of your current treatments?",
  "If a new treatment were available, what would it need to do for you to consider it worthwhile?",
  "What benefits would you look for, and what risks or trade-offs would you be willing to accept?",
  "What matters most in HOW a treatment is taken (e.g., pill vs. infusion, at home vs. clinic)?"],
}

# POLLS[codebook_topic] = [(id, question, options_tuple, poll_type), ...]
# Options for symptoms/daily-life mirror the patient-voice-analysis codebook labels so
# responses map cleanly onto its codes.
POLLS = {
 "symptoms": [
  ("P1", "Which symptom has the GREATEST impact on daily life?",
   ("Muscle weakness / loss of strength", "Fatigue / low energy", "Pain / cramping",
    "Mobility loss / falls", "Swallowing / feeding difficulty", "Breathing / respiratory problems",
    "Speech / communication difficulty", "Other symptom"), "single_select"),
  ("P2", "Which symptoms do you (or your loved one) experience? (select all that apply)",
   ("Muscle weakness / loss of strength", "Fatigue / low energy", "Pain / cramping",
    "Mobility loss / falls", "Swallowing / feeding difficulty", "Breathing / respiratory problems",
    "Speech / communication difficulty", "Other symptom"), "multi_select")],
 "daily_life_impacts": [
  ("P3", "Which area of daily life is MOST affected by the condition?",
   ("Daily activities / self-care / independence", "Work / school / income",
    "Social isolation / relationships", "Mental / emotional health",
    "Caregiver / family burden", "Sleep disruption", "Financial / out-of-pocket cost"), "single_select"),
  ("P4", "How much does the condition limit your usual daily activities?",
   ("Not at all", "A little", "A moderate amount", "A lot", "Completely"), "likert")],
 "treatment_experiences": [
  ("P5", "What best describes your current treatment situation?",
   ("No approved / effective treatment available", "Managing side effects / tolerability",
    "Facing access barriers (travel, insurance, specialist)", "Supportive / symptomatic care only",
    "In or completed a clinical trial", "Experienced a long diagnostic delay"), "single_select"),
  ("P6", "How satisfied are you with your current treatment options?",
   ("Very dissatisfied", "Dissatisfied", "Neutral", "Satisfied", "Very satisfied"), "likert")],
 "unmet_needs": [
  ("P7", "Which unmet need matters MOST to you?",
   ("Disease-modifying / progression-slowing therapy", "Better symptom relief",
    "Access / affordability / earlier diagnosis", "Psychosocial / caregiver support",
    "Evidence-based options"), "single_select")],
 "treatment_preferences": [
  ("P8", "What outcome would you VALUE most from a new treatment?",
   ("Slowing progression", "Maintaining function / independence", "Symptom / pain relief",
    "Oral / at-home administration", "Other"), "single_select"),
  ("P9", "How much added risk or side-effect burden would you accept for meaningful benefit?",
   ("None", "A little", "A moderate amount", "A lot"), "likert"),
  ("P10", "Would you be willing to join a clinical trial?",
   ("Yes", "Maybe / need more information", "No"), "single_select")],
}

# AGENDA_BASE rows: (minutes, item, lead, block, tech_cue, poll_cue). Times are planning
# defaults the leader compresses/extends. block in {open, topic1, break, topic2, close}.
AGENDA_BASE = [
 (10, "Welcome & purpose of the meeting", "Host-org leader", "open", "Start recording; display welcome slide", ""),
 (10, "What is PFDD, how your input will be used; consent & recording notice", "Host / FDA liaison (if attending)", "open", "Confirm consent language on screen", ""),
 (5,  "How to participate today (live polls, chat, call-in / open-mic, written comments)", "Moderator", "open", "Test poll + chat; share call-in number", "Warm-up poll: participant role"),
 (30, "Topic 1 panel - patient & caregiver testimonials (symptoms & daily-life impacts)", "Moderator + panelists", "topic1", "Cue panelist audio/video in order", ""),
 (15, "Topic 1 facilitated discussion + live polls", "Moderator", "topic1", "Launch Topic 1 polls; read results aloud", "P1-P4"),
 (10, "Topic 1 call-in / open-mic + chat comments", "Moderator", "topic1", "Open phone line / raise-hand queue", ""),
 (10, "Break", "-", "break", "Hold music / captioned slide", ""),
 (30, "Topic 2 panel - patient & caregiver testimonials (treatment approaches & preferences)", "Moderator + panelists", "topic2", "Cue panelist audio/video in order", ""),
 (15, "Topic 2 facilitated discussion + live polls", "Moderator", "topic2", "Launch Topic 2 polls; read results aloud", "P5-P10"),
 (10, "Topic 2 call-in / open-mic + chat comments", "Moderator", "topic2", "Open phone line / raise-hand queue", ""),
 (10, "Synthesis, next steps, how to submit written comments & to the docket", "Host-org leader", "close", "Show docket link & comment deadline", ""),
 (5,  "Closing & thank-you", "Host-org leader", "close", "Stop recording after close", ""),
]

FORMAT_LOGISTICS = {
 "virtual": ["Webinar/meeting platform with live CART captioning enabled for the whole event.",
   "Call-in: publish a dial-in number AND a chat box; run a moderated raise-hand queue for open-mic.",
   "Written comments: share a form link on every slide and in chat; keep the FDA public docket open in parallel.",
   "Run a full tech rehearsal with panelists; have a backup host and a backup dial-in."],
 "in_person": ["Room mics (podium + 2 roving) so every speaker is captured for the transcript; on-site CART captioning screen.",
   "Call-in: offer a remote dial-in / comment line so people who cannot travel can still speak.",
   "Written comments: paper cards at tables AND the online form/docket; a staffer collects and logs cards.",
   "On-site accessibility: step-free access, quiet room, ASL interpreter on request; confirm before the date."],
 "hybrid": ["Stream the in-person meeting; single moderator bridges room + online so remote voices are equal.",
   "Two comment channels merged into one queue: in-room mic and online raise-hand/chat/dial-in.",
   "Written comments: paper cards (in-room) + online form + docket, all logged to one sheet.",
   "Duplicate captioning (on-site screen + streamed captions); rehearse the room-to-stream handoff."],
}

MOD_BRIEF = """## Moderator brief

**Your job.** Create a safe, welcoming space where patients and caregivers share lived
experience, keep the two topics on track and on time, and make sure every voice - panel,
poll, chat, and call-in - is heard. You are a facilitator, not an interviewer.

**Keep it about the disease, not any product.** This meeting is about symptoms, daily-life
impact, and what people need from treatment - NOT about endorsing or comparing specific
drugs, companies, or trials. If a comment names a product, thank the person and gently
redirect to the underlying experience or need. State up front that the meeting and its
report are not FDA-endorsed.

**Handling emotional moments.** People may share painful experiences. Slow down, thank
them, allow silence, and remind participants that support resources (and a quiet room /
contact, if offered) are available. Never rush or minimize. This is not therapy - point to
professional support for anyone in distress.

**Flow tips.** Use the discussion questions as prompts, not a script; follow the energy of
the room. Launch each poll, then read results aloud so remote and in-room participants share
the same picture. Balance airtime across ages, subtypes, severities, and patient vs.
caregiver voices. Watch the clock against the run-of-show; protect the break and the
written-comment instructions at the end.

**Consent & privacy.** Remind participants the session is recorded, only those who agreed
will be quoted, and quotes may be de-identified. *Not medical, legal, or financial advice.*
"""

KIT_CAVEAT = ("This is a TEMPLATE of OPTIONS the leader tailors to their community - not a prescription. "
              "Any names, quotes, or numbers in examples are SYNTHETIC / ILLUSTRATIVE - not real data. "
              "The meeting is about the DISEASE and lived experience, not any product; the meeting and its "
              "outputs are NOT FDA-endorsed. Not medical, legal, or financial advice. See SESSION_LEDGER.md.")


def canon_topic(topic):
    t = str(topic).lower().replace("topic", "").strip()
    if t in ("1", "topic1", "symptoms_daily"):
        return "topic1"
    if t in ("2", "topic2", "treatment"):
        return "topic2"
    if topic in FDA_TOPICS:
        return topic
    return None


def fmt_of(profile):
    fmt = ((profile or {}).get("meeting") or {}).get("format", "virtual")
    return fmt if fmt in FORMAT_LOGISTICS else "virtual"


def discussion_questions(topic):
    """Open discussion-question bank for an FDA topic ('topic1'|'topic2')."""
    t = canon_topic(topic)
    if t not in DISCUSSION:
        raise ValueError("topic must be 'topic1' or 'topic2'")
    return list(DISCUSSION[t])


def polling_questions(topic):
    """Structured live-poll questions for an FDA topic ('topic1'|'topic2') OR a single
    patient-voice-analysis codebook topic. Returns dicts with id, question, options,
    poll_type, codebook_topic, fda_topic - each tagged to the codebook so responses feed
    patient-voice-analysis directly."""
    t = canon_topic(topic)
    if t in FDA_TOPICS:
        cb_topics = FDA_TOPICS[t]["codebook_topics"]
        fda = t
    elif topic in POLLS:
        cb_topics = [topic]
        fda = "topic1" if topic in FDA_TOPICS["topic1"]["codebook_topics"] else "topic2"
    else:
        raise ValueError("topic must be 'topic1'/'topic2' or a codebook topic name")
    out = []
    for cb in cb_topics:
        for pid, q, opts, ptype in POLLS.get(cb, []):
            out.append({"id": pid, "question": q, "options": list(opts), "poll_type": ptype,
                        "codebook_topic": cb, "fda_topic": fda})
    return out


def agenda_template(profile=None):
    """Return a structured agenda on FDA's two-topic model, tiered by meeting format.
    Reads meeting.format (virtual|in_person|hybrid) from the profile."""
    fmt = fmt_of(profile)
    segs = [{"minutes": m, "item": it, "lead": ld, "block": bl} for (m, it, ld, bl, _tc, _pc) in AGENDA_BASE]
    return {"format": fmt, "total_minutes": sum(s["minutes"] for s in segs),
            "topics": {k: FDA_TOPICS[k]["title"] for k in ("topic1", "topic2")},
            "segments": segs, "logistics_notes": list(FORMAT_LOGISTICS[fmt])}


def run_of_show(profile=None, start_time="10:00"):
    """Cue-level run-of-show derived from the agenda: running clock, lead, tech cue, poll cue.
    start_time is 'HH:MM' 24h. Returns {format, start_time, rows:[...]}."""
    fmt = fmt_of(profile)
    h, mm = (int(x) for x in str(start_time).split(":"))
    clock = h * 60 + mm
    rows = []
    for (m, it, ld, bl, tc, pc) in AGENDA_BASE:
        rows.append({"clock": "%02d:%02d" % (clock // 60 % 24, clock % 60), "minutes": m,
                     "segment": it, "lead": ld, "block": bl, "tech_cue": tc, "poll_cue": pc})
        clock += m
    return {"format": fmt, "start_time": start_time, "rows": rows}


def moderator_brief():
    """Return the moderator brief as markdown."""
    return MOD_BRIEF


def polling_bank_csv(profile=None, out_path="elpfdd_polling_questions.csv"):
    """Write the live-poll question bank as a CSV whose rows are tagged to the
    patient-voice-analysis codebook (fda_topic, codebook_topic, question_id, question_text,
    poll_type, response_options). This is the handoff artifact: responses collected under
    these questions feed patient-voice-analysis.poll_stats() and map to its codes."""
    import csv
    rows = polling_questions("topic1") + polling_questions("topic2")
    with open(out_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["# EL-PFDD live-poll question bank - SYNTHETIC/ILLUSTRATIVE template; options tailored per community. Not FDA-endorsed. See SESSION_LEDGER.md."])
        w.writerow(["# Handoff: collect responses under these questions -> patient-voice-analysis.poll_stats(); codebook_topic maps each question to that skill's 5-topic codebook."])
        w.writerow(["fda_topic", "codebook_topic", "question_id", "question_text", "poll_type", "response_options"])
        for r in rows:
            w.writerow([r["fda_topic"], r["codebook_topic"], r["id"], r["question"], r["poll_type"],
                        " | ".join(r["options"])])
    return out_path


def render_kit_md(profile=None, out_path="elpfdd_meeting_design_kit.md"):
    """Assemble the full Meeting Design Kit as markdown (agenda, discussion questions,
    polling questions with codebook mapping, run-of-show, moderator brief, logistics)."""
    profile = profile or {}
    org = profile.get("org") or {}
    disease = org.get("disease", "your disease")
    ag = agenda_template(profile)
    ros = run_of_show(profile)
    L = ["# EL-PFDD Meeting Design Kit - %s" % disease, "",
         "*%s*" % KIT_CAVEAT, "",
         "**Format:** %s  ·  **Total agenda:** ~%d min  ·  FDA two-topic model." % (ag["format"], ag["total_minutes"]),
         "", "## 1. Agenda", "", "| Min | Segment | Lead |", "|---|---|---|"]
    for s in ag["segments"]:
        L.append("| %d | %s | %s |" % (s["minutes"], s["item"], s["lead"]))
    L += ["", "## 2. Discussion questions"]
    for tk in ("topic1", "topic2"):
        L += ["", "### Topic %s - %s" % (tk[-1], FDA_TOPICS[tk]["title"])]
        L += ["- %s" % q for q in DISCUSSION[tk]]
    L += ["", "## 3. Live-polling questions",
          "*Each poll is tagged to a patient-voice-analysis codebook topic (in brackets) so responses feed that skill.*"]
    for tk in ("topic1", "topic2"):
        L += ["", "### Topic %s polls" % tk[-1]]
        for p in polling_questions(tk):
            L.append("- **%s** [%s | %s] %s" % (p["id"], p["codebook_topic"], p["poll_type"], p["question"]))
            L.append("  - Options: %s" % "; ".join(p["options"]))
    L += ["", "## 4. Run-of-show (cue sheet)", "",
          "*Start %s. Running clock is a planning default; adjust freely.*" % ros["start_time"], "",
          "| Clock | Min | Segment | Lead | Tech cue | Poll cue |", "|---|---|---|---|---|---|"]
    for r in ros["rows"]:
        L.append("| %s | %d | %s | %s | %s | %s |" % (r["clock"], r["minutes"], r["segment"], r["lead"], r["tech_cue"], r["poll_cue"]))
    L += ["", "## 5. Call-in & written-comment logistics (%s)" % ag["format"]]
    L += ["- %s" % x for x in ag["logistics_notes"]]
    L += ["", moderator_brief(), "", "---", "*Handoff: the polling question bank (see the CSV) is structured so meeting "
          "responses feed the patient-voice-analysis skill's poll_stats() and map to its 5-topic codebook.*"]
    md = "\n".join(L)
    with open(out_path, "w") as f:
        f.write(md)
    return out_path


def load_profile(path="elpfdd_project_profile.json"):
    """Load the shared profile object; return {} if absent."""
    import os
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def save_profile(profile, agenda=None, discussion=None, polling=None,
                 kit_path=None, poll_csv=None, path="elpfdd_project_profile.json"):
    """Write the meeting-design outputs back under profile['meeting'] and profile['outputs']."""
    profile = dict(profile or {})
    m = profile.setdefault("meeting", {})
    if agenda is not None:
        m["agenda"] = agenda
        m.setdefault("format", agenda.get("format", "virtual"))
        m.setdefault("topics", [FDA_TOPICS["topic1"]["title"], FDA_TOPICS["topic2"]["title"]])
    if discussion is not None:
        m["discussion_questions"] = discussion
    if polling is not None:
        m["polling_questions"] = polling
    out = profile.setdefault("outputs", {})
    kit = {}
    if kit_path:
        kit["kit_md"] = kit_path
    if poll_csv:
        kit["polling_questions_csv"] = poll_csv
    if kit:
        out["meeting_design_kit"] = kit
    with open(path, "w") as f:
        json.dump(profile, f, indent=2)
    return path
