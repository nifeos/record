---
crate: memory_address_kinds
repository: partsfoundry/memory_address_kinds
review: open
names: open
combine: open
soak: open
next: The rest of milestone 200, then the outside review of milestone 1250 and a semver check from the tag
---
# First publish

An appendix to [the milestone](../0200-address-kinds-are-types.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source. `moho_abi` and the driver crates take this crate, so none of them can publish before it does.

1. The outside review has closed: open. [Milestone 1250 (`memory_address_kinds`: an outside review before its first release)](../1250-memory-address-kinds-outside-review.md) is the crate's outside review, and it reads NOT-STARTED. The review runs once [the milestone](../0200-address-kinds-are-types.md) that builds the crate has built the types into `moho_abi` and the driver crates, and that milestone reads PARTIAL. The condition holds when 1250 reads BUILT.
2. The names stand ratified: open. The three type names stand ratified (2026-08-31 UTC) and a ruling of 2026-11-30 (UTC) gave the crate its name, under [the milestone's decisions](../0200-address-kinds-are-types.md#decisions); the aligning-down method's name is provisional.
3. The crate stays standalone, or its combine question has settled: open. The crate has no release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) yet. Its decision 1 makes it a crate of its own, which more than one repository uses.
4. The pre-release tag has soaked: open. The tag to judge is `v0.1.0-pre.1`, at `708ac40`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Weekly run [51335234889](https://github.com/partsfoundry/memory_address_kinds/actions/runs/51335234889), dispatched on `main`, finished green on 2026-12-23 (UTC).
   - 3, a green dry run: met. Release run [48404287730](https://github.com/partsfoundry/memory_address_kinds/actions/runs/48404287730) rehearsed the package at `708ac40` and passed, and run [48405308660](https://github.com/partsfoundry/memory_address_kinds/actions/runs/48405308660) made `v0.1.0-pre.1`.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-08`, and `docs/stranger-test-run-2026-12-08.md` records the run.
   - 5a, nife pinned at the tag: open. Every manifest in nife that names the crate pins it by `rev` at `708ac40ed8bb`, version `0.1.0-pre.1`, and no `[patch]` names it. Those pins are a `rev`, and [the condition](../../../notes/crate-move.md#the-soaks-five-end-conditions) asks for the release tag. The crate [may stay on its `rev`](https://github.com/nifeos/record/pull/901#issuecomment-8080928267) until nifeos/nife#5402 moves it.
   - 5b, the semver check against the tag: open. No record shows a run of `cargo semver-checks` from `v0.1.0-pre.1` to `main`.
   - 5c, no proposed break: open. [The milestone](../0200-address-kinds-are-types.md) has consumers left to convert; its Follow-on section says where the list is.
