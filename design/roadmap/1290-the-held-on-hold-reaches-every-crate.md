---
status: NOT-STARTED
raised: 2026-11-29
promoted_from: the-held-on-hold-reaches-every-crate
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1290. The `Held on` hold reaches every crate repository and moho_abi

Raised by lane/held-on-line, which added the `Held on` check to the reusable `hold.yml` in partsfoundry/crate-workflows (partsfoundry/crate-workflows#110) and to nife, the record and basalt.

Name: provisional. The lane mints no name.

Reuse: the crate-workflows release ritual and `scaffold/caller-workflows/hold.yml`; the work builds nothing new.

## What is there now

A crate repository runs the reusable `hold.yml` at the commit its own caller pins. Until that pin moves past #110, the crate's hold check reads labels only, and a `Held on` line there holds nothing. A count on 2026-11-29 (UTC) found 35 partsfoundry repositories with a `hold.yml` caller, pinned at six different commits, all before #110. nifeos/moho_abi pins all nine of its crate-workflows calls at one commit, also before #110.

An old caller keeps working on the new `hold.yml`: its hold job needs only `pull-requests: read`, and the new `rerun` job runs only on a schedule the old caller lacks.

## The work

1. Cut a crate-workflows release that contains #110.
2. Move each crate's pins to that release through the release ritual, with the scaffold's caller: the `edited` type, the 15-minute schedule, `workflow_dispatch` and `actions: write`. The schedule matters because these repositories have no merge queue, so only the `rerun` job clears a hold once its target merges.
3. moho_abi moves all nine pins together, as it does for every release.
4. Prove one crate with a failing and a passing `Held on` line before the rest.

## Index row

The crates and moho_abi run `hold.yml` at pins older than the `Held on` check; move them to a release that has it, with the scaffold's scheduled caller.
