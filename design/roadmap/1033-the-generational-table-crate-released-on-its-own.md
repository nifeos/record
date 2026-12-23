---
status: BUILT
built: 2026-12-01
raised: 2026-11-05
milestone_dependencies: 887
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1033. `generational_table`: the fixed-capacity, proved slotmap, released on its own

*(Number provisional until the integrator mints it. The title and slug are drafts. Milestone 820
(`extensible_host_controller_interface`: proven xHCI logic, released on its own) is the shape this
follows.)*

`generational_table` is the third crate in the ruled publication order (see the release order of milestone 857 (crates released on their own)).
The architect reviewed it and ruled publish. The crate is the fixed-capacity,
allocation-free, proved member of the slotmap family. Its README states how it differs and lists its
costs under `BUGS`. It points users who need growth to `slotmap` and `thunderdome`.

## What exists

- `partsfoundry/generational_table`: `Table<T, N>` and `EntryName<T>` with its `to_bits`, `from_bits` and
  `NEVER_MINTED`, every name ratified, about 820 lines with tests and
  harnesses, no dependencies and `#![forbid(unsafe_code)]`. Its mechanism is in Generational names (`nifeos/nife:notes/generational-names.md`).
- Five Kani harnesses, each with a falsification patch under that repository's
  `falsifications/`. They prove five things. A removed name never resolves
  again. A dead name stays dead whatever operations follow. A name the table never minted resolves
  to nothing. Live names are distinct and resolve to their own entry. A bounded walk yields every
  live entry.
- The release record, generational_table and the existing crates (`nifeos/nife:notes/generational-table-and-existing-crates.md`),
  answers whether a published crate already covers an allocation-free, fixed-capacity generational
  table. None does: `slotmap` needs an allocator and lets two `u64` names reach one entry, `coca` is
  dormant and `unsafe`-heavy, and `triple_arena`'s stack backing has no `const` constructor, one
  generation for the whole arena and `unsafe` storage.

Reuse: none exists that fits. Searched crates.io and read twelve candidates from source (`slotmap`, `thunderdome`, `coca`, `triple_arena`, `heapless` and seven more); the release record gives each verdict.

## The soak

- The crate lives in `partsfoundry/generational_table`, on the shared template of milestone 887 (crate
  repositories share one CI template) with its callers pinned at `partsfoundry/crate-workflows`
  `965f58a`. `script/apply-settings` applied the settings there: both rulesets, the `crates-io`
  environment with calef as reviewer, the labels, the team and private vulnerability reporting. The crate
  is published, so its manifest no longer carries `publish = false`.
- nife keeps no copy. `kernel` and `memory_regions` depend on `generational_table` by version, `"0.1.0"`,
  from crates.io, and `Cargo.lock` records the registry checksum. The verify
  table, the Kani reach list, the Kani peaks table and the mutation triage no longer list it; the
  repository's own `proofs / kani` and `proofs / falsify` jobs prove the five harnesses.
- The latest tag and each of the soak's
  [end conditions](../../notes/crate-move.md#the-soaks-five-end-conditions), met or open, are in
  [the first-publish appendix](1048-generational-table-outside-review/first-publish.md) of milestone
  1048 (`generational_table`: what an outside maintainer would fix before 0.1.0).

## Published

The crate is on crates.io at 0.1.0, from the tag `v0.1.0` at `8f85f90c`. calef bound the trusted
publisher to `partsfoundry/generational_table` (workflow `release.yml`, environment `crates-io`),
deleted the first-publish token, and `github:partsfoundry:crate-maintainers` owns the crate. nife
consumes it by version. The crate took the third slot, after `file_allocation_table` (milestone
813) and `extensible_host_controller_interface` (milestone 820).

## BUGS

- The `nife-smelter` app is not installed on `partsfoundry/generational_table`, and the repository
  holds none of the organization secrets `NIFE_SMELTER_APP_ID`, `NIFE_SMELTER_PRIVATE_KEY` and
  `SETTINGS_TOKEN` (named `SMELTER_APP_ID` and `SMELTER_PRIVATE_KEY` since 2026-12-16 UTC).
  `script/apply-settings` refused the app (the API wants an organization owner). The release
  workflow's tag job and the weekly settings-drift job need them, so both wait on calef. None of
  this holds now: the `partsfoundry-smelter` app and all three secrets reach every repository of the
  organization.

- Insert scans first-fit in O(N). The README states it.
- `[Option<T>; N]` spends a tag per slot on any `T` without a niche. The README states it.
- A slot retires after 2^32 - 1 occupants, which shrinks the table's capacity by one. The README
  states it.
- Measured demand for fixed-capacity tables is close to nothing, so the crate may find few users.
  The README says so.

## Follow-on

- **Done.** The tag, the publication, the trusted publisher and nife's consumption by version; see *Published*.
- **Recorded.** An organization owner installs the `nife-smelter` app and grants the three secrets;
  see *BUGS* above.

## Index row

nife's generational table of named slots, with its five Kani proofs and their falsification patches, moves to its own `nifeos` repository. It publishes on crates.io as `generational_table` 0.1, the fixed-capacity, allocation-free member of the slotmap family. nife then consumes the release.
