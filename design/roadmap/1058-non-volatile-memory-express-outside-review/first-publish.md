---
crate: non_volatile_memory_express
repository: partsfoundry/non_volatile_memory_express
review: open
names: open
combine: met
soak: open
next: Run the `FLBAS` bench row of partsfoundry/non_volatile_memory_express#76 and take the address types of nifeos/nife#5110, then the names round of partsfoundry/non_volatile_memory_express#78
hold_bench: ../1058-non-volatile-memory-express-outside-review.md#follow-on
---
# First publish

An appendix to [the milestone](../1058-non-volatile-memory-express-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1058-non-volatile-memory-express-outside-review.md) reads PARTIAL.
2. The names stand ratified: open. The builders and constants that [partsfoundry/non_volatile_memory_express#52](https://github.com/partsfoundry/non_volatile_memory_express/pull/52) added still wait for a names round. The names that [partsfoundry/non_volatile_memory_express#55](https://github.com/partsfoundry/non_volatile_memory_express/pull/55) and [partsfoundry/non_volatile_memory_express#56](https://github.com/partsfoundry/non_volatile_memory_express/pull/56) added for [1149](../1149-non-volatile-memory-express-release-review.md#names) carry the maintainer's provisional ratification, and their names round waits until work on the first publish starts.
3. The crate stays standalone, or its combine question has settled: met. [1149](../1149-non-volatile-memory-express-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT. A ruling covers each of its one-way doors D1 to D7; the crate built every P0 and P1 finding, and P2-1, P2-3 and P2-6 read Will not fix for 0.1.0.
4. The pre-release tag has soaked: open on 2 and 5c. Judged against `v0.1.0-pre.8`, at `680f433d`, from release run [48277307132](https://github.com/partsfoundry/non_volatile_memory_express/actions/runs/48277307132). The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [50839693847](https://github.com/partsfoundry/non_volatile_memory_express/actions/runs/50839693847), failed its settings drift and stranger cadence jobs.
   - 3, a green dry run: met. Release run [48276906415](https://github.com/partsfoundry/non_volatile_memory_express/actions/runs/48276906415), for `0.1.0-pre.8` on `680f433d`, passed its gate and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-18`.
   - 5a, nife pinned at the tag: met. [nifeos/nife#4497](https://github.com/nifeos/nife/pull/4497) (merge `25d8c19745`) pins every nifeos/nife manifest at the tag commit `278492ed`, and no `[patch]` names the crate.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.7 --release-type minor` passes 202 checks against `main` at `278492e`, the tag's own commit, and no check fails. The commits after it change workflow files only.
   - 5c, no proposed break: open. [partsfoundry/non_volatile_memory_express#55](https://github.com/partsfoundry/non_volatile_memory_express/pull/55) and [partsfoundry/non_volatile_memory_express#56](https://github.com/partsfoundry/non_volatile_memory_express/pull/56) built the breaking findings of [1149](../1149-non-volatile-memory-express-release-review.md), and its two remaining findings, P2-3 and P2-6, are additions after 0.1.0. Milestone 200 (a virtual address and a physical address stop being the same type), not started, proposes a break: [its decision 5](../0200-address-kinds-are-types.md#decisions) gives this crate's queue and data addresses the type `VirtualDeviceAddress` and changes their `physical_address` names. Milestone 1123 (the NVMe driver learns of a completion by interrupt, not by polling), not started, takes the interrupt-enable flag and the vector in a second builder for a later release. It leaves `Command::create_io_completion_queue` as it is for 0.1.0, by the maintainer's provisional ruling of 2026-12-23 (UTC) on partsfoundry/non_volatile_memory_express#98, so it no longer proposes a break. The open names round, partsfoundry/non_volatile_memory_express#78, may rename public items too. The soak needs a new judgment on a later tag that carries the changes of milestone 200 and the names round.

## What holds the publish

The `FLBAS` bench row of [the milestone](../1058-non-volatile-memory-express-outside-review.md#follow-on) (decision 6).
