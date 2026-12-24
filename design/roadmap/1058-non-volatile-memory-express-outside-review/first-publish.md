---
crate: non_volatile_memory_express
repository: partsfoundry/non_volatile_memory_express
review: open
names: open
combine: met
soak: open
next: Pin `v0.1.0-pre.9` in nife through nifeos/nife#5110, run the `FLBAS` bench row of partsfoundry/non_volatile_memory_express#76 and the names round of partsfoundry/non_volatile_memory_express#78, then judge the soak again at a later tag that carries the ruled names
hold_bench: ../1058-non-volatile-memory-express-outside-review.md#follow-on
hold_dependency: ../0200-address-kinds-are-types/first-publish.md
---
# First publish

An appendix to [the milestone](../1058-non-volatile-memory-express-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1058-non-volatile-memory-express-outside-review.md) reads PARTIAL.
2. The names stand ratified: open. The builders and constants that [partsfoundry/non_volatile_memory_express#52](https://github.com/partsfoundry/non_volatile_memory_express/pull/52) added still wait for a names round. The names that [partsfoundry/non_volatile_memory_express#55](https://github.com/partsfoundry/non_volatile_memory_express/pull/55) and [partsfoundry/non_volatile_memory_express#56](https://github.com/partsfoundry/non_volatile_memory_express/pull/56) added for [1149](../1149-non-volatile-memory-express-release-review.md#names) carry the maintainer's provisional ratification, and their names round waits until work on the first publish starts. The same round, [partsfoundry/non_volatile_memory_express#78](https://github.com/partsfoundry/non_volatile_memory_express/issues/78), gives new names to the public items that say `physical_address`, which [decision 5 of milestone 200](../0200-address-kinds-are-types.md#decisions) changes.
3. The crate stays standalone, or its combine question has settled: met. [1149](../1149-non-volatile-memory-express-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT. A ruling covers each of its one-way doors D1 to D7; the crate built every P0 and P1 finding, and P2-1, P2-3 and P2-6 read Will not fix for 0.1.0.
4. The pre-release tag has soaked: open on 5a and 5c. Judged against `v0.1.0-pre.9`, at `c54b130746`, from release run [51507044233](https://github.com/partsfoundry/non_volatile_memory_express/actions/runs/51507044233), which tagged that commit on 2026-12-24 (UTC) and published nothing. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Run [51533247454](https://github.com/partsfoundry/non_volatile_memory_express/actions/runs/51533247454), dispatched on 2026-12-24 (UTC), passed every job at `c54b130746`, the tag's commit, its stranger cadence among them.
   - 3, a green dry run: met. Release run [51506063653](https://github.com/partsfoundry/non_volatile_memory_express/actions/runs/51506063653), for `0.1.0-pre.9` on `c54b130746`, passed its gate and rehearsal and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-23`, and `docs/stranger-test-runs/2026-12-23.md` records the run.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin `0.1.0-pre.8` at `680f433d`, not `v0.1.0-pre.9`, and no `[patch]` names the crate. [nifeos/nife#5110](https://github.com/nifeos/nife/issues/5110) lists the pin at `v0.1.0-pre.9` as open, after nife's `moho_abi` pin.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.9 --release-type minor` passes 202 checks against `main` at `c54b130746`, the tag's own commit, and no check fails.
   - 5c, no proposed break: open. [partsfoundry/non_volatile_memory_express#55](https://github.com/partsfoundry/non_volatile_memory_express/pull/55) and [partsfoundry/non_volatile_memory_express#56](https://github.com/partsfoundry/non_volatile_memory_express/pull/56) built the breaking findings of [1149](../1149-non-volatile-memory-express-release-review.md), and its three remaining findings, P2-1, P2-3 and P2-6, are additions after 0.1.0. Milestone 200 (a virtual address and a physical address stop being the same type) landed its types for this crate in `v0.1.0-pre.9`: [partsfoundry/non_volatile_memory_express#101](https://github.com/partsfoundry/non_volatile_memory_express/pull/101) gives every address the controller reads the type `VirtualDeviceAddress` and changes no public name. [Decision 5 of milestone 200](../0200-address-kinds-are-types.md#decisions) changes the `physical_address` names of those addresses, and the new names wait on the open names round, [partsfoundry/non_volatile_memory_express#78](https://github.com/partsfoundry/non_volatile_memory_express/issues/78), which may rename other public items too. Milestone 1123 (the NVMe driver learns of a completion by interrupt, not by polling), not started, takes the interrupt-enable flag and the vector in a second builder for a later release. It leaves `Command::create_io_completion_queue` as it is for 0.1.0, by the maintainer's provisional ruling of 2026-12-23 (UTC) on partsfoundry/non_volatile_memory_express#98, so it no longer proposes a break. The soak needs a new judgment on a later tag that carries the names round's renames and that nife pins.

## What holds the publish

The `FLBAS` bench row of [the milestone](../1058-non-volatile-memory-express-outside-review.md#follow-on) (decision 6). The crate also depends on `memory_address_kinds`, which is not on crates.io, so its publish waits for that crate's first release; [the crate's appendix](../0200-address-kinds-are-types/first-publish.md) says what that waits for.
