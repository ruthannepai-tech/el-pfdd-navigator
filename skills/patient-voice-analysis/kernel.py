"""patient-voice-analysis — kernel helpers (tiered patient-voice analysis).

Qualitative coding + polling stats for EL-PFDD / any patient-community input.
Every LLM-assigned code is AI-labeled and review-gated (mark_reviewed) — nothing
here is a validated clinical finding. See SKILL.md.
"""

DEFAULT_TOPICS = ["symptoms", "daily_life_impacts", "treatment_experiences",
                  "unmet_needs", "treatment_preferences"]

# Disease-agnostic starter codebook: {topic: [(code, label), ...]}. Leader edits.
DEFAULT_CODES = {
 "symptoms": [("SYM_WEAKNESS","Muscle weakness / loss of strength"), ("SYM_FATIGUE","Fatigue / low energy"),
   ("SYM_PAIN","Pain / cramping"), ("SYM_MOBILITY","Mobility loss / falls"),
   ("SYM_SWALLOW","Swallowing / feeding difficulty"), ("SYM_BREATH","Breathing / respiratory problems"),
   ("SYM_SPEECH","Speech / communication difficulty"), ("SYM_OTHER","Other symptom")],
 "daily_life_impacts": [("IMP_ADL","Daily activities / self-care / independence"), ("IMP_WORK","Work / school / income"),
   ("IMP_SOCIAL","Social isolation / relationships"), ("IMP_MENTAL","Mental / emotional health"),
   ("IMP_FAMILY","Caregiver / family burden"), ("IMP_SLEEP","Sleep disruption"),
   ("IMP_FINANCE","Financial / out-of-pocket cost")],
 "treatment_experiences": [("TXE_NONE","No approved / effective treatment available"),
   ("TXE_SIDEFX","Side effects / tolerability problems"), ("TXE_ACCESS","Access barriers (travel, insurance, specialist)"),
   ("TXE_SUPPORTIVE","Supportive / symptomatic care (PT, OT, devices)"), ("TXE_TRIAL","Clinical-trial experience"),
   ("TXE_DIAGNOSIS","Diagnostic delay / odyssey")],
 "unmet_needs": [("NEED_DISEASEMOD","Disease-modifying / progression-slowing therapy"), ("NEED_SYMPTOM","Better symptom relief"),
   ("NEED_ACCESS","Access / affordability / earlier diagnosis"), ("NEED_SUPPORT","Psychosocial / caregiver support"),
   ("NEED_EVIDENCE","Evidence-based options")],
 "treatment_preferences": [("PREF_SLOW","Values slowing progression"), ("PREF_FUNCTION","Values maintaining function / independence"),
   ("PREF_SYMPTOM","Values symptom / pain relief"), ("PREF_ORAL_HOME","Prefers oral / at-home administration"),
   ("PREF_RISK_TOLERANT","Willing to accept risk / side effects / experimental"), ("PREF_TRIAL_WILLING","Willing to join a trial")],
}
AI_LABEL = "AI-GENERATED (computational, unreviewed) — NOT a validated clinical finding"


def build_codebook(topics=None):
    """Return codebook DataFrame (topic, code, label, definition). Edit before coding."""
    import pandas as pd
    if topics is None:
        topics = DEFAULT_TOPICS
    rows = [{"topic": t, "code": c, "label": lab, "definition": lab}
            for t in topics for c, lab in DEFAULT_CODES.get(t, [])]
    return pd.DataFrame(rows)


def code_testimonials(texts, codebook, ids=None, speaker_types=None, model=None, max_concurrency=6):
    """LLM-assisted multi-label coding vs codebook. Returns long DataFrame with
    evidence, ai_label, review_status='UNREVIEWED'. REVIEW-GATED: pass through
    mark_reviewed() after a human checks it. Nothing here is validated."""
    import pandas as pd
    texts = list(texts) if hasattr(texts, "tolist") else list(texts)
    if ids is None:
        ids = [f"T{i+1:02d}" for i in range(len(texts))]
    if speaker_types is None:
        speaker_types = [""] * len(texts)
    cb = codebook.to_dict("records")
    cb_lines = "\n".join(f"{r['code']} [{r['topic']}]: {r['label']}" for r in cb)
    valid = {r["code"] for r in cb}
    sys = ("You are a qualitative-research coding assistant. Assign codes from the provided "
           "codebook to a patient/caregiver testimonial. Use ONLY codes clearly supported by "
           "the text. Return STRICT JSON.")
    if model is None:
        model = host.reasoning_model()
    reqs = [{"prompt": (f"CODEBOOK (code [topic]: meaning):\n{cb_lines}\n\nTESTIMONIAL:\n\"\"\"{tx}\"\"\"\n\n"
                        'Return JSON: {"codes":[{"code":"...","evidence":"<=15-word quote"}]}. '
                        "Only codebook codes; omit if none apply."),
             "system": sys, "model": model} for tx in texts]
    results = host.llm(reqs, max_concurrency=max_concurrency)
    rows = []
    for tid, stype, res in zip(ids, speaker_types, results):
        for item in parse_codes_json(res.get("text", "") if isinstance(res, dict) else ""):
            if item.get("code", "") in valid:
                rows.append({"testimonial_id": tid, "speaker_type": stype, "code": item["code"],
                             "evidence": item.get("evidence", ""), "ai_label": AI_LABEL,
                             "review_status": "UNREVIEWED"})
    coded = pd.DataFrame(rows)
    if not coded.empty:
        coded["topic"] = coded["code"].map(dict(zip(codebook["code"], codebook["topic"])))
        coded["label"] = coded["code"].map(dict(zip(codebook["code"], codebook["label"])))
        coded = coded[["testimonial_id", "speaker_type", "topic", "code", "label",
                       "evidence", "ai_label", "review_status"]]
    print("=" * 68)
    print("HUMAN-REVIEW CHECKPOINT — AI-generated coding, UNREVIEWED.")
    print(f"  {len(coded)} code assignments across {len(texts)} testimonials.")
    print("  Review evidence spans, then call mark_reviewed(df, reviewer=...).")
    print("  Do NOT present as validated findings until reviewed.")
    print("=" * 68)
    return coded


def parse_codes_json(text):
    """Extract the codes list from an LLM JSON response (tolerant)."""
    import json, re
    if not text:
        return []
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if not m:
        return []
    try:
        obj = json.loads(m.group(0))
        return obj.get("codes", []) if isinstance(obj, dict) else []
    except Exception:
        return []


def mark_reviewed(coded, reviewer=None, drop_codes=None):
    """Human-review gate: mark rows reviewed; drop reviewer-rejected
    (testimonial_id, code) pairs."""
    out = coded.copy()
    if drop_codes:
        drop = {tuple(x) for x in drop_codes}
        out = out[[(r.testimonial_id, r.code) not in drop for r in out.itertuples()]]
    out["review_status"] = f"REVIEWED by {reviewer or 'unspecified reviewer'}"
    return out


def theme_frequency(coded):
    """Theme (code) frequency: n distinct testimonials per code, by topic."""
    import pandas as pd
    if coded.empty:
        return pd.DataFrame(columns=["topic", "code", "label", "n_testimonials"])
    g = (coded.groupby(["topic", "code", "label"])["testimonial_id"].nunique()
         .reset_index(name="n_testimonials")
         .sort_values(["topic", "n_testimonials"], ascending=[True, False]))
    return g.reset_index(drop=True)


def poll_stats(df, id_col=None, group_col=None):
    """Descriptive polling stats: per-question frequencies (count, percent) and,
    if group_col given, cross-tabs. Returns {n, frequencies:{col:df}, crosstabs:{}}."""
    import pandas as pd
    skip = {id_col} if id_col else set()
    qcols = [c for c in df.columns if c not in skip]
    freqs = {}
    for c in qcols:
        t = df[c].value_counts(dropna=False).rename("count").reset_index()
        t.columns = [c, "count"]
        t["percent"] = (t["count"] / len(df) * 100).round(1)
        freqs[c] = t
    crosstabs = {}
    if group_col and group_col in df.columns:
        crosstabs = {c: pd.crosstab(df[c], df[group_col]) for c in qcols if c != group_col}
    return {"n": len(df), "frequencies": freqs, "crosstabs": crosstabs}


PV_FIG_CAVEAT = ("AI-assisted coding of patient input \u2014 computational first pass, not a validated "
                 "clinical finding; review before use. Descriptive counts on respondents, not prevalence. "
                 "See SESSION_LEDGER.md.")


def theme_figures(theme_freq=None, poll=None, outdir="pv_figures", title_prefix=""):
    """Render synthesis figures (theme frequency per topic; poll frequency per
    question). Returns list of PNG paths."""
    import os, matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(outdir, exist_ok=True)
    paths = []
    if theme_freq is not None and not theme_freq.empty:
        for topic, sub in theme_freq.groupby("topic"):
            sub = sub.sort_values("n_testimonials")
            fig, ax = plt.subplots(figsize=(8, max(2.2, 0.5 * len(sub)) + 0.55))
            ax.barh(sub["label"], sub["n_testimonials"], color="#4C72B0")
            ax.set_xlabel("Testimonials mentioning (n)")
            ax.set_title(f"{title_prefix}Theme frequency — {topic.replace('_', ' ')}")
            fig.tight_layout(rect=[0, 0.10, 1, 1])
            fig.text(0.01, 0.02, PV_FIG_CAVEAT, fontsize=6, color="#888888", style="italic", wrap=True)
            p = os.path.join(outdir, f"theme_freq_{topic}.png")
            fig.savefig(p, dpi=150); plt.close(fig); paths.append(p)
    if poll is not None:
        for col, t in poll.get("frequencies", {}).items():
            tt = t.sort_values("count")
            fig, ax = plt.subplots(figsize=(8, max(2.2, 0.5 * len(tt)) + 0.55))
            ax.barh(tt[col].astype(str), tt["count"], color="#55A868")
            ax.set_xlabel("Respondents (n)")
            ax.set_title(f"{title_prefix}Poll — {col}")
            fig.tight_layout(rect=[0, 0.10, 1, 1])
            fig.text(0.01, 0.02, PV_FIG_CAVEAT, fontsize=6, color="#888888", style="italic", wrap=True)
            p = os.path.join(outdir, f"poll_{col}.png")
            fig.savefig(p, dpi=150); plt.close(fig); paths.append(p)
    return paths
