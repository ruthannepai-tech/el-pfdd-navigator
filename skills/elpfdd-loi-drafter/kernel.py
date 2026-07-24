"""kernel.py for elpfdd-loi-drafter - LOI & FDA Correspondence Drafter.

Helpers: loi_structure, draft_loi, submission_checklist, liaison_followup_templates,
load_profile, save_loi. The long LOI body and email templates live in
assets/templates/ and are read at call time to keep this sidecar lean.

The LOI is the formal request to FDA for an Externally-Led PFDD meeting. draft_loi()
returns an AI-DRAFTED starting point the leader must edit and OWN - never a finished
letter. FDA-process facts are verified per blueprint 9 / SESSION_LEDGER.md (LOI ~3pp on
FDA's current page, ~5pp in older guidance; submitted ~1 year before the meeting to
patientfocused@fda.hhs.gov; reviewed quarterly; a liaison is assigned; an LOI does NOT
guarantee a meeting or FDA participation; contents may be posted publicly). The meeting
and its outputs are NOT FDA-endorsed. See SKILL.md.
"""
import json

FDA_EMAIL = "patientfocused@fda.hhs.gov"
AI_LABEL = ("AI-DRAFTED STARTING POINT - computational first draft, not legal advice and not a "
            "finished letter. A named human at the organization must review, correct, and OWN every "
            "claim, date, and number before this is sent to FDA.")
NOT_ENDORSED = ("An EL-PFDD meeting and its products are planned and hosted by the patient organization; "
                "they are NOT FDA-sponsored or FDA-endorsed. FDA decides its level of participation case "
                "by case and an LOI does not guarantee a meeting or FDA participation.")
PAGE_NOTE = ("Length nuance: FDA's current Planning an EL-PFDD Meeting webpage describes a brief LOI of "
             "about 3 pages; older LOI guidance referenced about 5 pages. This draft targets ~3 pages. "
             "Confirm the current expectation on FDA's website before submitting (see SESSION_LEDGER.md).")

LOI_STRUCTURE = [
    ("Organization & primary contact", "Who is submitting and the single primary point of contact.",
     "Name the host org, coalition partners, and ONE primary contact (name, role, email, phone). This contact may be posted publicly."),
    ("Purpose of the meeting", "A brief statement requesting an EL-PFDD meeting, modeled on FDA's PFDD process.",
     "State plainly that the org requests to host an EL-PFDD meeting on the disease - about patient experience, not any product."),
    ("Value of the patient input in the drug-development context", "Why patient/caregiver perspectives on THIS disease matter for drug development now.",
     "Cover disease burden, treatment landscape / unmet need, active or anticipated drug development, and why patient input would inform benefit-risk and endpoints. Source every fact; do not invent statistics."),
    ("Proposed meeting plan", "Key logistical details of the planned meeting.",
     "Give proposed date (~1 year out), format, the two FDA topics, target attendance/representativeness, the moderator plan, and how testimony, polling, and written comment are collected."),
    ("Collaboration & coalition", "Efforts to work jointly with other organizations in the disease space.",
     "Name coalition partners and outreach to other groups; FDA strongly encourages a joint, aligned effort."),
    ("Organizational capacity", "That the organization can plan and execute the meeting.",
     "Briefly note community reach, prior events, and the planning team. FDA states planning need not be resource-intensive."),
    ("Public-transparency acknowledgment", "Acknowledgment that LOI contents may be made public on FDA's website.",
     "Include an explicit sentence acknowledging FDA may post the LOI contents, and that the org will make efforts to collaborate with other disease-area orgs."),
]


def loi_structure():
    """Return the FDA LOI section structure as a list of dicts (section, fda_wants, guidance)."""
    return [{"section": s, "fda_wants": w, "guidance": g} for s, w, g in LOI_STRUCTURE]


def load_profile(path="elpfdd_project_profile.json"):
    """Load the shared profile object; return {} if absent."""
    import os
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def asset_dir():
    """Absolute path to this skill's assets/templates dir (via the sidecar's own location)."""
    import os, sys
    here = os.path.dirname(sys._getframe().f_code.co_filename)
    if not here:
        raise RuntimeError("skill dir unavailable in this runtime")
    return os.path.join(here, "assets", "templates")


def draft_loi(profile=None, out_path=None):
    """Return (and optionally write) a ~3-page AI-DRAFTED LOI in markdown. Reads
    org/loi/meeting fields; leaves [bracketed] placeholders where SOURCED content is
    required (never invents statistics). The leader must review, edit, and OWN it."""
    import os
    profile = profile or {}
    org, loi, mtg = (profile.get(k) or {} for k in ("org", "loi", "meeting"))
    partners = org.get("coalition_partners") or []
    pstr = ", ".join(partners) if partners else "[coalition partners, if any]"
    disease = org.get("disease", "[Disease]")
    name = org.get("name", "[Organization name]")
    topics = mtg.get("topics") or ["The most significant symptoms and daily-life impacts",
                                   "Current treatment approaches and treatment preferences"]
    with open(os.path.join(asset_dir(), "loi_template.md")) as f:
        tmpl = f.read()
    md_out = tmpl.format(
        fda_email=FDA_EMAIL, disease=disease, org_name=name,
        submitted_by=name + ((" (with " + pstr + ")") if partners else ""),
        meeting_date=loi.get("meeting_date_target", "[target meeting date ~1 year out]"),
        ai_label=AI_LABEL, not_endorsed=NOT_ENDORSED, page_note=PAGE_NOTE,
        fmt=mtg.get("format", "[virtual/hybrid/in-person]"),
        t1=topics[0] if topics else "Symptoms and daily-life impacts",
        t2=topics[1] if len(topics) > 1 else "Treatment approaches and preferences",
        moderator=mtg.get("moderator") or "[moderator - a skilled volunteer or professional facilitator]",
        joint=("This will be a joint effort with %s." % pstr) if partners
              else "We are engaging other organizations in the disease area (see Section 5).",
        collab=("This meeting is planned jointly with %s. " % pstr) if partners
               else "We are reaching out to other organizations active in this disease area. ")
    if out_path:
        with open(out_path, "w") as f:
            f.write(md_out)
    return md_out


def submission_checklist(profile=None):
    """Return the LOI submission checklist as markdown (steps + FDA expectations)."""
    profile = profile or {}
    disease = (profile.get("org") or {}).get("disease", "your disease")
    md = (profile.get("loi") or {}).get("meeting_date_target", "[target meeting date]")
    rows = [
        ("Human review & ownership", "A named person at the org has reviewed, corrected, and OWNS every claim, date, and number in the draft."),
        ("Replace all placeholders", "No [bracketed] placeholders remain; all statistics are sourced, none invented."),
        ("Confirm length", "Trim to ~3 pages (FDA's current page); older guidance said ~5 pages - check FDA's website."),
        ("Timing", "Submit ~1 year before the proposed meeting date (%s)." % md),
        ("Primary contact", "One primary contact named; the org accepts it may be posted publicly."),
        ("Transparency acknowledgment", "The LOI states FDA may post its contents publicly."),
        ("Collaboration statement", "The LOI describes efforts to collaborate with other disease-area orgs."),
        ("Send to FDA", "Email the LOI (PDF) to %s." % FDA_EMAIL),
        ("Set review expectation", "FDA reviews LOIs on a QUARTERLY schedule (~4x/year); expect a wait."),
        ("Await liaison assignment", "On review, FDA assigns a CDER PFDD Staff liaison as your primary point of contact."),
        ("Log it", "Record submission date, receipts, and any response in SESSION_LEDGER.md; update loi.status."),
    ]
    head = ["# EL-PFDD LOI submission checklist - %s" % disease, "",
            "*AI-drafted guidance. FDA-process facts verified per blueprint 9 / SESSION_LEDGER.md. The "
            "meeting and its outputs are NOT FDA-endorsed; an LOI does not guarantee a meeting or FDA "
            "participation. Not legal advice.*", "", "| ok | Step | Detail |", "|---|---|---|"]
    return "\n".join(head + ["| [ ] | %s | %s |" % (s, d) for s, d in rows])


def liaison_followup_templates():
    """Return AI-drafted follow-up email templates (markdown) for the assigned FDA liaison."""
    import os
    b = ("*AI-drafted template - edit and own before sending. Not legal advice. The meeting/outputs are "
         "not FDA-endorsed. See SESSION_LEDGER.md.*\n\n")
    with open(os.path.join(asset_dir(), "liaison_emails.json")) as f:
        T = json.load(f)
    return {k: b + v.replace("{fda_email}", FDA_EMAIL) for k, v in T.items()}


def save_loi(profile, draft_path=None, checklist_path=None, status="drafting",
             path="elpfdd_project_profile.json"):
    """Write LOI output metadata into the shared profile under loi/ and outputs/,
    preserving all other existing profile keys (budget, data, plan_timeline, etc.)."""
    profile = dict(profile or {})
    loi = profile.setdefault("loi", {})
    loi["status"] = status
    loi.setdefault("fda_email", FDA_EMAIL)
    profile.setdefault("outputs", {})["loi_draft"] = {
        "draft_path": draft_path, "checklist_path": checklist_path,
        "ai_drafted": True, "human_reviewed": False, "not_fda_endorsed": True}
    with open(path, "w") as f:
        json.dump(profile, f, indent=2)
    return path
