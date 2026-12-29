---
status: DECIDED
raised: 2026-12-29
decided: 2026-12-29
ratified_by: calef
---

# 346. The software factory is its own organization

*(The section number is provisional until the merge queue lands it.)*

## The rule in force

1. The model has four kinds of organization: nifeos, partsfoundry, a software factory organization,
   and a customer (tenant) organization the factory builds for. More tenant organizations will
   come, and someone may try another factory. The factory must therefore extract cleanly from
   every organization it serves.

2. The factory organization owns the reusable factory. That holds the agent roles, workflow skills,
   scripts and templates now in nifeos/agent_workflow, and the reusable CI workflows, crate
   scaffold, settings engine and fixtures now in partsfoundry/crate-workflows. It also holds the
   canaries and test fixtures. A factory serves tenants by configuration, not by sharing an owner.

3. A tenant keeps its own design record, decisions and policy. It also keeps the tenant data now
   embedded in factory repositories: `owners` entries, `kinds` rows, `descriptions`,
   `own-crates` and `crates-io-owners` lists, topics, `repositories_elsewhere` and
   served-organization lists. The tenant owns its GitHub resources, namely release Apps,
   organization secrets, teams, environment reviewers, rulesets and crates.io trusted publishers.
   It owns its machine-local facts and host configuration, including lab and orchestrator config.

4. A tenant that uses a factory supplies configuration, policy, and the access the factory needs.
   The contract between tenant and factory is explicit, because that is what makes the factory
   replaceable.

5. The factory organization's name, its repository names and the exact tenant contract stay open.
   This decision sets the structure, not the names.

## The alternatives, and why they lose

- Moving the shared repositories to a personal account loses organization teams, organization
  secrets and organization security configuration. It also couples public infrastructure to one
  person.
- Leaving the factory embedded in nifeos and partsfoundry means a new tenant needs code edits, and
  a second factory cannot reuse the pieces.

## The order

1. Take a boundary inventory and write a tenant-contract proposal.
2. Extract in place. Replace the hardcoded served-organization sets and tenant policy with
   configuration. Prove the result against a throwaway tenant through crate-workflows'
   cross-organization canary runbook.
3. Transfer the factory repositories to the factory organization. In one coordinated change, update
   every caller pin, Actions allowlist, Dependabot exclusion, vendored pin and script reference.
4. Write the tenant contract spec only if someone actually tries another factory.
