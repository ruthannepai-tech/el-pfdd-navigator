# Worked example — Meridian Syndrome (SYNTHETIC)

**Everything here is fictional / illustrative — NOT real patient data.**

`run_mds_example.py` assembles a Voice of the Patient report for the fictional
"Meridian Syndrome (MDS)" EL-PFDD meeting using the skill's kernel.py helpers.

## Run
1. Load the skill: `skill({skill: "voice-of-the-patient-report"})` (defines the helpers).
2. In the python tool: `exec(open("run_mds_example.py").read()); main()`
   -> writes `mds_vop_report.md` (report + docket checklist appendix).

The full rendered deliverables (markdown, HTML, PDF with embedded figures, the
input profile + analysis JSON, and the two synthesis figures) are saved as
project artifacts from the build session.
