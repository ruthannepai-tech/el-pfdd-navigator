"""Runnable synthetic worked example for the voice-of-the-patient-report skill.

Disease: "Meridian Syndrome (MDS)" — a FICTIONAL ultra-rare pediatric neuromuscular
disorder. Host org "Meridian Alliance", partner "MDS Family Foundation". ALL names,
quotes, and numbers are SYNTHETIC / illustrative — NOT real patient data.

Run after loading the skill (its kernel.py defines assemble_vop / render_report /
docket_checklist / publication_path). Produces an FDA-structured VOP report (.md)
plus the docket checklist appendix.
"""
import json, os

def build_synthetic_inputs():
    profile = {
        "org": {"name": "Meridian Alliance", "disease": "Meridian Syndrome (MDS)",
                "coalition_partners": ["MDS Family Foundation"], "maturity": "small_established"},
        "lifecycle_stage": "report",
        "loi": {"status": "assigned", "submitted_date": "2025-03-10",
                "fda_liaison": "CDER PFDD Program Staff (synthetic)", "meeting_date_target": "2026-03-05"},
        "meeting": {"format": "virtual/hybrid", "moderator": "Independent moderator (synthetic)",
                    "topics": ["Topic 1: Most significant symptoms & daily-life impacts",
                               "Topic 2: Treatment approaches & preferences"],
                    "docket_number": "FDA-2026-N-XXXX (synthetic placeholder)", "polling_questions": []},
        "budget": {"tier": "standard"}, "data": {},
        "outputs": {"vop_report": None, "docket_submission": None, "publication": None},
        "assumptions": ["ALL names/quotes/numbers are SYNTHETIC — not real patient data."], "open_items": []}
    analysis = {
        "meta": {"n_participants": 128, "n_testimonials": 22, "n_docket_comments": 41,
                 "topics": ["topic1", "topic2"]},
        "themes": [
            {"theme_id":"T1a","label":"Progressive muscle fatigue limits daily activities","topic":"topic1",
             "frequency":19,"pct":86,"ai_generated":True,"representative_quotes":[
                {"quote":"By early afternoon my daughter's legs simply stop cooperating.","role":"caregiver","attribution":"Parent of a 9-year-old (synthetic)"}]},
            {"theme_id":"T2a","label":"Willing to accept treatment burden for slowed progression","topic":"topic2",
             "frequency":17,"pct":77,"ai_generated":True,"representative_quotes":[
                {"quote":"I'd take a weekly infusion in a heartbeat if it meant keeping the function she still has.","role":"caregiver","attribution":"Parent (synthetic)"}]},
        ],
        "polls": [
            {"question":"Which symptom most affects daily life?","topic":"topic1","n":124,"options":[
                {"label":"Muscle fatigue/weakness","count":71,"pct":57},
                {"label":"Swallowing/speech difficulty","count":28,"pct":23}]},
            {"question":"Most important goal for a new treatment?","topic":"topic2","n":122,"options":[
                {"label":"Slow or stop progression","count":78,"pct":64},
                {"label":"Reduce daily symptoms","count":14,"pct":11}]},
        ],
        "figures": [],
        "review": {"human_reviewed": True, "reviewer": "Meridian Alliance clinical advisor (synthetic)", "date": "2026-03-20"}}
    return profile, analysis

def main():
    profile, analysis = build_synthetic_inputs()
    sections = assemble_vop(profile, analysis)           # noqa: F821 (from kernel.py)
    out = render_report(sections, profile=profile, out_path="mds_vop_report.md", fmt="md")  # noqa: F821
    with open(out, "a") as fh:
        fh.write("\n\n---\n\n## Appendix A — Docket-filing checklist\n\n")
        for i, s in enumerate(docket_checklist(profile), 1):  # noqa: F821
            fh.write(f"{i}. {s}\n")
    print("Wrote", out)

if __name__ == "__main__":
    main()
