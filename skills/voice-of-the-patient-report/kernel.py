# kernel.py — voice-of-the-patient-report
# Helpers to assemble an FDA-structured Voice of the Patient (VOP) report from
# the patient-voice-analysis outputs + the shared elpfdd_project_profile.json.
# All AI-assisted synthesis is labeled; the report is patient experience input,
# NOT FDA-endorsed. See SKILL.md for the workflow.

FDA_DISCLAIMER = (
    "This report captures patient and caregiver experience input gathered at an "
    "Externally-Led Patient-Focused Drug Development (EL-PFDD) meeting. It is **not** "
    "an FDA document and is **not** FDA-endorsed or FDA-sponsored. It concerns the "
    "disease and lived experience — not any specific drug, biologic, or device. It is "
    "not medical, legal, or regulatory advice."
)
AI_LABEL = (
    "_Themes and syntheses below were generated with AI-assisted qualitative coding and "
    "reviewed by the named human reviewer. They are computational summaries of what "
    "participants said — not validated clinical findings or FDA determinations._"
)
VOP_SECTIONS = [
    "Executive summary", "Meeting overview",
    "Topic 1: Symptoms and daily-life impacts",
    "Topic 2: Treatment approaches and preferences",
    "Themes with representative quotes", "Polling results",
    "Conclusion and next steps", "Methodology and limitations",
]


def vop_analysis_schema():
    """Return the expected shape of the `analysis` dict consumed by assemble_vop.
    Mirrors patient-voice-analysis Tier-2 outputs (blueprint §4.2)."""
    return {
        "meta": {"n_participants": "int", "n_testimonials": "int",
                 "n_docket_comments": "int", "topics": "list[str]"},
        "themes": [{"theme_id": "str", "label": "str", "topic": "str (topic1|topic2)",
                    "frequency": "int (# sources coded)", "pct": "float",
                    "representative_quotes": [{"quote": "str", "role": "patient|caregiver",
                                              "attribution": "str (deidentified)"}],
                    "ai_generated": "bool"}],
        "polls": [{"question": "str", "topic": "str", "n": "int",
                   "options": [{"label": "str", "count": "int", "pct": "float"}]}],
        "figures": [{"path": "str", "caption": "str", "topic": "str"}],
        "review": {"human_reviewed": "bool", "reviewer": "str", "date": "str"},
    }


def vop_fmt_quotes(theme):
    lines = []
    for q in theme.get("representative_quotes", []):
        attr = q.get("attribution") or q.get("role", "participant")
        lines.append(f'> "{q["quote"]}"\n>\n> — *{attr}*')
    return "\n\n".join(lines)


def vop_themes_md(themes, topic):
    out = []
    for t in [t for t in themes if t.get("topic") == topic]:
        tag = " _(AI-generated theme)_" if t.get("ai_generated") else ""
        out.append(f"**{t['label']}**{tag} — coded in {t.get('frequency','?')} "
                   f"sources ({t.get('pct','?')}%).\n\n{vop_fmt_quotes(t)}")
    return "\n\n".join(out) if out else "_No themes coded for this topic._"


def vop_polls_md(polls, topic=None):
    rows = [p for p in polls if topic is None or p.get("topic") == topic]
    if not rows:
        return "_No polling data for this section._"
    blocks = []
    for p in rows:
        tbl = ["| Response | Count | % |", "|---|---|---|"]
        for o in p.get("options", []):
            tbl.append(f"| {o['label']} | {o.get('count','')} | {o.get('pct','')}% |")
        blocks.append(f"**{p['question']}** _(n={p.get('n','?')})_\n\n" + "\n".join(tbl))
    return "\n\n".join(blocks)


def vop_figs_md(figures, topic):
    out = []
    for f in [f for f in figures if f.get("topic") in (topic, "all", None)]:
        out.append(f"![{f.get('caption','figure')}]({f['path']})\n\n*{f.get('caption','')}*")
    return "\n\n".join(out)


TOPIC_MAP_DEFAULT = {
    "symptoms": "topic1", "daily_life_impacts": "topic1",
    "treatment_experiences": "topic2", "unmet_needs": "topic2",
    "treatment_preferences": "topic2",
}


def analysis_from_pv(coded_df, poll_stats=None, n_testimonials=None, review=None,
                     topic_map=None, max_quotes=3, meta_extra=None):
    """Bridge patient-voice-analysis outputs -> the analysis dict assemble_vop expects.

    coded_df: the REVIEWED long-format coded table from patient-voice-analysis
        (columns: testimonial_id, speaker_type, topic, code, label, evidence,
        ai_label, review_status). Pass the output of mark_reviewed(), not the raw
        UNREVIEWED coding.
    poll_stats: the dict returned by patient-voice-analysis poll_stats()
        ({n, frequencies:{col: DataFrame[col, count, percent]}, crosstabs}).
    The analysis skill's 5 codebook topics collapse to the VOP's two FDA topics via
    topic_map (symptoms/daily_life_impacts -> topic1; treatment_* / unmet_needs ->
    topic2); pass topic_map to override. Returns {meta, themes, polls, figures, review}.
    """
    tm = dict(TOPIC_MAP_DEFAULT)
    if topic_map:
        tm.update(topic_map)
    df = coded_df
    # Human-review gate: if the coded table still carries UNREVIEWED rows and the
    # caller did not pass an explicit review dict, default review to NOT reviewed so
    # assemble_vop stamps the "HUMAN-REVIEW CHECKPOINT PENDING" banner. Pass the
    # output of patient-voice-analysis mark_reviewed() + review={...} to clear it.
    if review is None and "review_status" in getattr(df, "columns", []):
        vals = set(str(v).upper() for v in df["review_status"].dropna().unique())
        if vals and vals != {"REVIEWED"}:
            review = {"human_reviewed": False}
            import warnings
            warnings.warn("analysis_from_pv: coded table has UNREVIEWED rows and no "
                          "review dict was passed \u2014 the VOP report will carry the "
                          "HUMAN-REVIEW CHECKPOINT PENDING banner. Run mark_reviewed and "
                          "pass review={'human_reviewed': True, ...} before filing.")
    if n_testimonials is None:
        n_testimonials = int(df["testimonial_id"].nunique())
    themes = []
    for code, g in df.groupby("code", sort=False):
        topic_raw = g["topic"].iloc[0]
        freq = int(g["testimonial_id"].nunique())
        pct = round(freq / n_testimonials * 100) if n_testimonials else 0
        ai = True
        if "ai_label" in g.columns:
            ai = bool(str(g["ai_label"].iloc[0]).strip())
        quotes = []
        for _, row in g.head(max_quotes).iterrows():
            ev = str(row.get("evidence", "")).strip()
            if not ev:
                continue
            role = row.get("speaker_type", "participant")
            quotes.append({"quote": ev, "role": role,
                           "attribution": "%s (synthetic/deidentified)" % role})
        themes.append({"theme_id": code, "label": g["label"].iloc[0],
                       "topic": tm.get(topic_raw, "topic1"), "frequency": freq,
                       "pct": pct, "ai_generated": ai,
                       "representative_quotes": quotes})
    themes.sort(key=lambda t: t["frequency"], reverse=True)
    polls = []
    if poll_stats and isinstance(poll_stats, dict):
        n = poll_stats.get("n", "?")
        for col, tdf in poll_stats.get("frequencies", {}).items():
            opts = [{"label": r[col], "count": int(r["count"]), "pct": r["percent"]}
                    for _, r in tdf.iterrows()]
            polls.append({"question": col.replace("_", " ").capitalize(),
                          "n": n, "options": opts})
    meta = {"n_participants": n_testimonials, "n_testimonials": n_testimonials}
    if meta_extra:
        meta.update(meta_extra)
    return {"meta": meta, "themes": themes, "polls": polls, "figures": [],
            "review": review or {"human_reviewed": False}}


def assemble_vop(profile, analysis):
    """Assemble the FDA-structured VOP report into an ordered dict of
    {section_title: markdown}. profile = elpfdd_project_profile.json (dict);
    analysis = patient-voice-analysis output (see vop_analysis_schema())."""
    org = profile.get("org", {})
    mtg = profile.get("meeting", {})
    meta = analysis.get("meta", {})
    themes = analysis.get("themes", [])
    polls = analysis.get("polls", [])
    figs = analysis.get("figures", [])
    rev = analysis.get("review", {})
    rev_note = ("Human-reviewed by %s (%s)." % (rev.get("reviewer", "N/A"), rev.get("date", "N/A"))
                if rev.get("human_reviewed") else
                "**HUMAN-REVIEW CHECKPOINT PENDING** — do not file until a named human has reviewed the AI-assisted synthesis.")
    S = {}
    S["Executive summary"] = (
        f"The {org.get('name','[organization]')}, with its coalition partners, hosted an "
        f"Externally-Led PFDD meeting on **{org.get('disease','[disease]')}** "
        f"({mtg.get('format','[format]')} format). {meta.get('n_participants','[N]')} patients and "
        f"caregivers contributed testimonials, live-poll responses, and written comments. "
        f"This report summarizes what they said about (1) the symptoms and daily-life impacts that "
        f"matter most, and (2) their treatment experiences and preferences.\n\n{AI_LABEL}\n\n_{rev_note}_")
    S["Meeting overview"] = (
        f"- **Host organization:** {org.get('name','')}\n"
        f"- **Coalition partners:** {', '.join(org.get('coalition_partners',[])) or 'N/A'}\n"
        f"- **Disease:** {org.get('disease','')}\n"
        f"- **Format:** {mtg.get('format','')}\n"
        f"- **Moderator:** {mtg.get('moderator','N/A')}\n"
        f"- **Topics:** {'; '.join(mtg.get('topics',[])) or 'Topic 1 & Topic 2'}\n"
        f"- **Participation:** {meta.get('n_participants','?')} participants; "
        f"{meta.get('n_testimonials','?')} testimonials; {meta.get('n_docket_comments','?')} written/docket comments.")
    S["Topic 1: Symptoms and daily-life impacts"] = (
        vop_themes_md(themes, "topic1") + "\n\n" + vop_figs_md(figs, "topic1") + "\n\n" + vop_polls_md(polls, "topic1"))
    S["Topic 2: Treatment approaches and preferences"] = (
        vop_themes_md(themes, "topic2") + "\n\n" + vop_figs_md(figs, "topic2") + "\n\n" + vop_polls_md(polls, "topic2"))
    S["Themes with representative quotes"] = AI_LABEL + "\n\n" + (
        "\n\n".join(f"**{t['label']}** ({t.get('topic','')}){' _(AI-generated)_' if t.get('ai_generated') else ''}\n\n{vop_fmt_quotes(t)}"
                    for t in themes) or "_No themes._")
    S["Polling results"] = vop_polls_md(polls, None)
    S["Conclusion and next steps"] = (
        f"Participants described the aspects of {org.get('disease','the disease')} that most affect daily life "
        "and the treatment attributes they value. The host and coalition will submit this report to FDA's "
        "public docket and share it with the community, researchers, and product developers to inform "
        "patient-focused drug development. See the docket-filing checklist for submission steps.")
    S["Methodology and limitations"] = (
        f"Input comprised meeting testimonials, live-poll responses, and written/docket comments from "
        f"{meta.get('n_participants','?')} self-selected participants. Qualitative themes were derived using "
        "AI-assisted coding against a predefined codebook and then reviewed by a human; they are computational "
        "summaries, not validated clinical measures. Polling statistics are descriptive frequencies from a "
        "convenience sample and are not generalizable to the full patient population. Quotes are deidentified "
        "and lightly edited for clarity. This is patient experience input, not a clinical study or an FDA finding.\n\n"
        f"_{rev_note}_")
    return S


def render_report(vop, profile=None, out_path=None, fmt="md"):
    """Render assembled VOP sections to a file. fmt='md' or 'html'. Returns the path."""
    if out_path is None:
        out_path = "voice_of_the_patient_report." + ("html" if fmt == "html" else "md")
    org = (profile or {}).get("org", {})
    title = f"Voice of the Patient Report — {org.get('disease','[Disease]')}"
    parts = [f"# {title}\n", f"*Prepared by {org.get('name','[Organization]')} and coalition partners.*\n",
             f"> {FDA_DISCLAIMER}\n", "> *References the project SESSION_LEDGER.md for assumptions and open items.*\n"]
    for sec, body in vop.items():
        parts.append(f"\n## {sec}\n\n{body}\n")
    md = "\n".join(parts)
    if fmt == "html":
        try:
            import markdown as _md
            html = _md.markdown(md, extensions=["tables", "fenced_code"])
        except Exception:
            html = "<pre>" + md.replace("<", "&lt;") + "</pre>"
        doc = f"<!doctype html><html><head><meta charset='utf-8'><title>{title}</title>" \
              "<style>body{font-family:Georgia,serif;max-width:820px;margin:40px auto;line-height:1.5;padding:0 20px}" \
              "blockquote{border-left:3px solid #888;margin:1em 0;padding:.2em 1em;color:#333;font-style:italic}" \
              "table{border-collapse:collapse}td,th{border:1px solid #bbb;padding:4px 8px}img{max-width:100%}</style></head>" \
              f"<body>{html}</body></html>"
        with open(out_path, "w") as fh:
            fh.write(doc)
    else:
        with open(out_path, "w") as fh:
            fh.write(md)
    return out_path


def docket_checklist(profile=None):
    """Return the docket-filing guidance as an ordered list of steps (markdown-ready)."""
    docket = (profile or {}).get("meeting", {}).get("docket_number", "[your meeting's docket number]")
    return [
        f"Confirm your meeting's public docket number on Regulations.gov ({docket}). FDA opens a docket for the meeting; comments stay open for a defined window after it.",
        "Assemble the filing package: the final VOP report (PDF), plus any additional patient/caregiver comments collected online that were not read live.",
        "Submit electronically at Regulations.gov by searching the docket number and choosing 'Comment' / 'Submit a formal comment'; attach the report as a supporting document.",
        "Also send the report to FDA's PFDD program staff / your assigned liaison and to patientfocused@fda.hhs.gov, referencing your meeting.",
        "Note in the submission that this is patient experience input from an Externally-Led PFDD meeting and is not FDA-endorsed.",
        "Keep confirmation receipts and the tracking number; log them in SESSION_LEDGER.md.",
        "Share the filed report with your community, coalition partners, and (optionally) product developers and researchers.",
    ]


def publication_path():
    """Return guidance for adapting the VOP report into a peer-reviewed manuscript,
    including the hand-off to agentic-campaign-manuscript / paper-narrative skills."""
    return {
        "why": "A peer-reviewed article extends the reach and durability of the patient voice beyond the docket (e.g., the Phelan-McDermid VOP report was adapted into a 2024 journal article).",
        "section_mapping": {
            "Introduction": "Meeting overview + disease/drug-development rationale (from the LOI).",
            "Methods": "Methodology & limitations section — meeting design, recruitment, AI-assisted + human-reviewed coding, polling.",
            "Results": "Topic 1 and Topic 2 themes, representative quotes, and polling figures.",
            "Discussion": "Conclusion & next steps — implications for PFDD, unmet needs, treatment preferences.",
            "Limitations": "Convenience sample, self-selection, computational-coding caveat.",
        },
        "handoff": "Pass the assembled VOP dict + figures to the `paper-narrative` skill (structure/figures) and `agentic-campaign-manuscript` skill (drafting/rendering to DOCX); run `synthetic-peer-review` before submission.",
        "labeling": "State that themes were AI-assisted and human-reviewed; report is patient experience input, not a clinical trial.",
    }
