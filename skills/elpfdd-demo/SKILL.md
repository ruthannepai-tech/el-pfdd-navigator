---
name: elpfdd-demo
description: Guided onboarding tour and runnable quickstart for the EL-PFDD Navigator suite. Load this when a user is new, asks "how do I use this", "give me a demo", "walk me through it", "getting started", "show me an example", "what can you do", or needs a tour of the readiness / LOI / plan-budget / funding / meeting-design / speaker-support / patient-voice-analysis / voice-of-the-patient-report skills. Orients a patient-org leader (non-scientist) and runs a fast synthetic worked example.
---

# EL-PFDD Navigator - guided tour & quickstart

This skill onboards a **new user** to the EL-PFDD Navigator: what it is, how to
talk to it, the lifecycle it walks you through, the eight skills and when each is
used, and a **runnable quickstart** on a synthetic example so you see real output
in one step.

**Audience:** a patient-organization leader - expert in your community, usually
not a scientist or engineer, small budget, high stakes. Everything the Navigator
produces is **options to review, tiered by cost/effort/horizon - never a
prescription.** You decide.

> The Navigator helps you plan an **Externally-Led Patient-Focused Drug
> Development (EL-PFDD)** meeting with the FDA. The meeting is about your
> **disease and lived experience - not any product** - and an EL-PFDD meeting and
> its outputs are **not FDA-endorsed**. Nothing here is medical, legal, or
> financial advice.

## Helpers (auto-loaded from `kernel.py`)

- `demo_tour()` - returns the full narrated walkthrough (what the Navigator is,
  the 5-phase / 11-stage lifecycle, the 8 skills, how outputs work, safety).
- `example_prompts()` - copy-paste starter prompts a new user can send.
- `demo_artifacts()` - an index of the bundled synthetic "Meridian Syndrome"
  worked-example outputs, so you can open real deliverables each skill produces.
- `run_quickstart_demo(outdir=None, skills_dir=None)` - runs a fast synthetic
  slice end to end (readiness snapshot -> timeline Gantt -> tiered budget) and
  writes the figures + a short README to `outdir`. No LLM, no network. Save the
  results with `save_artifacts(...)` to keep them.

## How to run the demo (agent workflow)

1. Call `demo_tour()` and present the walkthrough to the user in plain language.
2. Call `run_quickstart_demo()`, then `save_artifacts([...])` the returned paths
   and embed the figures so the user sees real output.
3. Call `example_prompts()` and offer the user copy-paste ways to start on their
   own disease.
4. Then move into the real **discovery interview** for the user's disease.

## The two ways to start a real session

- **Guided demo** (this skill): see the whole journey on the synthetic *Meridian
  Syndrome* example first.
- **Discovery interview**: the Navigator asks a short set of questions (disease,
  org maturity, community size, coalition, budget outlook, where you are in the
  lifecycle, what you want from this session), then composes the right skills for
  your stage. It never re-asks what you already told it.

## The eight skills at a glance

1. **elpfdd-readiness** - should you do an EL-PFDD? A scored self-assessment and a
   go / build-first / hand-to-capacity-engine recommendation.
2. **elpfdd-loi-drafter** - a ~3-page Letter of Intent draft to the FDA + a
   submission checklist and liaison follow-up templates.
3. **elpfdd-plan-budget** - an ~18-24 month timeline (Gantt), a milestone
   checklist, and a three-tier budget (lean / standard / comprehensive).
4. **elpfdd-funding-industry** - a sponsor-prospect map, outreach templates, and
   independence guardrails; sizes the external ask to your budget tier.
5. **elpfdd-meeting-design** - an agenda on the FDA two-topic model, discussion +
   live-polling banks, a run-of-show, and a moderator brief.
6. **elpfdd-speaker-support** - a representation matrix, recruitment plan,
   story-telling coaching, an accessibility checklist, and emotional-support
   guidance.
7. **patient-voice-analysis** - turns testimonials + poll results into coded
   themes, polling stats, and figures (AI-assisted coding is labeled and
   human-review-gated).
8. **voice-of-the-patient-report** - assembles the analysis into an FDA-structured
   Voice of the Patient report, docket-filing guidance, and a publication path.

One shared `elpfdd_project_profile.json` threads through all of them, so each
stage builds on the last. Every deliverable references `SESSION_LEDGER.md` and
carries its caveats on its face.
