---
crate: memory_address_kinds
repository: partsfoundry/memory_address_kinds
review: open
names: open
combine: open
soak: open
next: Close the open findings of the outside review and run a semver check from the tag
---
# First publish

An appendix to [the milestone](../0200-address-kinds-are-types.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source. `moho_abi` and the driver crates take this crate, so none of them can publish before it does.

1. The outside review has closed: open. The outside review milestone, [1250](../1250-memory-address-kinds-outside-review.md), records the review of the crate at `72e04d5` and reads PARTIAL, with items 1 to 6, 8, 9 and 10 Open, item 7 for the release commit, and Decision 1 ruled. [The milestone](../0200-address-kinds-are-types.md) that built the crate built the types into `moho_abi` and the driver crates, and it reads BUILT. The condition holds when 1250 reads BUILT.
2. The names stand ratified: open. The three type names stand ratified (2026-08-31 UTC) and a ruling of 2026-11-30 (UTC) gave the crate its name, under [the milestone's decisions](../0200-address-kinds-are-types.md#decisions). A ruling of 2027-01-02 (UTC) on [nifeos/record#1129](https://github.com/nifeos/record/issues/1129#issuecomment-8300745224) ratified `checked_previous_multiple_of` as the aligning-down method's name. Three names from [partsfoundry/memory_address_kinds#32](https://github.com/partsfoundry/memory_address_kinds/issues/32) wait for the names round: `strict_add` and `checked_distance_from` (provisional) and the `const` comparison (open).
3. The crate stays standalone, or its combine question has settled: open. The crate has no release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) yet. Its decision 1 makes it a crate of its own, which more than one repository uses. That review takes the findings of milestone 1250 as its baseline.
4. The pre-release tag has soaked: open. The tag to judge is `v0.1.0-pre.1`, at `708ac40`. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [51335234889](https://github.com/partsfoundry/memory_address_kinds/actions/runs/51335234889), dispatched on `main`, finished green on 2026-12-23 (UTC).
   - 3, a green dry run: met. Release run [48404287730](https://github.com/partsfoundry/memory_address_kinds/actions/runs/48404287730) rehearsed the package at `708ac40` and passed, and run [48405308660](https://github.com/partsfoundry/memory_address_kinds/actions/runs/48405308660) made `v0.1.0-pre.1`.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-08`, and `docs/stranger-test-run-2026-12-08.md` records the run.
   - 5b, the semver check against the tag: open. No record shows a run of `cargo semver-checks` from `v0.1.0-pre.1` to `main`.
   - 5c, no proposed break: open. [The milestone](../0200-address-kinds-are-types.md) reads BUILT, and its Follow-on section points to the issue for the signatures that still take a `u64`. [Milestone 1250 (what an outside maintainer would fix)](../1250-memory-address-kinds-outside-review.md) records items 1 to 5, 8, 9 and 10 open, item 6 open, item 7 at the release, and Decision 1 ruled on [nifeos/record#1129](https://github.com/nifeos/record/issues/1129). Item 9 removes the crate's provisional wording, and item 10 adds the four operations of [partsfoundry/memory_address_kinds#32](https://github.com/partsfoundry/memory_address_kinds/issues/32) to 0.1.0; none proposes a break. [Milestone 1194 (MMIO register addresses stop being bare `u64`)](../1194-typing-mmio-register-addresses.md) adds no kind to the crate: a ruling of 2027-01-02 (UTC) on [nifeos/nife#5564](https://github.com/nifeos/nife/issues/5564) makes a register address a `PhysicalMemoryAddress`.
