---
crate: memory_address_kinds
repository: partsfoundry/memory_address_kinds
review: open
names: open
combine: open
soak: open
next: Milestone 200, then the outside review of milestone 1250, a weekly run and a first pre-release tag
---
# First publish

An appendix to [the milestone](../0200-address-kinds-are-types.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source. `moho_abi`, `page_frames` and the driver crates take this crate, so `e1000e_ethernet` and `designware_ethernet_quality_of_service` cannot publish before it does.

1. The outside review has closed: open. [Milestone 1250 (`memory_address_kinds`: an outside review before its first release)](../1250-memory-address-kinds-outside-review.md) is the crate's outside review, and it reads NOT-STARTED. The review runs once [the milestone](../0200-address-kinds-are-types.md) that builds the crate has built the types into `moho_abi` and the driver crates, and that milestone reads PARTIAL. The condition holds when 1250 reads BUILT.
2. The names stand ratified: open. The three type names stand ratified (2026-08-31 UTC) and a ruling of 2026-11-30 (UTC) gave the crate its name, under [the milestone's decisions](../0200-address-kinds-are-types.md#decisions); the aligning-down method's name is provisional.
3. The crate stays standalone, or its combine question has settled: open. The crate has no release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) yet. Its decision 1 makes it a crate of its own, which more than one repository uses.
4. The pre-release tag has soaked: open. The repository has no tag, and its manifest reads `0.1.0`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The repository has had no weekly run (read 2026-12-09 UTC).
   - 3, a green dry run: open. The repository has had no release run.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-08`, and `docs/stranger-test-run-2026-12-08.md` records the run.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin an untagged commit, `15bc377`.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: open. [The milestone](../0200-address-kinds-are-types.md) has not built the types into `moho_abi` and the driver crates.
