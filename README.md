# EL-PFDD Navigator

A specialist agent profile and nine companion skills for **Claude Science**,
built to help patient-led organizations — most often rare-disease nonprofits —
plan and run an **Externally-Led Patient-Focused Drug Development (EL-PFDD)**
meeting with the U.S. FDA, and turn it into a **Voice of the Patient** report and
a publication.

The Navigator is **discovery-first and non-prescriptive**. It runs a short
interview before proposing anything, places the organization on an 11-stage
EL-PFDD lifecycle, and composes the right skills for that stage. Everything it
produces is **options to review, tiered by cost / effort / horizon — never a
prescription.** The leader decides.

> An EL-PFDD meeting is about the **disease and lived experience — not any
> product** — and an EL-PFDD meeting and its outputs are **not FDA-endorsed**.
> Nothing here is medical, legal, or financial advice. Cost figures are
> illustrative ranges anchored to disclosed real examples; your numbers will vary.

## What's in this repository

```
agent/
  profile.json        # picker metadata + settings (name, description, access)
  system_prompt.md    # the agent's identity / opening system prompt
skills/
  elpfdd-demo/                 # guided onboarding tour + runnable synthetic quickstart
  elpfdd-readiness/            # scored readiness self-assessment + go/build-first/handoff
  elpfdd-loi-drafter/          # ~3-page Letter of Intent draft + submission checklist
  elpfdd-plan-budget/          # ~18-24 month timeline (Gantt) + 3-tier budget
  elpfdd-funding-industry/     # sponsor-prospect map + outreach + independence guardrails
  elpfdd-meeting-design/       # agenda (FDA 2-topic model) + discussion & polling banks
  elpfdd-speaker-support/      # representation matrix, coaching, accessibility, peer support
  patient-voice-analysis/      # testimonials + polls -> coded themes + stats + figures
  voice-of-the-patient-report/ # FDA-structured VOP report + docket filing + publication path
export_manifest.json  # index of exported files
install.py            # one-shot installer (run in the Claude Science repl tool)
LICENSE               # MIT
```

Each skill directory contains a `SKILL.md` (the guidance the agent loads) and a
`kernel.py` (helper functions auto-loaded into the kernel), plus templates and a
synthetic worked example where relevant.

## The lifecycle it walks you through

Five phases, eleven stages, typically ~18–24 months end to end:

- **A — Readiness & decision:** are we ready? is it worth it? *(elpfdd-readiness)*
- **B — Securing the slot:** Letter of Intent → FDA acceptance & liaison *(elpfdd-loi-drafter)*
- **C — Build-out:** plan, budget, funding, meeting design, speaker support
  *(elpfdd-plan-budget, elpfdd-funding-industry, elpfdd-meeting-design, elpfdd-speaker-support)*
- **D — Community & data:** collect stories, run the meeting, poll, analyze
  *(patient-voice-analysis)*
- **E — Report-out & impact:** Voice of the Patient report, docket, publication
  *(voice-of-the-patient-report)*

Active build-out is anchored to the date the FDA **accepts** the meeting request
(not a fixed lead time); downstream deadlines back-plan from the meeting day.

## The skills chain end-to-end

One shared `elpfdd_project_profile.json` threads through every skill, so each
stage builds on the last. The meeting-design polling bank is tagged to the
patient-voice-analysis codebook, and a bridge converts the analysis output
directly into the report's expected input:

```
readiness → LOI → plan/budget + funding → meeting-design
          → patient-voice-analysis → voice-of-the-patient-report
```

A single synthetic disease — **"Meridian Syndrome (MDS)"**, a fictional
ultra-rare pediatric neuromuscular disorder — is threaded through all nine skills
so they demonstrably chain. Every name, quote, and number in it is invented and
labeled synthetic.

## Onboarding

On the first message of a new session, the Navigator briefly offers a choice:
a **guided demo** (a plain-language tour plus a runnable synthetic quickstart that
produces a real readiness snapshot, timeline, and budget on the Meridian Syndrome
example), or **going straight into discovery** for the leader's own disease. It
does this once, then proceeds.

## Handoffs

If an organization needs to build foundational capacity first (coalition, funding
path, community data), the Navigator **proposes** a handoff to the
`patient-org-capacity-engine` (shipped in the companion
[patient-organization-navigator](https://github.com/ruthannepai-tech/patient-organization-navigator)
repository) — never forced. It also accepts handoffs down from that engine when
an EL-PFDD is the recommended next move.

## Install

From a Claude Science conversation, in the **`repl`** tool, from the root of a
clone of this repository:

```python
exec(open("install.py").read())
```

The installer is idempotent (safe to re-run; it updates in place). It publishes
all nine skills and creates/updates the `EL_PFDD_NAVIGATOR` agent. It then prints
the one tool call to create the analysis environment
(`pandas` / `numpy` / `matplotlib` / `seaborn`), which you run separately since
environment creation is a tool, not part of the SDK.

## Integrity & safety

- Facts are sourced; no invented dates, costs, or citations.
- AI-assisted coding, themes, and scores are labeled computational and
  human-review-gated — never presented as clinical or validated results.
- Not medical, legal, or financial advice; disclaimers point to professionals.
- Patient privacy and consent are protected; the meeting is about the disease,
  not any product; outputs are not FDA-endorsed.
- An append-only session ledger logs assumptions and open items; the Navigator
  stops and asks at hard gates.

## License

MIT — see [LICENSE](LICENSE).
