"""kernel.py for elpfdd-funding-industry - Funding & Industry-Engagement Strategy.

Helpers: prospect_map, outreach_templates, independence_policy, funding_plan,
render_prospect_map, write_independence_policy, load_profile, save_profile.

Sizes the external-funding ask against the budget need from elpfdd-plan-budget
(profile['budget']) and returns a TIERED funding strategy, a SYNTHETIC sponsor-
prospect map (prospect TYPES, never named real companies), outreach templates, a
sponsorship-liaison playbook, and INDEPENDENCE GUARDRAILS as explicit policy
language. The independence policy is grounded in a disclosed real example: a
Phelan-McDermid EL-PFDD Voice-of-the-Patient report stated its named sponsors
"did not have any input in design, planning, coordination, or execution of the
meeting or in the writing of this report" (CureSHANK PMS VOP report; verified
2026-07-24, see SESSION_LEDGER.md). All outputs carry synthetic/illustrative and
not-FDA-endorsed caveats. Not financial or legal advice. See SKILL.md.
"""
import json

# ---- How much external funding each budget tier typically requires. ----
# in_house_share = fraction a small org can plausibly cover without sponsors
# (volunteer time, existing platforms). external_share = 1 - in_house_share.
# These are PLANNING HEURISTICS, not sourced ratios - the leader adjusts them.
TIER_FUNDING = {
    "lean":          {"in_house_share": 0.90, "n_sponsors": (0, 1),
                      "posture": "Little or no external funding needed. FDA states planning need not be "
                                 "resource-intensive, so a folded-in, volunteer-run meeting can proceed on "
                                 "in-kind support and small grants alone - seek sponsors only for specific "
                                 "line items (e.g. captioning)."},
    "standard":      {"in_house_share": 0.35, "n_sponsors": (2, 4),
                      "posture": "Modest sponsorship covers most of a standalone virtual/hybrid meeting. "
                                 "Aim for a small slate of sponsors so no single funder dominates - this "
                                 "protects independence."},
    "comprehensive": {"in_house_share": 0.15, "n_sponsors": (3, 6),
                      "posture": "External funding carries most of an in-person, multi-partner meeting "
                                 "(the ~$80k disclosed-example scale). Spread the ask across several "
                                 "sponsors and foundations/grants; formalize independence in writing up front."},
}

# ---- SYNTHETIC prospect map. Types & channels, NEVER named real companies. ----
# Each: category, synthetic example label, why they might fund, typical vehicle,
# relative_effort, best_for_tiers, and an independence flag.
PROSPECT_TYPES = [
    {"category": "Industry - disease-area developer", "example": "Gene-therapy developer A (synthetic)",
     "why": "Companies with a therapeutic in development for the disease benefit from richer patient-experience "
            "data and community goodwill.",
     "vehicle": "Unrestricted educational sponsorship / grant", "relative_effort": "medium",
     "best_for": ["standard", "comprehensive"], "independence_sensitive": True},
    {"category": "Industry - disease-area developer", "example": "Small-molecule developer B (synthetic)",
     "why": "Emerging biotech in the space seeking early, non-transactional engagement with the community.",
     "vehicle": "Unrestricted educational sponsorship / grant", "relative_effort": "medium",
     "best_for": ["standard", "comprehensive"], "independence_sensitive": True},
    {"category": "Industry - platform / dx / device", "example": "Diagnostics or device company C (synthetic)",
     "why": "Adjacent companies (diagnostics, assistive devices, digital health) with a stake in the disease area.",
     "vehicle": "Sponsorship / in-kind services", "relative_effort": "medium",
     "best_for": ["standard", "comprehensive"], "independence_sensitive": True},
    {"category": "Disease-focused foundation", "example": "Rare-disease umbrella foundation D (synthetic)",
     "why": "Foundations whose mission is the disease or rare disease broadly fund patient-engagement work.",
     "vehicle": "Programmatic grant", "relative_effort": "medium",
     "best_for": ["lean", "standard", "comprehensive"], "independence_sensitive": False},
    {"category": "Cross-rare-disease nonprofit", "example": "Patient-advocacy alliance E (synthetic)",
     "why": "Umbrella advocacy orgs and family foundations that support PFDD-type community work.",
     "vehicle": "Small grant / co-sponsorship", "relative_effort": "low",
     "best_for": ["lean", "standard"], "independence_sensitive": False},
    {"category": "Government / public grant", "example": "Public rare-disease grant program F (synthetic)",
     "why": "Public programs support patient-focused drug-development and community-engagement infrastructure.",
     "vehicle": "Competitive grant (longer lead time)", "relative_effort": "high",
     "best_for": ["standard", "comprehensive"], "independence_sensitive": False},
    {"category": "Community / individual giving", "example": "Community fundraising & major donors (synthetic)",
     "why": "The org's own donor base and peer-to-peer fundraising - the most independence-preserving dollars.",
     "vehicle": "Donations / peer-to-peer campaign", "relative_effort": "low",
     "best_for": ["lean", "standard", "comprehensive"], "independence_sensitive": False},
    {"category": "In-kind / partner contribution", "example": "Coalition partner in-kind support (synthetic)",
     "why": "Coalition partners contribute staff time, a meeting platform, or captioning instead of cash.",
     "vehicle": "In-kind (non-cash)", "relative_effort": "low",
     "best_for": ["lean", "standard", "comprehensive"], "independence_sensitive": False},
]

# ---- Independence guardrails: explicit policy language. Grounded in the ----
# disclosed CureSHANK Phelan-McDermid VOP disclosure (verified 2026-07-24).
INDEPENDENCE_CLAUSES = [
    ("Scope of sponsor role",
     "Sponsors provide financial or in-kind support ONLY. Sponsorship does not purchase influence over the "
     "meeting or its outputs."),
    ("No input into content",
     "Sponsors have NO input into the design, planning, coordination, or execution of the meeting, or into the "
     "writing of the Voice of the Patient report - mirroring the disclosure made by a real disclosed EL-PFDD "
     "(sponsors \"did not have any input in design, planning, coordination, or execution of the meeting or in "
     "the writing of this report\"; CureSHANK Phelan-McDermid VOP report, verified 2026-07-24, SESSION_LEDGER.md)."),
    ("Agenda & speaker independence",
     "The host organization and its coalition control the agenda, the topics, the discussion and polling "
     "questions, and the selection of patient and caregiver speakers. Sponsors do not review or approve them."),
    ("Not about any product",
     "The meeting is about the DISEASE and lived experience - not any drug, biologic, or device. No sponsor "
     "product is promoted, named as a solution, or given a platform. No sponsor branding implies endorsement "
     "of a product."),
    ("Report independence",
     "Sponsors do not draft, edit, review, or approve the Voice of the Patient report before it is filed. "
     "Sponsor names may be listed as funders with this same independence statement attached."),
    ("Transparent disclosure",
     "All sponsors are disclosed by name in the report and meeting materials, alongside this independence "
     "statement, so the community and FDA can see who funded the work and that funders did not shape it."),
    ("No FDA endorsement implied",
     "Neither sponsorship nor FDA participation implies FDA endorsement. The meeting and its outputs are NOT "
     "FDA-sponsored or FDA-endorsed."),
    ("Decline / return conditions",
     "The host may decline or return funds from any sponsor whose expectations conflict with this policy, and "
     "will not accept funding contingent on content, speaker, or report influence."),
]

FUNDING_CAVEAT = (
    "SYNTHETIC / ILLUSTRATIVE. Prospect names are fictional placeholders (e.g. \"Gene-therapy developer A "
    "(synthetic)\") - do NOT read any real company as an MDS sponsor. Funding-share ratios are planning "
    "heuristics, not sourced figures; only the ~$80,000 whole-meeting scale is anchored to a disclosed real "
    "example (a Phelan-McDermid EL-PFDD, per its sponsor CureSHANK). Not financial or legal advice - consult a "
    "grants advisor / counsel before soliciting or accepting funds. Not FDA-endorsed. See SESSION_LEDGER.md."
)


def budget_estimate(profile):
    """Pull the (low, high) total budget estimate + tier from profile['budget'] if present."""
    b = (profile or {}).get("budget") or {}
    est = b.get("total_estimate")
    tier = b.get("tier")
    lo = hi = None
    if isinstance(est, (list, tuple)) and len(est) == 2:
        lo, hi = est
    elif isinstance(est, (int, float)):
        lo = hi = est
    return tier, lo, hi


def funding_plan(profile=None, budget_tier=None):
    """Tiered external-funding strategy sized to the budget need in profile['budget'].

    Reads profile['budget'].tier and .total_estimate (written by elpfdd-plan-budget).
    budget_tier overrides the profile tier. Returns a dict with the tier, the budget
    range, the estimated external funding to raise, the target number of sponsors, the
    funding posture, a prioritized channel mix, and caveats. Ratios are planning
    heuristics - not sourced figures.
    """
    profile = profile or {}
    prof_tier, lo, hi = budget_estimate(profile)
    tier = budget_tier or prof_tier or "standard"
    if tier not in TIER_FUNDING:
        raise ValueError("budget_tier must be lean, standard, or comprehensive")
    cfg = TIER_FUNDING[tier]
    ext_share = round(1 - cfg["in_house_share"], 2)
    ext_lo = int(round(lo * ext_share)) if lo is not None else None
    ext_hi = int(round(hi * ext_share)) if hi is not None else None
    channels = [p["category"] for p in PROSPECT_TYPES if tier in p["best_for"]]
    # de-duplicate preserving order
    seen, channel_mix = set(), []
    for c in channels:
        if c not in seen:
            seen.add(c); channel_mix.append(c)
    return {
        "budget_tier": tier,
        "budget_total_range": [lo, hi],
        "in_house_share": cfg["in_house_share"],
        "external_share": ext_share,
        "external_to_raise_range": [ext_lo, ext_hi],
        "target_n_sponsors": list(cfg["n_sponsors"]),
        "posture": cfg["posture"],
        "channel_mix": channel_mix,
        "budget_source": "profile['budget'] (from elpfdd-plan-budget)" if (lo is not None or prof_tier) else
                         "no budget on file - run elpfdd-plan-budget first; showing tier posture only",
        "caveat": FUNDING_CAVEAT,
    }


def prospect_map(profile=None, budget_tier=None):
    """SYNTHETIC sponsor-prospect map as a DataFrame (prospect TYPES, not real companies).

    Filters to prospect types that fit the budget tier (from profile['budget'] or
    budget_tier). Columns: category, example (synthetic), why_fund, vehicle,
    relative_effort, independence_sensitive, fits_tier. Never names a real company.
    """
    import pandas as pd
    profile = profile or {}
    prof_tier, _, _ = budget_estimate(profile)
    tier = budget_tier or prof_tier or "standard"
    rows = []
    for p in PROSPECT_TYPES:
        rows.append({
            "category": p["category"],
            "example_prospect_SYNTHETIC": p["example"],
            "why_they_might_fund": p["why"],
            "typical_vehicle": p["vehicle"],
            "relative_effort": p["relative_effort"],
            "independence_sensitive": "yes" if p["independence_sensitive"] else "no",
            "fits_tier": "yes" if tier in p["best_for"] else "no",
        })
    df = pd.DataFrame(rows)
    df.attrs["caveat"] = FUNDING_CAVEAT
    df.attrs["tier"] = tier
    return df


def outreach_templates():
    """Return editable outreach templates (industry sponsor, foundation/grant, follow-up,
    and a decline-with-thanks). Each is a fill-in-the-blanks DRAFT the leader edits; every
    ask states independence up front. Returns {name: {subject, body}}."""
    ind = ("Please note: sponsors fund but do not shape this meeting. Sponsors have no input into the agenda, "
           "speaker selection, discussion, or the Voice of the Patient report, and the meeting is about the "
           "disease - not any product. This meeting is not FDA-endorsed.")
    return {
        "industry_sponsor": {
            "subject": "Sponsorship invitation - [ORG] Externally-Led PFDD meeting on [DISEASE]",
            "body": (
                "Dear [NAME],\n\n"
                "[ORG], together with [COALITION PARTNERS], is hosting an Externally-Led Patient-Focused Drug "
                "Development (EL-PFDD) meeting on [DISEASE], planned for [DATE/FORMAT]. The meeting gathers "
                "patient and caregiver experience about the symptoms that matter most and about treatment "
                "experiences and preferences, to inform patient-focused drug development in this disease area.\n\n"
                "We invite [COMPANY] to support the meeting as a sponsor at the [LEVEL] level ([$RANGE]). Support "
                "helps fund [captioning & accessibility / platform / travel stipends / report production].\n\n"
                + ind + "\n\n"
                "We would welcome a short call to share the plan and our sponsorship & independence policy. "
                "Thank you for considering support for the [DISEASE] community.\n\n"
                "Warm regards,\n[SPONSORSHIP LIAISON NAME], [TITLE], [ORG]"),
        },
        "foundation_grant": {
            "subject": "Grant inquiry - patient-experience meeting on [DISEASE]",
            "body": (
                "Dear [PROGRAM OFFICER],\n\n"
                "[ORG] is seeking [$AMOUNT] to support an Externally-Led PFDD meeting on [DISEASE] "
                "([DATE/FORMAT]), aligned with [FOUNDATION]'s mission to [MISSION FIT]. Funds would support "
                "[SPECIFIC LINE ITEMS]. Deliverables include a public Voice of the Patient report filed with "
                "the FDA docket.\n\n"
                + ind + "\n\n"
                "I am glad to share our full budget, timeline, and independence policy, and to answer any "
                "questions. Thank you for your consideration.\n\n"
                "Sincerely,\n[NAME], [TITLE], [ORG]"),
        },
        "followup": {
            "subject": "Following up - [DISEASE] EL-PFDD sponsorship",
            "body": (
                "Dear [NAME],\n\n"
                "Following up on my note about sponsoring [ORG]'s EL-PFDD meeting on [DISEASE]. We are "
                "finalizing our sponsor slate by [DEADLINE] and would be glad to include [COMPANY]. I can send "
                "our one-page sponsorship & independence policy and answer any questions on a brief call.\n\n"
                "Thank you again,\n[SPONSORSHIP LIAISON NAME], [ORG]"),
        },
        "decline_with_thanks": {
            "subject": "Thank you - [DISEASE] EL-PFDD",
            "body": (
                "Dear [NAME],\n\n"
                "Thank you for your interest in supporting our EL-PFDD meeting on [DISEASE]. To protect the "
                "independence of the patient voice, we are unable to accept support that is contingent on input "
                "into the agenda, speakers, or report, or that is tied to a specific product. We would welcome "
                "unrestricted support on the terms in our independence policy and hope to stay in touch.\n\n"
                "With appreciation,\n[SPONSORSHIP LIAISON NAME], [ORG]"),
        },
    }


def independence_policy(profile=None):
    """Return the independence-guardrail policy as structured clauses + a rendered markdown
    document string. Grounded in the disclosed CureSHANK Phelan-McDermid VOP disclosure.
    Returns {'clauses': [(heading, text), ...], 'markdown': str}."""
    profile = profile or {}
    org = (profile.get("org") or {})
    name = org.get("name", "[Organization]")
    disease = org.get("disease", "[disease]")
    lines = [
        "# Sponsorship & Independence Policy",
        "",
        "*%s - Externally-Led PFDD meeting on %s*" % (name, disease),
        "",
        "> **SYNTHETIC / ILLUSTRATIVE template - not legal advice.** Adapt with counsel before use. "
        "Grounded in a disclosed real EL-PFDD independence statement (verified 2026-07-24, SESSION_LEDGER.md). "
        "The meeting and its outputs are **not** FDA-endorsed.",
        "",
        "This organization welcomes sponsorship to make this meeting possible, under the following "
        "non-negotiable conditions that protect the independence and integrity of the patient voice:",
        "",
    ]
    for i, (head, text) in enumerate(INDEPENDENCE_CLAUSES, 1):
        lines.append("**%d. %s.** %s" % (i, head, text))
        lines.append("")
    lines.append("---")
    lines.append("*Sponsors are asked to acknowledge this policy in writing before funds are accepted. "
                 "References the project SESSION_LEDGER.md for assumptions and open items.*")
    return {"clauses": list(INDEPENDENCE_CLAUSES), "markdown": "\n".join(lines)}


def liaison_playbook():
    """Return the sponsorship-liaison playbook as an ordered list of steps (markdown-ready).
    Designating a single liaison who sets expectations and guards independence is host/
    community planning practice (blueprint Stage 6), not an FDA requirement."""
    return [
        "Designate ONE sponsorship liaison before you approach any sponsor - a single point of contact who "
        "owns sponsor relationships and enforces the independence policy.",
        "Identify sponsors EARLY, ideally before the LOI, so funding is not a last-minute scramble "
        "(host/community planning practice, blueprint Stage 6).",
        "Lead every conversation with the independence policy - share it up front so expectations are set "
        "before money is discussed, not after.",
        "Aim for a SLATE of sponsors rather than one dominant funder, so no single sponsor can be seen to "
        "shape the meeting.",
        "Put it in writing: a short sponsorship agreement that states the independence terms and asks the "
        "sponsor to acknowledge them.",
        "Keep the meeting about the DISEASE - decline product promotion, product naming, or branding that "
        "implies a solution or endorsement.",
        "Disclose every sponsor by name in the meeting materials and the Voice of the Patient report, with the "
        "independence statement attached.",
        "Log sponsor commitments, agreements, and any declined/returned funds in SESSION_LEDGER.md; carry open "
        "items forward.",
        "Consult a grants advisor or counsel on solicitation, acceptance, and any conflict-of-interest rules - "
        "this playbook is not legal or financial advice.",
    ]


def render_prospect_map(profile=None, budget_tier=None, out_csv=None, out_fig=None):
    """Write the SYNTHETIC prospect map to CSV (and optional figure). Returns {'csv':.., 'fig':..}.
    Load figure-style + call apply_figure_style() first for a deliverable figure."""
    import csv
    if out_csv is None:
        out_csv = "elpfdd_prospect_map_SYNTHETIC.csv"
    df = prospect_map(profile, budget_tier)
    tier = df.attrs.get("tier", "standard")
    with open(out_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["# EL-PFDD sponsor-prospect map - SYNTHETIC / ILLUSTRATIVE. Prospect names are fictional "
                    "placeholders; not real companies. Sized to the '%s' budget tier." % tier])
        w.writerow(["# " + FUNDING_CAVEAT])
        w.writerow(list(df.columns))
        for _, r in df.iterrows():
            w.writerow([r[c] for c in df.columns])
    paths = {"csv": out_csv}
    if out_fig:
        paths["fig"] = prospect_fig(df, profile, tier, out_fig)
    return paths


def prospect_fig(df, profile, tier, out_fig):
    """Bar = relative outreach effort; y-tick = the SYNTHETIC prospect; markers at the
    bar end flag tier-fit (\u2605) and independence-sensitivity (\u26a0)."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    profile = profile or {}
    disease = (profile.get("org") or {}).get("disease", "your disease")
    grey = globals().get("META_GREY", "#666666")
    effort_col = {"low": "#55A868", "medium": "#DD8452", "high": "#C44E52"}
    order = {"low": 1, "medium": 2, "high": 3}
    sub = df.copy().reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9.6, 0.52 * len(sub) + 2.4))
    y = list(range(len(sub)))[::-1]
    for yi, (_, r) in zip(y, sub.iterrows()):
        eff = r["relative_effort"]
        fit = r["fits_tier"] == "yes"
        ax.barh(yi, order.get(eff, 2), color=effort_col.get(eff, "#4C72B0"),
                alpha=0.9 if fit else 0.4, edgecolor="white", zorder=3)
        marks = ""
        if fit:
            marks += " \u2605"
        if r["independence_sensitive"] == "yes":
            marks += " \u26a0"
        if marks:
            ax.text(order.get(eff, 2) + 0.06, yi, marks.strip(), va="center", ha="left",
                    fontsize=9, color=grey, zorder=4)
    ax.set_yticks(y)
    labels = [r["example_prospect_SYNTHETIC"].replace(" (synthetic)", "")
              + ("" if r["fits_tier"] == "yes" else "  (off-tier)") for _, r in sub.iterrows()]
    ax.set_yticklabels(labels, fontsize=7.8)
    ax.set_xticks([1, 2, 3]); ax.set_xticklabels(["low", "medium", "high"], fontsize=8)
    ax.set_xlabel("Relative outreach effort")
    ax.set_xlim(0, 3.7)
    ax.margins(y=0.02)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.set_title("Sponsor-prospect map (SYNTHETIC) \u2014 %s\nSized to the '%s' budget tier  "
                 "(\u2605 fits tier \u00b7 \u26a0 independence-sensitive \u00b7 faded = off-tier)"
                 % (disease, tier), fontsize=9.5, loc="left")
    handles = [Patch(facecolor=effort_col[k], label="%s outreach effort" % k) for k in ("low", "medium", "high")]
    ax.legend(handles=handles, loc="lower right", fontsize=6.6, frameon=False)
    fig.text(0.01, 0.008, "SYNTHETIC / illustrative \u2014 fictional prospect placeholders, not real companies. "
             "Not financial or legal advice. Not FDA-endorsed. See SESSION_LEDGER.md.",
             fontsize=5.8, color=grey, style="italic")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(out_fig, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return out_fig


def write_independence_policy(profile=None, out_path=None):
    """Write the independence policy markdown document to a file. Returns the path."""
    if out_path is None:
        out_path = "elpfdd_independence_policy.md"
    doc = independence_policy(profile)["markdown"]
    with open(out_path, "w") as f:
        f.write(doc)
    return out_path


def load_profile(path="elpfdd_project_profile.json"):
    """Load the shared profile object; return {} if absent."""
    import os
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)


def save_profile(profile, plan=None, prospects=None, liaison=None, sponsors=None,
                 policy_path=None, prospect_map_path=None, path="elpfdd_project_profile.json"):
    """Write funding outputs back into the shared profile under budget/ and funding/ keys.
    plan = funding_plan() output; prospects = list of category strings or a DataFrame;
    liaison = sponsorship-liaison name; sponsors = list to seed budget.sponsors."""
    profile = dict(profile or {})
    b = profile.setdefault("budget", {})
    if liaison:
        b["sponsorship_liaison"] = liaison
    if sponsors is not None:
        b["sponsors"] = list(sponsors)
    fund = profile.setdefault("funding", {})
    if plan:
        fund["plan"] = plan
        b.setdefault("tier", plan.get("budget_tier"))
    if prospects is not None:
        try:
            prospects = list(prospects["category"].unique())  # DataFrame
        except Exception:
            pass
        fund["prospect_categories"] = list(prospects)
    if prospect_map_path:
        fund["prospect_map"] = prospect_map_path
    fund["independence_policy"] = policy_path or fund.get("independence_policy", "elpfdd_independence_policy.md")
    fund["provenance"] = ("SYNTHETIC prospect types (not real companies); funding-share ratios are planning "
                          "heuristics; independence policy grounded in a disclosed EL-PFDD (verified "
                          "2026-07-24). Not financial or legal advice. Not FDA-endorsed. See SESSION_LEDGER.md.")
    with open(path, "w") as f:
        json.dump(profile, f, indent=2)
    return path
