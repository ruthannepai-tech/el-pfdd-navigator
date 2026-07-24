"""Runnable SYNTHETIC worked example for elpfdd-funding-industry.

Regenerates the Meridian Syndrome (MDS) funding deliverables:
  - prospect map (CSV + PNG figure)
  - independence policy document
  - funding playbook (plan + liaison steps + outreach templates)
  - seeded elpfdd_project_profile.json with the funding block written back

Everything is FICTIONAL / synthetic - not real data, not real companies.
Run from a kernel where the elpfdd-funding-industry skill is loaded (helpers
auto-loaded), or: `python examples/run_mds_example.py` after loading kernel.py.
For the figure, load the figure-style skill and call apply_figure_style() first.
"""
# The skill's kernel.py helpers (funding_plan, prospect_map, render_prospect_map,
# independence_policy, write_independence_policy, outreach_templates, liaison_playbook,
# save_profile) are auto-loaded when the skill loads.

PROFILE = {
    "org": {"name": "Meridian Alliance",
            "disease": "Meridian Syndrome (MDS) \u2014 FICTIONAL, synthetic",
            "coalition_partners": ["MDS Family Foundation (fictional)"],
            "maturity": "early-growth"},
    "meeting": {"format": "hybrid",
                "topics": ["most significant symptoms & daily-life impacts",
                           "treatment approaches & preferences"]},
    # budget as elpfdd-plan-budget would leave it (comprehensive/hybrid tier):
    "budget": {"tier": "comprehensive", "total_estimate": [39000, 111000],
               "sponsors": [], "sponsorship_liaison": None},
}


def main():
    plan = funding_plan(PROFILE)
    pm = prospect_map(PROFILE)
    render_prospect_map(PROFILE, out_csv="mds_prospect_map_SYNTHETIC.csv",
                        out_fig="mds_prospect_map_SYNTHETIC.png")
    write_independence_policy(PROFILE, out_path="mds_independence_policy_SYNTHETIC.md")
    save_profile(PROFILE, plan=plan, prospects=pm,
                 liaison="[designate before sponsor outreach] (synthetic example)",
                 sponsors=["Rare-disease umbrella foundation D (synthetic)",
                           "Gene-therapy developer A (synthetic)",
                           "Coalition partner in-kind support (synthetic)"],
                 policy_path="mds_independence_policy_SYNTHETIC.md",
                 prospect_map_path="mds_prospect_map_SYNTHETIC.csv",
                 path="elpfdd_project_profile.json")
    print("external funding to raise:", plan["external_to_raise_range"],
          "| target sponsors:", plan["target_n_sponsors"])


if __name__ == "__main__":
    main()
