"""kernel.py for elpfdd-readiness - EL-PFDD Readiness & Decision Assessment.

Helpers: readiness_dimensions, score_readiness, recommend, render_readiness,
readiness_report, load_profile, save_profile.

Scores are SELF-ASSESSMENT inputs from the leader (0-4 per statement) - they are
NOT an FDA metric and NOT validated. The output is a NON-PRESCRIPTIVE snapshot
plus a go / build-first / hand-to-capacity-engine recommendation the leader
reviews and decides on. A handoff to patient-org-capacity-engine is PROPOSED,
never forced, when foundational capacity is thin. See SKILL.md.
"""
import json

SCALE_MAX = 4  # each statement rated 0 (not at all) .. 4 (fully in place)

# Five readiness dimensions (blueprint Stage 1). "foundational" dims (capacity,
# funding) gate the handoff-to-capacity-engine proposal. Leader rates each
# statement 0-4; have/build framing describes the two ends honestly.
DIMENSIONS = [
    {"key": "need", "name": "Identified need", "foundational": False,
     "statements": [
         "There is active or emerging drug development (trials, programs, or industry interest) in our disease.",
         "FDA or product developers would benefit from better understanding our patients' experience and needs.",
         "We can explain why the patient voice is currently under-represented in our disease area."],
     "have": "a clear drug-development rationale for gathering the patient voice now",
     "build": "the case for why FDA/developers need this input - map the drug-development activity and the gap first"},
    {"key": "community", "name": "Community readiness", "foundational": False,
     "statements": [
         "We can reach a representative range of patients and caregivers (ages, subtypes, severities).",
         "Our community is engaged and would turn out for a meeting and contribute testimonials.",
         "We have channels (registry, mailing list, social, clinics) to recruit speakers and survey respondents."],
     "have": "engaged reach across a representative range of your community",
     "build": "outreach and recruitment channels - community engagement is 'the key' to a representative meeting"},
    {"key": "coalition", "name": "Coalition", "foundational": False,
     "statements": [
         "There are other patient organizations or advocacy groups in our disease space.",
         "We have (or can build) working relationships with them to plan jointly.",
         "Potential partners are aligned enough to co-host or collaborate without conflict."],
     "have": "aligned partners to plan and share the load (FDA encourages a joint effort)",
     "build": "relationships with other groups in your disease space - or a plan to proceed solo if none exist"},
    {"key": "capacity", "name": "Organizational capacity", "foundational": True,
     "statements": [
         "We have staff or committed volunteers with time to dedicate over ~12-18 months.",
         "Someone can own the project (a planning-committee lead / project manager).",
         "We have basic operational infrastructure (org email, shared docs, ability to run events)."],
     "have": "the people, an owner, and the operational base to carry an 18-24 month effort",
     "build": "foundational org capacity - staff/volunteer time and a project owner (a capacity-engine job)"},
    {"key": "funding", "name": "Funding outlook", "foundational": True,
     "statements": [
         "We have, or can identify, sponsors or grants to cover a meeting budget.",
         "We could run a lean, low-resource version (e.g. folded into an existing meeting) if funds are tight.",
         "We have a path to a sponsorship liaison and to keeping the patient voice independent of funders."],
     "have": "a realistic funding path (or a viable lean plan) and independence guardrails",
     "build": "a funding path - identify sponsors before the LOI, or scope the FDA-endorsed lean route"},
]

BANDS = [(0.67, "have"), (0.34, "emerging"), (0.0, "build")]
BAND_LABEL = {"have": "You have this", "emerging": "Partly in place", "build": "You'd need to build this"}

SELF_ASSESS_CAVEAT_BASE = (
    "Self-assessment snapshot. Scores are the leader's own 0-4 self-ratings - "
    "NOT an FDA metric, NOT validated, and NOT a pass/fail. This is a decision aid the leader "
    "reviews and owns; the EL-PFDD meeting and its outputs are NOT FDA-endorsed. See SESSION_LEDGER.md.")
# Back-compat literal: default assumes the shipped synthetic worked example.
SELF_ASSESS_CAVEAT = (
    "SYNTHETIC / illustrative - Self-assessment snapshot. Scores are the leader's own 0-4 "
    "self-ratings - NOT an FDA metric, NOT validated, and NOT a pass/fail. This is a decision "
    "aid the leader reviews and owns; the EL-PFDD meeting and its outputs are NOT FDA-endorsed. "
    "See SESSION_LEDGER.md.")


def self_assess_caveat(synthetic=False):
    """Caveat line for readiness outputs. Pass synthetic=True ONLY for the demo/
    worked example; for a leader's real self-assessment leave it False so the
    output is not falsely stamped SYNTHETIC."""
    return ("SYNTHETIC / illustrative - " + SELF_ASSESS_CAVEAT_BASE) if synthetic else SELF_ASSESS_CAVEAT_BASE


def band_of(frac):
    for thresh, name in BANDS:
        if frac >= thresh:
            return name
    return "build"


def readiness_dimensions():
    """Return the five readiness dimensions with their self-assessment statements
    and have/build framing. Use this to collect the leader's 0-4 ratings."""
    return [dict(d) for d in DIMENSIONS]


def score_readiness(answers, synthetic=False):
    """Score a leader self-assessment. `answers` maps dimension key -> either a
    single 0-4 number or a list of 0-4 per-statement ratings. Returns per-dimension
    score/pct/band with have-or-build framing, plus an overall pct/band. Missing
    dimensions are flagged, not guessed. Not an FDA metric; not validated."""
    dims, total_frac, n_scored = {}, 0.0, 0
    for d in DIMENSIONS:
        raw = answers.get(d["key"])
        if raw is None:
            dims[d["key"]] = {"name": d["name"], "foundational": d["foundational"],
                              "answered": False, "framing": "Not yet assessed."}
            continue
        vals = [raw] if isinstance(raw, (int, float)) else list(raw)
        vals = [max(0, min(SCALE_MAX, float(v))) for v in vals]
        mean = sum(vals) / len(vals) if vals else 0.0
        frac = mean / SCALE_MAX
        band = band_of(frac)
        detail = d["have"] if band == "have" else (d["build"] if band == "build" else
                 "partly there on %s \u2014 strengthen the weak statements to get all the way" % d["have"])
        dims[d["key"]] = {"name": d["name"], "foundational": d["foundational"], "answered": True,
                          "score_0_4": round(mean, 2), "pct": round(frac * 100), "band": band,
                          "framing": "%s - %s." % (BAND_LABEL[band], detail),
                          "n_statements": len(vals)}
        total_frac += frac
        n_scored += 1
    overall = round(total_frac / n_scored * 100) if n_scored else 0
    return {"scale_max": SCALE_MAX, "dimensions": dims, "n_scored": n_scored,
            "overall_pct": overall, "overall_band": band_of(overall / 100.0),
            "caveat": self_assess_caveat(synthetic)}


def recommend(scores, synthetic=False):
    """Non-prescriptive recommendation from a score_readiness() result.
    Returns {decision, decision_label, reasons, next_moves (tiered)}. Decision is
    'go' | 'build_first' | 'hand_to_capacity_engine'. The capacity-engine handoff
    is PROPOSED, never forced - the leader decides."""
    dims = scores["dimensions"]
    answered = {k: v for k, v in dims.items() if v.get("answered")}
    build = [v["name"] for v in answered.values() if v.get("band") == "build"]
    found_thin = [v["name"] for v in answered.values()
                  if v.get("foundational") and v.get("band") == "build"]
    overall = scores["overall_pct"]
    reasons = []
    if found_thin:
        decision, label = "hand_to_capacity_engine", "Build the foundation first (consider patient-org-capacity-engine)"
        reasons.append("Foundational capacity is thin: %s. An EL-PFDD is an 18-24 month "
                       "undertaking; building that base first sets it up to succeed." % ", ".join(found_thin))
        reasons.append("This is a PROPOSAL - patient-org-capacity-engine can help build capacity/funding. "
                       "You decide whether to hand off, proceed lean, or wait.")
    elif overall >= 67 and not build:
        decision, label = "go", "Ready to move toward an EL-PFDD"
        reasons.append("Every dimension you assessed is in place or emerging (overall %d%%), with no "
                       "foundational gaps - a strong footing to begin planning." % overall)
    else:
        decision, label = "build_first", "Strengthen a few areas first, then proceed"
        if build:
            reasons.append("These areas read as not-yet-in-place: %s. They are addressable without a full "
                           "capacity rebuild." % ", ".join(build))
        reasons.append("Overall readiness is %d%%. Shore up the gaps, then revisit the go decision." % overall)
    for k, v in answered.items():
        if v.get("band") == "have":
            reasons.append("Strength: %s (%d%%)." % (v["name"], v["pct"]))
    nm = next_moves_for(decision)
    return {"decision": decision, "decision_label": label, "reasons": reasons,
            "next_moves": nm, "caveat": (scores.get("caveat") if isinstance(scores, dict) and scores.get("caveat") else self_assess_caveat(synthetic))}


def next_moves_for(decision):
    """Tiered next-move options (lean / standard / comprehensive) per decision."""
    if decision == "go":
        return {
            "lean": "Draft a brief LOI and fold the meeting into an existing event (FDA's low-resource path); use elpfdd-plan-budget for a lean timeline + budget.",
            "standard": "Stand up a small planning committee, run elpfdd-plan-budget for a standalone virtual/hybrid plan, and line up 1-2 sponsors before the LOI.",
            "comprehensive": "Convene the full coalition, build an in-person/hybrid plan and multi-sponsor budget, then submit the LOI ~12 months out."}
    if decision == "build_first":
        return {
            "lean": "Pick the single weakest area and make one concrete move (e.g. one coalition call, one funder email); re-score in a few weeks.",
            "standard": "Run a short readiness sprint on the gap areas, then re-run this assessment before drafting the LOI.",
            "comprehensive": "Set 2-3 month milestones for each gap dimension, assign owners, and gate the go decision on hitting them."}
    return {  # hand_to_capacity_engine
        "lean": "Keep the EL-PFDD as a stated goal; take one capacity step now (recruit a project owner or a first funder) and re-score.",
        "standard": "Consider handing off to patient-org-capacity-engine to build staff/funding capacity, with the EL-PFDD as the target milestone.",
        "comprehensive": "Run a full capacity-engine roadmap; return to the Navigator once foundational capacity and a funding path are in place."}


def render_readiness(scores, profile=None, out_path=None, recommendation=None, synthetic=None):
    """Radar snapshot of the five readiness dimensions with the have-threshold ring
    marked and a synthetic/self-assessment caveat on its face. Load figure-style +
    apply_figure_style() first for publication styling. Returns (fig, path)."""
    import numpy as np
    import matplotlib.pyplot as plt
    if out_path is None:
        out_path = "elpfdd_readiness_snapshot.png"
    disease = ((profile or {}).get("org") or {}).get("disease", "your disease")
    grey = globals().get("META_GREY", "#666666")
    band_col = {"have": "#55A868", "emerging": "#DD8452", "build": "#C44E52"}
    order = [d["key"] for d in DIMENSIONS]
    names = [scores["dimensions"][k]["name"] for k in order]
    pcts = [scores["dimensions"][k].get("pct", 0) if scores["dimensions"][k].get("answered") else 0 for k in order]
    ang = np.linspace(0, 2 * np.pi, len(order), endpoint=False)
    ang_c = np.concatenate([ang, ang[:1]])
    vals_c = np.array(pcts + pcts[:1])
    fig, ax = plt.subplots(figsize=(7.2, 7.0), subplot_kw={"polar": True})
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.fill_between(np.linspace(0, 2 * np.pi, 200), 67, 100, color="#55A868", alpha=0.06, zorder=0)
    ax.plot(np.linspace(0, 2 * np.pi, 200), [67] * 200, color="#55A868", lw=0.8, ls="--", zorder=1)
    ax.plot(ang_c, vals_c, color="#4C72B0", lw=2, zorder=3)
    ax.fill(ang_c, vals_c, color="#4C72B0", alpha=0.18, zorder=2)
    for a, k, v in zip(ang, order, pcts):
        b = scores["dimensions"][k]
        col = band_col.get(b.get("band", "build"), grey) if b.get("answered") else grey
        ax.scatter([a], [v], color=col, s=55, zorder=4, edgecolor="white", linewidth=0.8)
    ax.set_xticks(ang)
    ax.set_xticklabels([n + ("*" if DIMENSIONS[i]["foundational"] else "") for i, n in enumerate(names)], fontsize=9)
    ax.set_ylim(0, 100)
    ax.set_yticks([34, 67, 100])
    ax.set_yticklabels(["build", "emerging", "have"], fontsize=7, color=grey)
    sub = "overall %d%%" % scores["overall_pct"]
    if recommendation:
        sub += "  \u00b7  %s" % recommendation.get("decision_label", "")
    ax.set_title("EL-PFDD readiness self-assessment \u2014 %s\n%s   (* = foundational)" % (disease, sub),
                 fontsize=11, pad=24)
    fig.text(0.5, 0.015, (scores.get('caveat') if isinstance(scores, dict) and scores.get('caveat') else self_assess_caveat(bool(synthetic))), fontsize=6, color=grey, style="italic", ha="center", wrap=True)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    return fig, out_path


def readiness_report(scores, recommendation, profile=None, out_path=None, synthetic=None):
    """Write a plain-language readiness report (markdown) with the per-dimension
    have/build snapshot, the recommendation + reasons, and tiered next moves.
    Caveats and SESSION_LEDGER.md reference are on its face. Returns the path."""
    if out_path is None:
        out_path = "elpfdd_readiness_report.md"
    org = (profile or {}).get("org") or {}
    disease = org.get("disease", "[disease]")
    L = ["# EL-PFDD Readiness & Decision Assessment \u2014 %s" % disease, "",
         "*Prepared for %s. This is a **self-assessment decision aid**, not a prescription and not an "
         "FDA metric. Scores are the leader's own 0-4 ratings; they are not validated. The EL-PFDD meeting "
         "and its outputs are not FDA-endorsed. See SESSION_LEDGER.md for assumptions and open items.*"
         % org.get("name", "[organization]"), "",
         "## Recommendation: %s" % recommendation["decision_label"], ""]
    for r in recommendation["reasons"]:
        L.append("- %s" % r)
    L += ["", "*A handoff to patient-org-capacity-engine (if noted) is a PROPOSAL - you decide.*", "",
          "## Readiness snapshot", "",
          "Overall: **%d%%** (%s). Each dimension is framed as *you have this* / *partly in place* / "
          "*you'd need to build this* - none is a pass or fail." % (scores["overall_pct"], scores["overall_band"]),
          "", "| Dimension | Score | Band | You have this / you'd need to build this |",
          "|---|---|---|---|"]
    for d in DIMENSIONS:
        v = scores["dimensions"][d["key"]]
        star = " *(foundational)*" if d["foundational"] else ""
        if v.get("answered"):
            L.append("| %s%s | %d%% | %s | %s |" % (v["name"], star, v["pct"], v["band"], v["framing"]))
        else:
            L.append("| %s%s | \u2014 | not assessed | %s |" % (v["name"], star, v["framing"]))
    L += ["", "## Tiered next moves", "",
          "Options to choose from - lean, standard, or comprehensive. The leader decides which fits.", ""]
    for tier in ("lean", "standard", "comprehensive"):
        L.append("- **%s** \u2014 %s" % (tier.capitalize(), recommendation["next_moves"][tier]))
    L += ["", "---", "*%s*" % (scores.get("caveat") if isinstance(scores, dict) and scores.get("caveat") else self_assess_caveat(bool(synthetic)))]
    with open(out_path, "w") as f:
        f.write("\n".join(L))
    return out_path


def load_profile(path="elpfdd_project_profile.json"):
    """Load the shared profile object; return {} if absent."""
    import os
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def save_profile(profile, scores=None, recommendation=None, path="elpfdd_project_profile.json"):
    """Write the readiness result back into the shared profile under 'readiness'."""
    profile = dict(profile or {})
    r = {}
    if scores:
        r["overall_pct"] = scores["overall_pct"]
        r["overall_band"] = scores["overall_band"]
        r["dimensions"] = {k: {"pct": v.get("pct"), "band": v.get("band"),
                               "foundational": v.get("foundational")}
                           for k, v in scores["dimensions"].items()}
        r["provenance"] = "Leader self-assessment (0-4 per statement); not an FDA metric; not validated."
    if recommendation:
        r["decision"] = recommendation["decision"]
        r["decision_label"] = recommendation["decision_label"]
        r["reasons"] = recommendation["reasons"]
        r["next_moves"] = recommendation["next_moves"]
    profile["readiness"] = r
    with open(path, "w") as f:
        json.dump(profile, f, indent=2)
    return path
