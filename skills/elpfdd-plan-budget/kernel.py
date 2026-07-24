"""kernel.py for elpfdd-plan-budget - EL-PFDD Project Plan & Budget Builder.

Helpers: build_timeline, render_gantt, build_budget, render_budget_table,
milestone_checklist, load_profile, save_profile.
Timeline is anchored on TWO events: the meeting date (back-planning anchor for
downstream deadlines) and FDA ACCEPTANCE of the meeting request (t0 for build-out
workstreams; the LOI->acceptance gap is variable, so acceptance drives when active
planning begins). All costs are ILLUSTRATIVE RANGES anchored to disclosed real
examples - never a single invented cost as fact. All outputs carry
synthetic/illustrative and not-FDA-endorsed caveats. See SKILL.md.
"""
import json
import calendar
from datetime import date

# ---- 11-stage lifecycle. start/end = (anchor, months). anchor in {meeting, acceptance}. ----
LIFECYCLE_STAGES = [
    {"num": 1,  "name": "Readiness assessment",                        "phase": "A \u00b7 Readiness & decision", "start": ("meeting", -18), "end": ("meeting", -14)},
    {"num": 2,  "name": "Collaboration & coalition",                   "phase": "A \u00b7 Readiness & decision", "start": ("meeting", -16), "end": ("meeting", -12)},
    {"num": 3,  "name": "Letter of Intent (LOI) to FDA",               "phase": "B \u00b7 Securing the slot",     "start": ("meeting", -13), "end": ("meeting", -12)},
    {"num": 4,  "name": "FDA review \u2192 acceptance & liaison",       "phase": "B \u00b7 Securing the slot",     "start": ("meeting", -12), "end": ("acceptance", 0)},
    {"num": 5,  "name": "Planning committee & project plan",           "phase": "C \u00b7 Build-out (from acceptance)", "start": ("acceptance", 0), "end": ("meeting", -2)},
    {"num": 6,  "name": "Budget & funding / sponsorship",              "phase": "C \u00b7 Build-out (from acceptance)", "start": ("acceptance", 0), "end": ("meeting", -4)},
    {"num": 7,  "name": "Industry & stakeholder engagement",           "phase": "C \u00b7 Build-out (from acceptance)", "start": ("acceptance", 1), "end": ("meeting", -3)},
    {"num": 8,  "name": "Meeting design (agenda, polling, moderator)", "phase": "C \u00b7 Build-out (from acceptance)", "start": ("acceptance", 2), "end": ("meeting", -1)},
    {"num": 9,  "name": "Pre-meeting survey & community outreach",     "phase": "D \u00b7 Engagement & data",     "start": ("acceptance", 1), "end": ("meeting", -1)},
    {"num": 10, "name": "Speaker recruitment, support & the meeting",  "phase": "D \u00b7 Engagement & data",     "start": ("meeting", -6),  "end": ("meeting", 0)},
    {"num": 11, "name": "Voice of the Patient report, docket & paper", "phase": "E \u00b7 Report-out & impact",   "start": ("meeting", 0),   "end": ("meeting", 6)},
]

# ---- Cross-cutting / conditional workstreams. formats=None means all formats. ----
WORKSTREAMS = [
    {"name": "Collect patient/participant stories (ongoing)",         "start": ("acceptance", 0),  "end": ("meeting", 0),  "formats": None,
     "note": "Starts at FDA acceptance and runs THROUGHOUT; feeds testimonials & data collection - not just speaker prep at the end."},
    {"name": "AV planning (captioning, tech rehearsal, platform/vendor)", "start": ("acceptance", 2), "end": ("meeting", 0), "formats": None,
     "note": "ALL formats: platform + live captioning + tech rehearsal (virtual); AV vendor + on-site tech (in-person/hybrid)."},
    {"name": "Story-telling coaching for patient speakers",           "start": ("meeting", -7),    "end": ("meeting", -4), "formats": None,
     "note": "~4-7 months before the meeting; helps speakers shape lived-experience testimony."},
    {"name": "Location selection & event planning",                  "start": ("acceptance", 0),  "end": ("meeting", -2), "formats": ("in_person", "hybrid"),
     "note": "IN-PERSON / HYBRID only: venue, logistics, accessibility on site."},
]

MILESTONES = [
    {"label": "LOI submitted to FDA",                                  "anchor": "meeting",    "month": -12},
    {"label": "FDA accepts meeting & liaison assigned (build-out begins)", "anchor": "acceptance", "month": 0},
    {"label": "Story collection underway",                             "anchor": "acceptance", "month": 0},
    {"label": "Sponsors secured",                                      "anchor": "meeting",    "month": -6},
    {"label": "Location & event plan set",                             "anchor": "meeting",    "month": -5, "formats": ("in_person", "hybrid")},
    {"label": "Pre-meeting survey fielded",                            "anchor": "meeting",    "month": -4},
    {"label": "Speaker story-telling coaching done",                   "anchor": "meeting",    "month": -4},
    {"label": "Agenda & polling locked",                              "anchor": "meeting",    "month": -2},
    {"label": "AV / tech rehearsal complete",                         "anchor": "meeting",    "month": -1},
    {"label": "Speakers confirmed",                                    "anchor": "meeting",    "month": -1},
    {"label": "EL-PFDD meeting held",                                  "anchor": "meeting",    "month": 0},
    {"label": "VOP report filed to docket",                            "anchor": "meeting",    "month": 4},
]

PHASE_COLORS = {"A": "#4C72B0", "B": "#DD8452", "C": "#55A868", "D": "#C44E52", "E": "#8172B3"}
WORKSTREAM_COLOR = "#B8860B"

# ---- Tiered budget model: illustrative ranges (USD), per-tier (low, high) ----
BUDGET_LINE_ITEMS = [
    {"item": "Platform / venue & A/V", "essential": True,
     "lean": (0, 500), "standard": (1000, 5000), "comprehensive": (8000, 25000),
     "note": "Lean = reuse an existing webinar/annual-meeting platform. Comprehensive = in-person venue + AV + hybrid streaming."},
    {"item": "Moderator / facilitator", "essential": True,
     "lean": (0, 2000), "standard": (2000, 8000), "comprehensive": (5000, 15000),
     "note": "May be a skilled volunteer or community member (lean) or a professional facilitator (comprehensive)."},
    {"item": "Captioning & accessibility", "essential": True,
     "lean": (300, 1500), "standard": (1500, 5000), "comprehensive": (3000, 8000),
     "note": "Live CART captioning, interpretation, sensory accommodations. Accessibility is core, not optional, to a representative meeting."},
    {"item": "Travel stipends (speakers/caregivers)", "essential": False,
     "lean": (0, 0), "standard": (2000, 10000), "comprehensive": (10000, 30000),
     "note": "$0 for a virtual meeting; scales with in-person patient & caregiver speakers reimbursed."},
    {"item": "Survey tooling", "essential": False,
     "lean": (0, 500), "standard": (500, 2000), "comprehensive": (1000, 4000),
     "note": "Free-tier survey tools suffice for a lean pre-meeting survey; paid tiers add panels/logic."},
    {"item": "Design / printing", "essential": False,
     "lean": (0, 500), "standard": (500, 3000), "comprehensive": (2000, 8000),
     "note": "Slides, program, signage. Largely digital and near-zero for virtual meetings."},
    {"item": "Report production (VOP)", "essential": True,
     "lean": (0, 2000), "standard": (3000, 12000), "comprehensive": (8000, 20000),
     "note": "In-house writing keeps this low. Per FDA's stated EL-PFDD planning guidance, hiring scientific writers is discouraged when resources are limited - begin early instead (FDA guidance, verified 2026-07-24; see SESSION_LEDGER.md)."},
    {"item": "Publication fees (APC)", "essential": False,
     "lean": (0, 0), "standard": (0, 3000), "comprehensive": (2000, 5000),
     "note": "Optional open-access article-processing charge if the VOP report is adapted into a peer-reviewed paper."},
]

TIER_BLURB = {
    "lean": "Lean \u2014 folded into an existing meeting, virtual, volunteer-run. Per FDA's stated EL-PFDD planning guidance, planning need not be resource-intensive, so this is a legitimate low-resource path, not a compromise (FDA PFDD/LOI guidance, verified 2026-07-24; see SESSION_LEDGER.md).",
    "standard": "Standard \u2014 standalone virtual or hybrid meeting with modest sponsorship.",
    "comprehensive": "Comprehensive \u2014 in-person, multi-partner, professionally supported.",
}

COST_CAVEAT = ("Illustrative ranges. Only the ~$80,000 whole-meeting TOTAL is anchored to a disclosed real "
               "example (a Phelan-McDermid EL-PFDD, reported by its sponsor CureSHANK; other meetings ran leaner "
               "by folding into existing events). The individual LINE-ITEM ranges are planning estimates, not "
               "sourced quotes \u2014 get real vendor quotes before you budget. These are NOT a prescription; your "
               "actual cost depends on format, partners, and in-house capacity. Not financial advice.")

FDA_GUIDANCE_NOTE = ("FDA states an EL-PFDD \"can be done without being resource intensive\" and generally does not "
                     "encourage event planners, consultants, or scientific writers, especially when funds are limited "
                     "(FDA PFDD/LOI guidance, media/152029; verified 2026-07-24 \u2014 see SESSION_LEDGER.md).")


def addmonths(d, n):
    m = d.month - 1 + n
    y = d.year + m // 12
    m = m % 12 + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def resolve_date(spec, anchors):
    anchor, months = spec
    return addmonths(anchors[anchor], months)


def build_timeline(profile=None, meeting_date=None, acceptance_date=None):
    """12-18 month plan mapped to the 11-stage lifecycle. Back-plans downstream
    deadlines from the meeting date; anchors build-out workstreams to FDA acceptance."""
    profile = profile or {}
    loi = profile.get("loi") or {}
    meeting = profile.get("meeting") or {}
    fmt = meeting.get("format", "virtual")
    if meeting_date is None:
        meeting_date = loi.get("meeting_date_target")
    assumed_meeting = meeting_date is None
    md = addmonths(date.today(), 14) if assumed_meeting else (
        date.fromisoformat(meeting_date) if isinstance(meeting_date, str) else meeting_date)
    loi_date = addmonths(md, -12)
    if acceptance_date is None:
        acceptance_date = loi.get("fda_acceptance_date")
    estimated_acceptance = acceptance_date is None
    acc = addmonths(loi_date, 3) if estimated_acceptance else (
        date.fromisoformat(acceptance_date) if isinstance(acceptance_date, str) else acceptance_date)
    anchors = {"meeting": md, "acceptance": acc, "loi": loi_date}
    folded = bool(meeting.get("folded_into_existing_meeting"))

    compressed = []
    def _row(name, sspec, espec, extra):
        sd = resolve_date(sspec, anchors)
        ed = resolve_date(espec, anchors)
        if sd > ed:  # variable-gap compression: acceptance-anchored start past its deadline
            compressed.append(name)
            sd = ed
        r = {"name": name, "start_date": sd.isoformat(), "end_date": ed.isoformat()}
        r.update(extra)
        return r

    stages = [_row(s["name"], s["start"], s["end"],
                   {"num": s["num"], "phase": s["phase"], "kind": "stage"}) for s in LIFECYCLE_STAGES]
    ws = []
    for w in WORKSTREAMS:
        if w["formats"] and fmt not in w["formats"]:
            continue
        ws.append(_row(w["name"], w["start"], w["end"],
                       {"kind": "workstream", "note": w["note"], "conditional": bool(w["formats"])}))
    milestones = []
    for m in MILESTONES:
        if m.get("formats") and fmt not in m["formats"]:
            continue
        milestones.append({"label": m["label"],
                           "target_date": resolve_date((m["anchor"], m["month"]), anchors).isoformat(),
                           "anchor": m["anchor"]})

    caveats = ["Timeline is an FDA-anchored PLANNING DEFAULT (LOI ~12 months before the meeting); "
               "the leader can compress or extend it. Not FDA-endorsed.",
               "Active build-out is anchored to FDA ACCEPTANCE of the meeting request (t0), not a fixed lead "
               "time: the LOI\u2192acceptance gap varies with FDA's quarterly review cycle."]
    if assumed_meeting:
        caveats.append("No target meeting date on file \u2014 assumed %s (~14 months out). "
                       "Set loi.meeting_date_target to re-plan." % md.isoformat())
    if estimated_acceptance:
        caveats.append("FDA acceptance date unknown \u2014 estimated %s (~3 months after the LOI, per FDA's "
                       "quarterly review). Set loi.fda_acceptance_date once FDA responds to re-plan build-out." % acc.isoformat())
    if folded:
        caveats.append("Folded into an existing annual meeting (lean path): build-out stages run lighter; "
                       "the LOI still goes in ~12 months before the session.")
    if compressed:
        caveats.append("Late acceptance compresses these into a tight window: %s. Consider a later meeting date." % ", ".join(compressed))
    return {"meeting_date": md.isoformat(), "loi_date": loi_date.isoformat(),
            "acceptance_date": acc.isoformat(), "acceptance_estimated": estimated_acceptance,
            "format": fmt, "stages": stages, "workstreams": ws, "milestones": milestones, "caveats": caveats}


def build_budget(profile=None, tier="standard"):
    """Tiered budget model. tier in {lean, standard, comprehensive, all}. Ranges are illustrative, never quotes."""
    if tier == "all":
        return {t: build_budget(profile, t) for t in ("lean", "standard", "comprehensive")}
    if tier not in ("lean", "standard", "comprehensive"):
        raise ValueError("tier must be lean, standard, comprehensive, or all")
    items, tot_lo, tot_hi = [], 0, 0
    for li in BUDGET_LINE_ITEMS:
        lo, hi = li[tier]
        items.append({"item": li["item"], "category": "essential" if li["essential"] else "optional",
                      "low": lo, "high": hi, "note": li["note"]})
        tot_lo += lo
        tot_hi += hi
    return {"tier": tier, "tier_description": TIER_BLURB[tier], "line_items": items,
            "total_low": tot_lo, "total_high": tot_hi, "caveat": COST_CAVEAT, "fda_note": FDA_GUIDANCE_NOTE}


def milestone_checklist(timeline, profile=None):
    """Return the milestone checklist as markdown with target dates from the timeline."""
    profile = profile or {}
    disease = (profile.get("org") or {}).get("disease", "your disease")
    lines = ["# EL-PFDD milestone checklist \u2014 %s" % disease, "",
             "*Synthetic / illustrative \u2014 target dates are FDA-anchored planning defaults, not commitments. "
             "Build-out milestones key off FDA acceptance (t0); the LOI\u2192acceptance gap varies. "
             "Not FDA-endorsed. See SESSION_LEDGER.md.*", "",
             "| \u2713 | Milestone | Target date | Keyed to |", "|---|---|---|---|"]
    for m in timeline["milestones"]:
        lines.append("| \u2610 | %s | %s | %s |" % (m["label"], m["target_date"], m["anchor"]))
    return "\n".join(lines)


def render_gantt(timeline, profile=None, out_path=None):
    """Publication-grade Gantt/timeline PNG. Load figure-style + call apply_figure_style() first."""
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.patches import Patch
    if out_path is None:
        out_path = "elpfdd_timeline_gantt.png"
    profile = profile or {}
    disease = (profile.get("org") or {}).get("disease", "your disease")
    grey = globals().get("META_GREY", "#666666")
    stages = timeline["stages"]
    ws = timeline.get("workstreams", [])
    rows = stages + ws
    fig, ax = plt.subplots(figsize=(11.5, 0.44 * len(rows) + 2.4))
    ax.set_facecolor("white")
    ypos = list(range(len(rows)))[::-1]
    for y, r in zip(ypos, rows):
        sd = date.fromisoformat(r["start_date"])
        ed = date.fromisoformat(r["end_date"])
        if r["kind"] == "stage":
            col = PHASE_COLORS[r["phase"][0]]
            ax.barh(y, max((ed - sd).days, 6), left=mdates.date2num(sd), height=0.55,
                    color=col, alpha=0.85, edgecolor="white", zorder=3)
            ax.text(mdates.date2num(sd) - 8, y, str(r["num"]), va="center", ha="right", fontsize=7, color=grey, zorder=4)
        else:
            hatch = "///" if r.get("conditional") else None
            ax.barh(y, max((ed - sd).days, 6), left=mdates.date2num(sd), height=0.42,
                    color=WORKSTREAM_COLOR, alpha=0.55, edgecolor=WORKSTREAM_COLOR, hatch=hatch, zorder=3)
    ax.set_yticks(ypos)
    labels = [r["name"] + ("  \u25c7" if r.get("conditional") else "") for r in rows]
    ax.set_yticklabels(labels, fontsize=7.5)
    md = date.fromisoformat(timeline["meeting_date"])
    loi = date.fromisoformat(timeline["loi_date"])
    acc = date.fromisoformat(timeline["acceptance_date"])
    acc_lab = "FDA ACCEPTANCE\n(build-out begins)" + ("*" if timeline.get("acceptance_estimated") else "")
    for d, lab, col in [(loi, "LOI to FDA", "#333333"), (acc, acc_lab, "#2E8B57"), (md, "MEETING", "#B22222")]:
        ax.axvline(mdates.date2num(d), color=col, ls="--", lw=1.2, zorder=2)
        ax.text(mdates.date2num(d), len(rows) - 0.2, lab, rotation=90, va="top", ha="right",
                fontsize=6.6, color=col, fontweight="bold")
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
    ax.tick_params(axis="x", labelsize=6.5)
    all_start = min(date.fromisoformat(r["start_date"]) for r in rows)
    all_end = max(date.fromisoformat(r["end_date"]) for r in rows)
    ax.set_xlim(mdates.date2num(all_start) - 22, mdates.date2num(all_end) + 22)
    ax.margins(y=0.02)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.set_title("EL-PFDD meeting timeline \u2014 %s\n11-stage lifecycle + cross-cutting workstreams  \u00b7  "
                 "build-out anchored to FDA acceptance; deadlines back-planned from meeting date" % disease,
                 fontsize=9, loc="left")
    phases = {s["phase"][0]: s["phase"] for s in stages}
    handles = [Patch(facecolor=PHASE_COLORS[k], label=phases[k]) for k in sorted(phases)]
    handles.append(Patch(facecolor=WORKSTREAM_COLOR, alpha=0.55, label="Cross-cutting workstream (\u25c7 = in-person/hybrid only)"))
    ax.legend(handles=handles, loc="lower right", fontsize=6.2, frameon=False)
    foot = ("Synthetic / illustrative \u2014 FDA-anchored planning default; build-out t0 = FDA acceptance "
            "(LOI\u2192acceptance gap varies). Not FDA-endorsed. See SESSION_LEDGER.md.")
    if timeline.get("acceptance_estimated"):
        foot = "* acceptance date estimated (~3 mo after LOI). " + foot
    fig.text(0.01, 0.008, foot, fontsize=5.6, color=grey, style="italic")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    return fig, out_path


def render_budget_table(profile=None, tiers=None, out_csv=None, out_fig=None):
    """Write a tiered budget CSV (and optional comparison figure). Returns {'csv':..., 'fig':...}."""
    import csv
    if tiers is None:
        tiers = ("lean", "standard", "comprehensive")
    if out_csv is None:
        out_csv = "elpfdd_budget_tiers.csv"
    budgets = {t: build_budget(profile, t) for t in tiers}
    ess = {li["item"]: ("essential" if li["essential"] else "optional") for li in BUDGET_LINE_ITEMS}
    with open(out_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["# EL-PFDD budget \u2014 illustrative tiered ranges (USD). SYNTHETIC/ILLUSTRATIVE \u2014 not a quote, not financial advice."])
        w.writerow(["# " + COST_CAVEAT])
        w.writerow(["# " + FDA_GUIDANCE_NOTE])
        header = ["Line item", "Essential/optional"]
        for t in tiers:
            header += ["%s low" % t, "%s high" % t]
        header.append("Note")
        w.writerow(header)
        for li in BUDGET_LINE_ITEMS:
            it = li["item"]
            row = [it, ess[it]]
            for t in tiers:
                x = next(z for z in budgets[t]["line_items"] if z["item"] == it)
                row += [x["low"], x["high"]]
            row.append(li["note"])
            w.writerow(row)
        trow = ["TOTAL (range)", ""]
        for t in tiers:
            trow += [budgets[t]["total_low"], budgets[t]["total_high"]]
        trow.append("")
        w.writerow(trow)
    paths = {"csv": out_csv}
    if out_fig:
        paths["fig"] = budgetfig(budgets, tiers, profile, out_fig)
    return paths


def budgetfig(budgets, tiers, profile, out_fig):
    import matplotlib.pyplot as plt
    import numpy as np
    profile = profile or {}
    disease = (profile.get("org") or {}).get("disease", "your disease")
    grey = globals().get("META_GREY", "#666666")
    tier_col = {"lean": "#55A868", "standard": "#4C72B0", "comprehensive": "#8172B3"}
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    y = np.arange(len(tiers))[::-1]
    xmax = max(budgets[t]["total_high"] for t in tiers)
    for yi, t in zip(y, tiers):
        lo, hi = budgets[t]["total_low"], budgets[t]["total_high"]
        c = tier_col.get(t, "#4C72B0")
        ax.plot([lo, hi], [yi, yi], color=c, lw=7, solid_capstyle="round", zorder=3, alpha=0.9)
        ax.plot([lo, hi], [yi, yi], "|", color=c, markersize=10, mew=2, zorder=4)
        ax.text(hi + xmax * 0.015, yi, "$%s\u2013$%s" % (format(lo, ","), format(hi, ",")),
                va="center", ha="left", fontsize=8, color=c)
    ax.set_yticks(y)
    ax.set_yticklabels([t.capitalize() for t in tiers], fontsize=9)
    ax.set_xlabel("Total meeting budget (USD, illustrative range)")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: "$%.0fk" % (v / 1000) if v else "$0"))
    ax.set_xlim(-xmax * 0.03, xmax * 1.30)
    ax.set_ylim(-0.6, len(tiers) - 0.2)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.axvline(80000, color=grey, ls=":", lw=1, zorder=1)
    ax.text(80000, -0.55, "~$80k disclosed example\n(Phelan-McDermid)", fontsize=6.2, color=grey, ha="center", va="bottom")
    ax.set_title("EL-PFDD budget tiers \u2014 %s\nLean is a legitimate low-resource path, not a compromise" % disease,
                 fontsize=10, loc="left")
    fig.text(0.01, 0.008, "Synthetic / illustrative ranges anchored to disclosed examples \u2014 not a quote, not financial advice. "
             "FDA planning-guidance language verified 2026-07-24 (see SESSION_LEDGER.md).",
             fontsize=5.6, color=grey, style="italic")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(out_fig, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return out_fig


def load_profile(path="elpfdd_project_profile.json"):
    """Load the shared profile object; return {} if absent."""
    import os
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def save_profile(profile, timeline=None, budgets=None, tier=None, path="elpfdd_project_profile.json"):
    """Write timeline/budget outputs back into the shared profile under budget/ and outputs/ keys."""
    profile = dict(profile or {})
    if tier:
        profile.setdefault("budget", {})["tier"] = tier
    if budgets and tier and tier in budgets:
        b = budgets[tier]
        profile.setdefault("budget", {})["total_estimate"] = [b["total_low"], b["total_high"]]
    if timeline:
        profile.setdefault("loi", {})["meeting_date_target"] = timeline["meeting_date"]
        profile["loi"]["fda_acceptance_date"] = None if timeline.get("acceptance_estimated") else timeline["acceptance_date"]
        profile.setdefault("outputs", {})["plan_timeline"] = {
            "meeting_date": timeline["meeting_date"], "loi_date": timeline["loi_date"],
            "acceptance_date": timeline["acceptance_date"], "acceptance_estimated": timeline.get("acceptance_estimated"),
            "milestones": timeline["milestones"]}
    with open(path, "w") as f:
        json.dump(profile, f, indent=2)
    return path
