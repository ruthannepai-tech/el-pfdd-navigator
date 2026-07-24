"""kernel.py for elpfdd-speaker-support - Speaker Recruitment & Support Toolkit.

Helpers: representation_matrix, recruitment_plan, speaker_prep_materials,
accessibility_checklist, emotional_support_guidance, plus renderers
(render_matrix, write_matrix_csv, speaker_prep_onepager, accessibility_checklist_md)
and load_profile / save_profile.

A representative panel spans a RANGE of ages, disease subtypes, severities, and
caregiver-vs-patient voices so the panel reflects the community - not just the
most-engaged families. All names/quotes in the synthetic roster are FICTIONAL
(Meridian Syndrome worked example) and labeled synthetic/illustrative. Emotional-
support content is PEER-SUPPORT / LOGISTICS guidance, NOT clinical or mental-health
care. Outputs are TIERED options the leader reviews; the meeting is NOT FDA-endorsed.
See SKILL.md.
"""
import json

# ---- Diversity axes a representative panel should span ----
DIMENSIONS = {
    "voice_type": ["Caregiver / parent", "Adolescent patient", "Adult patient", "Sibling / family"],
    "age_band": ["Infant / toddler (0-3)", "Child (4-9)", "Adolescent (10-17)", "Adult (18+)"],
    "subtype": ["MDS-1 infantile (severe)", "MDS-2 classic (childhood)", "MDS-3 juvenile (milder)"],
    "severity": ["Ambulatory", "Assisted mobility", "Non-ambulatory / respiratory support"],
    "topic": ["Topic 1 - symptoms & daily-life impacts", "Topic 2 - treatment approaches & preferences"],
    "access_equity": ["Rural", "Urban", "Suburban", "Language other than English", "Historically under-represented"],
}

# ---- Keyword synonyms so access-equity coverage counts honestly from free-text tags ----
ACCESS_EQUITY_SYNONYMS = {
    "Rural": ["rural"],
    "Urban": ["urban"],
    "Suburban": ["suburban"],
    "Language other than English": ["spanish", "asian-american", "south asian", "language other"],
    "Historically under-represented": ["black", "african-american", "hispanic", "latino",
                                       "native american", "asian", "south asian", "under-represented"],
}

# ---- Panel-size / format tiers (speaker count is a planning default, not a rule) ----
PANEL_TIERS = {
    "small":  {"panel_size": 7,  "format": "virtual",   "blurb": "Small virtual panel - lean path; every voice gets a longer slot."},
    "medium": {"panel_size": 12, "format": "hybrid",    "blurb": "Medium hybrid panel - standard; balances reach with depth."},
    "large":  {"panel_size": 16, "format": "in_person", "blurb": "Large in-person/hybrid panel - comprehensive; widest representation, most support load."},
}

# ---- SYNTHETIC filled roster (Meridian Syndrome). All FICTIONAL - illustrative only. ----
SYNTH_ROSTER = [
    ("Rosa M. (synthetic)",   "Caregiver / parent",  "Infant / toddler (0-3)", "MDS-1 infantile (severe)",     "Non-ambulatory / respiratory support", "Topic 1", "Rural; Spanish-speaking",           "Confirmed", "Yes"),
    ("Denise T. (synthetic)", "Caregiver / parent",  "Child (4-9)",            "MDS-2 classic (childhood)",    "Assisted mobility",                    "Topic 1", "Urban; Black/African-American",     "Confirmed", "Yes"),
    ("Kayla P. (synthetic)",  "Adolescent patient",  "Adolescent (10-17)",     "MDS-3 juvenile (milder)",      "Ambulatory",                           "Topic 1", "Suburban",                          "Confirmed", "Yes"),
    ("Marco V. (synthetic)",  "Adult patient",       "Adult (18+)",            "MDS-3 juvenile (milder)",      "Assisted mobility",                    "Topic 1", "Rural; Hispanic/Latino",            "Invited",   "Pending"),
    ("Wei L. (synthetic)",    "Caregiver / parent",  "Child (4-9)",            "MDS-1 infantile (severe)",     "Non-ambulatory / respiratory support", "Topic 1", "Urban; Asian-American",             "Invited",   "Pending"),
    ("Jordan S. (synthetic)", "Sibling / family",    "Adolescent (10-17)",     "MDS-2 classic (childhood)",    "Assisted mobility",                    "Topic 1", "Suburban",                          "Prospect",  "Not yet"),
    ("Amanda K. (synthetic)", "Caregiver / parent",  "Infant / toddler (0-3)", "MDS-2 classic (childhood)",    "Assisted mobility",                    "Topic 2", "Urban",                             "Confirmed", "Yes"),
    ("Tyler B. (synthetic)",  "Adolescent patient",  "Adolescent (10-17)",     "MDS-2 classic (childhood)",    "Assisted mobility",                    "Topic 2", "Rural",                             "Confirmed", "Yes"),
    ("Renee C. (synthetic)",  "Adult patient",       "Adult (18+)",            "MDS-3 juvenile (milder)",      "Ambulatory",                           "Topic 2", "Urban; Black/African-American",     "Invited",   "Pending"),
    ("Elena D. (synthetic)",  "Caregiver / parent",  "Child (4-9)",            "MDS-1 infantile (severe)",     "Non-ambulatory / respiratory support", "Topic 2", "Suburban; Hispanic/Latino",         "Invited",   "Pending"),
    ("Sam W. (synthetic)",    "Caregiver / parent",  "Adolescent (10-17)",     "MDS-3 juvenile (milder)",      "Ambulatory",                           "Topic 2", "Rural; Native American",            "Prospect",  "Not yet"),
    ("Priya N. (synthetic)",  "Adult patient",       "Adult (18+)",            "MDS-1 infantile (severe)",     "Non-ambulatory / respiratory support", "Topic 2", "Urban; South Asian",                "Prospect",  "Not yet"),
]
ROSTER_COLS = ["speaker", "voice_type", "age_band", "subtype", "severity", "topic", "access_equity", "status", "consent"]

SYNTH_CAVEAT = ("SYNTHETIC / ILLUSTRATIVE - Meridian Syndrome is a fictional disorder; every name is invented, "
                "not a real person. A representation matrix is a PLANNING TARGET the leader adapts to their "
                "community, not a quota. The meeting is NOT FDA-endorsed. See SESSION_LEDGER.md.")

PROF_SUPPORT_DISCLAIMER = ("PROFESSIONAL-SUPPORT DISCLAIMER: this is peer-support and logistics guidance for helping "
                           "people share difficult lived experience - it is NOT clinical care, therapy, or mental-health "
                           "treatment, and it is not medical, legal, or financial advice. Have a plan to refer speakers "
                           "to qualified professionals (their clinician, a licensed counselor, or a crisis line such as "
                           "988 in the US) and never pressure anyone to share more than they choose to.")


def disease_of(profile=None):
    disease = ((profile or {}).get("org") or {}).get("disease", "your disease")
    return disease


def representation_matrix(profile=None, panel_size=None, tier="medium"):
    """Target-diversity grid + a SYNTHETIC filled roster + coverage vs target.
    Reads meeting.format from the profile to pick the default tier."""
    profile = profile or {}
    fmt = (profile.get("meeting") or {}).get("format")
    if panel_size is None:
        for t, spec in PANEL_TIERS.items():
            if fmt and spec["format"] == fmt:
                tier = t
        panel_size = PANEL_TIERS.get(tier, PANEL_TIERS["medium"])["panel_size"]
    roster = [dict(zip(ROSTER_COLS, r)) for r in SYNTH_ROSTER]
    # target distribution: aim to cover every category of every axis at least once
    target = {}
    for axis, cats in DIMENSIONS.items():
        target[axis] = {c: max(1, round(panel_size / len(cats))) for c in cats}
    # coverage from the synthetic roster. voice_type/age_band/subtype/severity match
    # the roster value exactly; topic and access_equity match by tag substring.
    cov = {}
    for axis, cats in DIMENSIONS.items():
        cov[axis] = {}
        for c in cats:
            if axis == "topic":
                tag = c.split(" - ")[0]  # "Topic 1"
                n = sum(1 for r in roster if tag.lower() in r["topic"].lower())
            elif axis == "access_equity":
                syn = ACCESS_EQUITY_SYNONYMS.get(c, [c.lower()])
                exact = c in ("Rural", "Urban", "Suburban")
                n = 0
                for r in roster:
                    toks = [t.strip().lower() for t in r["access_equity"].split(";")]
                    if exact:
                        hit = any(t in syn for t in toks)
                    else:
                        hit = any(any(s in t for s in syn) for t in toks)
                    if hit:
                        n += 1
                cov[axis][c] = n
                continue
            else:
                n = sum(1 for r in roster if r.get(axis, "") == c)
            cov[axis][c] = n
    gaps = [f"{axis}: {c}" for axis in DIMENSIONS for c in DIMENSIONS[axis] if cov[axis][c] == 0]
    return {"disease": disease_of(profile), "panel_size": panel_size, "tier": tier,
            "dimensions": DIMENSIONS, "target": target, "roster": roster, "coverage": cov,
            "gaps": gaps, "caveat": SYNTH_CAVEAT}


def recruitment_plan(profile=None, tier="medium"):
    """Non-prescriptive outreach plan aligned to the plan-budget coaching workstream (~4-7 mo out)."""
    disease = disease_of(profile)
    spec = PANEL_TIERS.get(tier, PANEL_TIERS["medium"])
    steps = [
        "Map the community against the representation matrix - list who you already reach and which cells are thin.",
        "Recruit for the GAPS on purpose: under-represented subtypes, severities, ages, and rural / non-English / historically under-represented families. Active outreach is the key to a representative meeting.",
        "Use many channels: coalition partners, clinics, support groups, social media, registry, and word of mouth - do not rely on the most-engaged families alone.",
        "Offer both patient and caregiver voices, and both topics; confirm each speaker's TOPIC and time slot.",
        "Get informed consent to speak and to be recorded/quoted; explain what is public and what stays private. Consent is revocable.",
        "Remove barriers: travel stipends, childcare/respite, device/internet help, and accessibility accommodations (see accessibility_checklist).",
        "Confirm speakers ~1 month out; run story-telling coaching ~4-7 months out (aligns with the plan-budget coaching workstream).",
        "Keep a warm bench of alternates - lived-experience speakers may need to withdraw for health reasons.",
    ]
    return {"disease": disease, "tier": tier, "panel_size": spec["panel_size"], "format": spec["format"],
            "tier_blurb": spec["blurb"], "steps": steps, "caveat": SYNTH_CAVEAT}


def speaker_prep_materials():
    """Story-telling coaching modules (align with the ~4-7 month coaching workstream)."""
    return {
        "1. Your story matters": "You are the expert in your experience. FDA wants the human reality of the disease - there are no wrong answers about your own life.",
        "2. Pick one focus": "Choose 1-2 moments that show a symptom or daily-life impact (Topic 1) or a treatment experience/preference (Topic 2). Depth beats breadth.",
        "3. Structure (3-5 min)": "Who you are (1 sentence) -> the moment/impact -> what you wish were different -> one takeaway for FDA. Keep to your time.",
        "4. Concrete over clinical": "Say 'I could not lift my daughter out of her wheelchair' rather than a diagnosis code. Specifics land.",
        "5. Say only what you choose": "You control what you share. It is fine to skip anything. Practice a sentence to move past a hard part.",
        "6. Practice + accessibility": "Do a timed run-through and a tech check on the real platform, with captioning on. Have notes and a backup plan.",
        "7. Care for yourself": "Reliving hard experiences is heavy - see emotional_support_guidance(). Support is available before, during, and after.",
    }


ACCESS_ITEMS = {
    "all": [
        ("Live captioning (CART) for the whole meeting", True),
        ("Advance registration question capturing each attendee's & speaker's access needs", True),
        ("Materials in plain language + large-print / screen-reader-friendly formats", True),
        ("Multiple ways to participate: live voice, call-in, and written comments", True),
        ("Clear content notes before difficult testimony; permission to step away anytime", True),
        ("Schedule breaks; avoid back-to-back heavy sessions; sensory-aware pacing", True),
        ("Interpretation (e.g. Spanish / ASL) offered where the community needs it", False),
        ("Cognitive access: agenda sent ahead, simple slides, one idea per slide", False),
    ],
    "virtual": [
        ("Time-zone-friendly slot + recording/transcript shared afterward", True),
        ("Low-bandwidth option and dial-in number; device/internet stipend on request", True),
        ("Pre-meeting tech check with each speaker on the real platform", True),
        ("Platform screen-reader & keyboard-navigation tested; captions enabled by default", True),
    ],
    "in_person": [
        ("Wheelchair-accessible venue, stage, restrooms, and speaker area", True),
        ("Accessible parking / drop-off; travel & lodging stipends for speakers/caregivers", True),
        ("Quiet/sensory room and a private space to decompress", True),
        ("On-site mobility, personal-care, and respite/childcare support", True),
        ("Microphones + assistive listening; captions on screens", True),
    ],
}


def accessibility_checklist(format="virtual"):
    """Accessibility checklist tiered by format. format in {virtual, hybrid, in_person}."""
    fmt = format if format in ("virtual", "hybrid", "in_person") else "virtual"
    fmt_items = ACCESS_ITEMS["virtual"] + ACCESS_ITEMS["in_person"] if fmt == "hybrid" else ACCESS_ITEMS[fmt]
    items = [{"item": t, "category": "essential" if ess else "recommended"} for t, ess in ACCESS_ITEMS["all"]]
    items += [{"item": t, "category": "essential" if ess else "recommended"} for t, ess in fmt_items]
    return {"format": fmt, "items": items,
            "note": ("Accessibility is core to a representative meeting, not optional - if a family cannot get in "
                     "the room, their voice is missing. Budget for it from the start. Not FDA-endorsed. See SESSION_LEDGER.md.")}


def emotional_support_guidance():
    """Peer-support / logistics guidance for people sharing difficult lived experience. NOT clinical care."""
    return {
        "before": [
            "Tell speakers what to expect and that they choose what to share; consent is revocable.",
            "Pair each speaker with a point person on your team they can reach anytime.",
            "Offer a practice run so the first time saying it aloud is not on the day.",
            "Share the professional-support disclaimer and referral options in advance.",
        ],
        "during": [
            "Have a calm point person on standby; agree a signal a speaker can use to pause or stop.",
            "Keep water, tissues, and a private space ready; never rush someone through a hard moment.",
            "Let speakers skip questions; the moderator gently protects their time and dignity.",
        ],
        "after": [
            "Check in with every speaker the same day and again a few days later - a debrief, not a critique.",
            "Thank them concretely; share how their voice will be used and honor any limits they set.",
            "Have referral information ready (their clinician, a licensed counselor, or a crisis line such as 988 in the US).",
        ],
        "disclaimer": PROF_SUPPORT_DISCLAIMER,
    }


# ---------- renderers / IO ----------
def write_matrix_csv(matrix, out_csv=None):
    import csv
    if out_csv is None:
        out_csv = "representation_matrix_SYNTHETIC.csv"
    with open(out_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["# Speaker representation matrix - SYNTHETIC/ILLUSTRATIVE. " + matrix["caveat"]])
        w.writerow(ROSTER_COLS)
        for r in matrix["roster"]:
            w.writerow([r[c] for c in ROSTER_COLS])
    return out_csv


def render_matrix(matrix, profile=None, out_path=None):
    """Publication-grade representation-coverage figure. Load figure-style + apply_figure_style() first."""
    import matplotlib.pyplot as plt
    if out_path is None:
        out_path = "representation_matrix_SYNTHETIC.png"
    grey = globals().get("META_GREY", "#666666")
    axes_to_plot = ["voice_type", "age_band", "subtype", "severity"]
    colors = {"voice_type": "#4C72B0", "age_band": "#55A868", "subtype": "#DD8452", "severity": "#8172B3"}
    fig, axs = plt.subplots(2, 2, figsize=(11, 7.2))
    for ax, axis in zip(axs.ravel(), axes_to_plot):
        cov = matrix["coverage"][axis]
        cats = list(cov.keys())
        vals = [cov[c] for c in cats]
        y = range(len(cats))[::-1]
        ax.barh(list(y), vals, color=colors[axis], alpha=0.85, edgecolor="white", zorder=3)
        ax.set_yticks(list(y))
        ax.set_yticklabels([c.replace(" - ", "\n") for c in cats], fontsize=7.5)
        for yi, v in zip(y, vals):
            ax.text(v + 0.05, yi, str(v), va="center", fontsize=8, color=grey)
        ax.set_title(axis.replace("_", " ").title(), fontsize=9, loc="left")
        ax.set_xlim(0, max(vals) + 1.2)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
    fig.suptitle("Panel representation coverage - %s\nSynthetic roster of %d speakers across the community's diversity axes"
                 % (matrix["disease"], matrix["panel_size"]), fontsize=11, x=0.01, ha="left")
    fig.text(0.01, 0.008, "SYNTHETIC / ILLUSTRATIVE - fictional roster; a planning target, not a quota. Not FDA-endorsed. See SESSION_LEDGER.md.",
             fontsize=6, color=grey, style="italic")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    return fig, out_path


def speaker_prep_onepager(profile=None, out_path=None):
    """Write a speaker-prep + emotional-support one-pager (markdown)."""
    if out_path is None:
        out_path = "speaker_prep_onepager_SYNTHETIC.md"
    disease = disease_of(profile)
    prep = speaker_prep_materials()
    emo = emotional_support_guidance()
    L = ["# Speaker prep one-pager - %s EL-PFDD meeting" % disease, "",
         "*Synthetic / illustrative. Sharing your story is your choice; you control what you say. "
         "The meeting is not FDA-endorsed. See SESSION_LEDGER.md.*", "",
         "## Telling your story"]
    for k, v in prep.items():
        L.append("- **%s** - %s" % (k, v))
    L += ["", "## You are supported", "",
          "**Before:** " + emo["before"][0], "**During:** " + emo["during"][0], "**After:** " + emo["after"][0], "",
          "> " + emo["disclaimer"]]
    with open(out_path, "w") as f:
        f.write("\n".join(L))
    return out_path


def accessibility_checklist_md(format="virtual", out_path=None):
    if out_path is None:
        out_path = "accessibility_checklist_SYNTHETIC.md"
    ac = accessibility_checklist(format)
    L = ["# Accessibility checklist - %s meeting" % ac["format"], "",
         "*%s*" % ac["note"], "", "| Done | Item | Priority |", "|---|---|---|"]
    for it in ac["items"]:
        L.append("| [ ] | %s | %s |" % (it["item"], it["category"]))
    with open(out_path, "w") as f:
        f.write("\n".join(L))
    return out_path


def load_profile(path="elpfdd_project_profile.json"):
    import os
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def save_profile(profile, matrix=None, recruitment=None, accessibility=None, artifacts=None,
                 path="elpfdd_project_profile.json"):
    """Write speaker-support outputs back into the shared profile under the 'speakers' key."""
    profile = dict(profile or {})
    sp = profile.setdefault("speakers", {})
    if matrix is not None:
        sp["panel_size"] = matrix["panel_size"]
        sp["tier"] = matrix["tier"]
        sp["representation_gaps"] = matrix["gaps"]
        sp["roster"] = matrix["roster"]
    if recruitment is not None:
        sp["recruitment_plan"] = recruitment["steps"]
    if accessibility is not None:
        sp["accessibility_format"] = accessibility["format"]
    if artifacts is not None:
        sp["artifacts"] = artifacts
    sp["provenance"] = "SYNTHETIC/illustrative roster; peer-support (not clinical) guidance; not FDA-endorsed"
    with open(path, "w") as f:
        json.dump(profile, f, indent=2)
    return path
