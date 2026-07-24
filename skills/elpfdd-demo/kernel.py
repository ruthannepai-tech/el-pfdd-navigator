"""EL-PFDD Navigator onboarding demo helpers.

demo_tour() / example_prompts() / demo_artifacts() return strings or lists.
run_quickstart_demo() runs a fast synthetic slice (readiness + timeline + budget)
by importing the sibling EL-PFDD skill kernels from the skills directory.
All top-level names are defs or literal constants (sidecar-gate safe).
"""

SKILLS = [
    "elpfdd-readiness", "elpfdd-loi-drafter", "elpfdd-plan-budget",
    "elpfdd-funding-industry", "elpfdd-meeting-design", "elpfdd-speaker-support",
    "patient-voice-analysis", "voice-of-the-patient-report",
]

DEMO_DISEASE = "Meridian Syndrome (MDS)"

TOUR = """
================ EL-PFDD NAVIGATOR - GUIDED TOUR ================

WHAT THIS IS
The EL-PFDD Navigator helps a patient-led organization plan and run an
Externally-Led Patient-Focused Drug Development (EL-PFDD) meeting with the FDA:
a public meeting where your community tells the FDA, in its own words, what it is
like to live with the disease and what it wants from treatments. The Navigator
walks you from "should we do this?" all the way to filing the Voice of the
Patient report - and turning it into a publication.

WHO IT IS FOR
You - a patient-organization leader. You are the expert in your community. You do
NOT need to be a scientist. Everything the Navigator produces is OPTIONS TO
REVIEW, tiered lean / standard / comprehensive, so you can pick what fits your
budget and capacity. It is never a prescription. You decide.

HOW TO TALK TO IT
Just describe your situation in plain language. The Navigator runs a short
discovery interview (your disease, your org, your community size, coalition
partners, budget outlook, where you are in the process, and what you want from
this session), then offers the skills that fit your stage. It never re-asks what
you already told it. You can stop, change direction, or ask "why" at any point.

THE JOURNEY - 5 PHASES, 11 STAGES
  Phase A - Readiness & decision      : are we ready? is it worth it?
  Phase B - Securing the slot         : Letter of Intent -> FDA acceptance & liaison
  Phase C - Build-out                 : plan, budget, funding, meeting design
  Phase D - Community & data          : collect stories, run the meeting, poll, analyze
  Phase E - Report-out & impact       : Voice of the Patient report, docket, publication
End to end this is typically ~18-24 months. Active build-out starts when the FDA
ACCEPTS your meeting request (not a fixed date), and deadlines back-plan from the
meeting day.

THE EIGHT SKILLS (and when each is used)
  1. elpfdd-readiness          (Phase A) - scored self-assessment + go/build-first/handoff
  2. elpfdd-loi-drafter        (Phase B) - ~3-page LOI draft + submission checklist
  3. elpfdd-plan-budget        (Phase C) - ~18-24 mo timeline (Gantt) + 3-tier budget
  4. elpfdd-funding-industry   (Phase C) - sponsor map + outreach + independence guardrails
  5. elpfdd-meeting-design     (Phase C) - agenda, discussion + polling banks, run-of-show
  6. elpfdd-speaker-support    (Phase C/D) - representation matrix, coaching, accessibility
  7. patient-voice-analysis    (Phase D) - testimonials + polls -> coded themes + figures
  8. voice-of-the-patient-report (Phase E) - FDA-structured VOP report + docket + paper
One shared elpfdd_project_profile.json threads through every skill, so each stage
builds on the last.

HOW OUTPUTS WORK
Each skill produces real files - a Gantt chart, a budget table, an LOI draft, an
agenda, coded themes, a full report. They are saved as artifacts you can open,
edit, and own. Cost figures are illustrative RANGES anchored to a real disclosed
example (a Phelan-McDermid EL-PFDD reported ~$80,000); your number will vary.

SAFETY & INTEGRITY (never broken)
- Facts are sourced; no invented dates, costs, or citations.
- AI-assisted coding/themes are labeled computational and human-review-gated -
  never presented as clinical or validated results.
- Not medical, legal, or financial advice; disclaimers point you to professionals.
- Patient privacy and consent are protected.
- The meeting is about the DISEASE, not any product; it and its outputs are NOT
  FDA-endorsed.
- An append-only SESSION_LEDGER.md logs assumptions and open items; the Navigator
  stops and asks at hard gates (something unverifiable, an ambiguous fork, an
  irreversible or costly step).

HANDOFFS
If your organization needs to build foundational capacity first (coalition,
funding path, community data), the Navigator will PROPOSE a handoff to the
patient-org capacity engine - never force it. It also accepts handoffs down from
that engine when an EL-PFDD is the recommended next move.

NEXT
Ask for the quickstart demo to see real output on a synthetic example, or just
tell the Navigator about your disease to start the discovery interview.
================================================================
"""

PROMPTS = [
    "Give me the quickstart demo so I can see what the outputs look like.",
    "We're a small foundation for <disease>. Are we even ready to do an EL-PFDD?",
    "Walk me through the whole journey for <disease>, step by step.",
    "Help me draft a Letter of Intent to the FDA for <disease>.",
    "Build me an ~18-24 month timeline and a tiered budget for a hybrid meeting.",
    "How do we fund this, and how do we keep sponsors independent from the content?",
    "Design the meeting agenda and the live-polling questions for our two FDA topics.",
    "Help us recruit and support speakers so the panel reflects our community.",
    "We have testimonials and poll results - analyze them into themes for the report.",
    "Assemble our Voice of the Patient report and tell me how to file it to the docket.",
]


def demo_tour():
    """Return the full narrated onboarding walkthrough (str)."""
    return TOUR


def example_prompts():
    """Return copy-paste starter prompts a new user can send (list of str)."""
    return list(PROMPTS)


def demo_skills_root(skills_dir=None):
    import os, sys
    if skills_dir:
        return skills_dir
    here = os.path.dirname(sys._getframe().f_code.co_filename)
    # here == .../skills/elpfdd-demo ; parent is the skills root
    return os.path.dirname(here) if here else "skills"


def demo_load_kernel(skill_name, skills_dir=None):
    import os, importlib.util
    root = demo_skills_root(skills_dir)
    path = os.path.join(root, skill_name, "kernel.py")
    spec = importlib.util.spec_from_file_location(skill_name.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def demo_artifacts():
    """Index of the bundled synthetic Meridian Syndrome worked-example outputs.

    Returns a dict {skill_name: [example output filenames]} so a new user knows
    which real deliverables to open. These ship with each skill's worked example.
    """
    return {
        "elpfdd-readiness": ["elpfdd_readiness_snapshot_SYNTHETIC.png",
                              "elpfdd_readiness_report_SYNTHETIC.md"],
        "elpfdd-loi-drafter": ["elpfdd_loi_draft_MDS.md",
                               "elpfdd_loi_submission_checklist_MDS.md"],
        "elpfdd-plan-budget": ["MDS_elpfdd_timeline_gantt.png",
                               "MDS_elpfdd_budget_tiers.png",
                               "MDS_elpfdd_budget_tiers.csv",
                               "MDS_elpfdd_milestone_checklist.md"],
        "elpfdd-funding-industry": ["mds_prospect_map_SYNTHETIC.png",
                                    "mds_funding_playbook_SYNTHETIC.md",
                                    "mds_independence_policy_SYNTHETIC.md"],
        "elpfdd-meeting-design": ["mds_meeting_design_kit.md",
                                  "mds_polling_questions.csv"],
        "elpfdd-speaker-support": ["representation_matrix_SYNTHETIC.png",
                                   "accessibility_checklist_SYNTHETIC.md",
                                   "speaker_prep_onepager_SYNTHETIC.md"],
        "patient-voice-analysis": ["patient_voice_synthesis_SYNTHETIC.png",
                                   "coded_testimonials_SYNTHETIC.csv"],
        "voice-of-the-patient-report": ["MDS_Voice_of_the_Patient_Report.pdf",
                                        "MDS_Voice_of_the_Patient_Report.md"],
    }


def demo_profile():
    return {
        "org": {"name": "Meridian Alliance", "disease": DEMO_DISEASE},
        "meeting": {"format": "hybrid"},
        "loi": {"meeting_date_target": "2027-07-15"},
    }


def run_quickstart_demo(outdir=None, skills_dir=None):
    """Run a fast synthetic slice end-to-end and write figures + a README.

    Produces (on the SYNTHETIC Meridian Syndrome example, no LLM / no network):
      - a readiness snapshot radar (labeled SYNTHETIC),
      - an ~18-24 month timeline Gantt,
      - a three-tier budget table (CSV + figure).
    Returns a dict of output paths. Save them with save_artifacts(...).
    """
    import os
    if outdir is None:
        outdir = "elpfdd_demo_out"
    os.makedirs(outdir, exist_ok=True)
    profile = demo_profile()
    out = {}

    # 1) Readiness (synthetic self-assessment)
    rk = demo_load_kernel("elpfdd-readiness", skills_dir)
    answers = {"need": [4, 4, 3], "community": [3, 3, 2], "coalition": [3, 2, 3],
               "capacity": [1, 2, 1], "funding": [1, 1, 2]}
    scores = rk.score_readiness(answers, synthetic=True)
    rec = rk.recommend(scores, synthetic=True)
    p_read = os.path.join(outdir, "demo_readiness_snapshot.png")
    rk.render_readiness(scores, profile=profile, recommendation=rec,
                        out_path=p_read, synthetic=True)
    out["readiness_snapshot"] = p_read
    out["readiness_decision"] = rec.get("decision") or rec.get("decision_label")

    # 2) Timeline Gantt
    pb = demo_load_kernel("elpfdd-plan-budget", skills_dir)
    tl = pb.build_timeline(profile=profile)
    p_gantt = os.path.join(outdir, "demo_timeline_gantt.png")
    pb.render_gantt(tl, profile=profile, out_path=p_gantt)
    out["timeline_gantt"] = p_gantt

    # 3) Tiered budget (CSV + figure)
    p_csv = os.path.join(outdir, "demo_budget_tiers.csv")
    p_fig = os.path.join(outdir, "demo_budget_tiers.png")
    pb.render_budget_table(profile=profile, out_csv=p_csv, out_fig=p_fig)
    out["budget_csv"] = p_csv
    out["budget_fig"] = p_fig

    # 4) README
    readme = os.path.join(outdir, "DEMO_README.md")
    lines = [
        "# EL-PFDD Navigator - quickstart demo (SYNTHETIC)",
        "",
        "Generated on the fictional **Meridian Syndrome (MDS)** example - all data",
        "is synthetic / illustrative, not real patient data, and not FDA-endorsed.",
        "",
        "This packet shows three of the eight skills in action:",
        "",
        "- **demo_readiness_snapshot.png** - a scored readiness self-assessment",
        "  (elpfdd-readiness). Recommendation for this synthetic org: "
        + str(out["readiness_decision"]) + ".",
        "- **demo_timeline_gantt.png** - an ~18-24 month plan mapped to the",
        "  11-stage lifecycle, build-out anchored to FDA acceptance (elpfdd-plan-budget).",
        "- **demo_budget_tiers.csv / .png** - a lean / standard / comprehensive",
        "  budget with illustrative ranges anchored to a disclosed ~$80k example.",
        "",
        "The full suite also drafts your LOI, plans funding with independence",
        "guardrails, designs the meeting agenda and polls, supports speakers,",
        "analyzes the patient voice, and assembles the Voice of the Patient report.",
        "",
        "Costs are illustrative ranges - your number will vary. Not medical, legal,",
        "or financial advice. See SESSION_LEDGER.md.",
    ]
    with open(readme, "w") as f:
        f.write("\n".join(lines))
    out["readme"] = readme
    return out
