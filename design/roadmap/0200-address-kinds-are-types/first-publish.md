---
crate: memory_address_kinds
repository: partsfoundry/memory_address_kinds
review: open
names: open
combine: open
soak: open
next: The outside review of milestone 1250 and a semver check from the tag
---
# First publish

An appendix to [the milestone](../0200-address-kinds-are-types.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source. `moho_abi` and the driver crates take this crate, so none of them can publish before it does.

1. The outside review has closed: open. [Milestone 1250 (`memory_address_kinds`: an outside review before its first release)](../1250-memory-address-kinds-outside-review.md) is the crate's outside review, and it reads NOT-STARTED. [The milestone](../0200-address-kinds-are-types.md) that built the crate built the types into `moho_abi` and the driver crates, and it reads BUILT, so the review can run. The condition holds when 1250 reads BUILT.
2. The names stand ratified: open. The three type names stand ratified (2026-08-31 UTC) and a ruling of 2026-11-30 (UTC) gave the crate its name, under [the milestone's decisions](../0200-address-kinds-are-types.md#decisions); the aligning-down method's name is provisional.
3. The crate stays standalone, or its combine question has settled: open. The crate has no release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) yet. Its decision 1 makes it a crate of its own, which more than one repository uses.
4. The pre-release tag has soaked: open. The tag to judge is `v0.1.0-pre.1`, at `708ac40`. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [51335234889](https://github.com/partsfoundry/memory_address_kinds/actions/runs/51335234889), dispatched on `main`, finished green on 2026-12-23 (UTC).
   - 3, a green dry run: met. Release run [48404287730](https://github.com/partsfoundry/memory_address_kinds/actions/runs/48404287730) rehearsed the package at `708ac40` and passed, and run [48405308660](https://github.com/partsfoundry/memory_address_kinds/actions/runs/48405308660) made `v0.1.0-pre.1`.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-08`, and `docs/stranger-test-run-2026-12-08.md` records the run.
   - 5b, the semver check against the tag: open. No record shows a run of `cargo semver-checks` from `v0.1.0-pre.1` to `main`.
   - 5c, no proposed break: open. [The milestone](../0200-address-kinds-are-types.md) reads BUILT, and its Follow-on section points to the issue for the signatures that still take a `u64`. [Milestone 1250](../1250-memory-address-kinds-outside-review.md) has not run, the crate's BUGS records the aligning-down method's name as provisional, and [milestone 1194 (MMIO register addresses stop being bare `u64`)](../1194-typing-mmio-register-addresses.md) extends the crate for MMIO addresses.
