---
status: NOT-STARTED
raised: 2026-12-29
milestone_dependencies: none
decision_dependencies: 346
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1348. Extract the software factory from its tenants

*(The number and the slug are provisional.)*

Follows decision 346 (the software factory is its own organization). That decision sets the
structure, and this milestone carries out the extraction in the order it gives.

Reuse: the existing nifeos/agent_workflow scripts, agent definitions, workflow skills and
templates; partsfoundry/crate-workflows' reusable workflows, crate scaffold, settings engine,
fixtures and its `docs/cross-organization-canary.md` runbook; and `script/app_installations`.
No new tool is named.

## Goal

A factory organization that serves any tenant through configuration alone, extracted from the
policy and data of its tenants. Another tenant can onboard without code edits, and someone can
try another factory.

## Where the boundary falls today

- In nifeos/agent_workflow, `script/gh_reads.py` names a fixed `REPOSITORIES` pair.
  `script/low_risk_review.py` matches `(?:nifeos|partsfoundry)` links and holds per-owner
  allowlists. `script/orchestrator_pass.py`, `script/orchestrator_sonnets.py` and
  `script/unfinished_cap.py` search both organizations. `script/app_installations.toml` lists the
  organizations, the report repository and excluded repositories. Agents and skills cite
  nifeos/record decisions and nifeos/nife paths.
- In partsfoundry/crate-workflows, `settings/repository-settings.json` holds the `template` block,
  the `owners` table, `kinds`, `descriptions`, crate lists, `repositories_elsewhere` and
  overrides. `helpers/own-crates.txt` and `helpers/crates-io-owners.txt` hold crate lists. Its
  settings tools read organization teams, App installations and organization secrets, including
  `SMELTER_APP_ID` and `SMELTER_PRIVATE_KEY`. `docs/adopting-this-template.md` and
  `docs/cross-organization-canary.md` describe adding an owner organization.
- Callers in both organizations pin `uses: partsfoundry/crate-workflows/...@<sha>` and
  `uses: nifeos/agent_workflow/...@<sha>`. Repository Actions allowlists name those patterns, and
  Dependabot configurations exclude `partsfoundry/*` and `nifeos/*`. The record and nife vendor
  parts of crate-workflows at pinned commits.

## The scope

1. Take a boundary inventory that gives every piece a home, factory or tenant. It covers the
   scripts, agents, skills, workflows, settings, canaries and fixtures named above.
2. Replace the hardcoded served-organization assumptions and tenant policy in the factory with
   configuration.
3. Move tenant data out of crate-workflows' settings to tenant-owned configuration, so the factory
   holds only its own defaults and fixtures.
4. Define what a tenant supplies, the access a factory gets and how a tenant revokes that access.
5. Prove the extraction with a throwaway tenant through the cross-organization canary runbook,
   using configuration alone.
6. Transfer the factory repositories to the factory organization. Update pins, allowlists,
   exclusions, vendored references and prose in one coordinated change.

## Done when

- The boundary inventory gives every piece a home, factory or tenant, with none left unassigned.
- No hardcoded served-organization set stays in the factory, and configuration supplies every
  served organization and tenant policy.
- Tenant data lives in tenant-owned configuration, and crate-workflows' settings hold only factory
  defaults and fixtures.
- The tenant contract states what a tenant supplies, the access a factory receives, and how a
  tenant revokes it.
- A throwaway tenant completes the cross-organization canary through configuration alone.
- The factory repositories live in the factory organization, and every caller pin, Actions
  allowlist, Dependabot exclusion, vendored pin, script reference and prose passage names the new
  home in one coordinated change.

## Open questions

For later rulings:

- The factory organization's name.
- Where the factory's own decisions and governance live.
- The shape of the tenant contract.
- How the factory organization bootstraps its own repositories and secrets.
- Which governance a tenant supplies.

## Index row

A factory organization that serves any tenant through configuration alone, extracted from the
policy and data of its tenants, so another tenant can onboard without code edits and someone can
try another factory.
