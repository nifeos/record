---
crate: jh7110_clock_and_reset
repository: partsfoundry/jh7110_clock_and_reset
review: met
names: met
combine: met
soak: met
next: Ask the architect for the publish go: the four conditions hold and nothing holds the publish
---
# First publish

An appendix to [the milestone](../1072-jh7110-clock-and-reset-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1072-jh7110-clock-and-reset-outside-review.md) reads BUILT.
2. The names stand ratified: met. The public names of the [1072](../1072-jh7110-clock-and-reset-outside-review.md) baseline stand ratified, `POWER_MANAGEMENT_CHIP_BUS_BRING_UP` among them ([1072](../1072-jh7110-clock-and-reset-outside-review.md) decision 1). The architect ruled the names of [1212](../1212-jh7110-clock-and-reset-release-review.md#names) and of the bring-up walk ([1231](../1231-jh7110-clock-and-reset-carries-out-a-bring-up-plan.md#names)) on 2026-12-09 (UTC), and [partsfoundry/jh7110_clock_and_reset#27](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/27) builds them. One name, the parameter `maximum_status_reads`, is a provisional ruling of the maintainer.
3. The crate stays standalone, or its combine question has settled: met. [1212](../1212-jh7110-clock-and-reset-release-review.md), its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space), reads BUILT.
4. The pre-release tag has soaked: met. Judged against `v0.1.0-pre.5`, at `bef6a0c`; it carries the sealed `DeviceProperties` ([#21](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/21)), the bring-up walk (#23) and the names of #26 and #27. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [48272977951](https://github.com/partsfoundry/jh7110_clock_and_reset/actions/runs/48272977951), passed at `bef6a0c`, and `script/check-settings` finds no drift.
   - 3, a green dry run: met. Release run [48270890073](https://github.com/partsfoundry/jh7110_clock_and_reset/actions/runs/48270890073) at `bef6a0c` passed its gate, and run [48271121230](https://github.com/partsfoundry/jh7110_clock_and_reset/actions/runs/48271121230) made `v0.1.0-pre.5`.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-26`.
   - 5a, nife pinned at the tag: met. nifeos/nife@4b23482f33 (nifeos/nife#4640) pins `v0.1.0-pre.5` at the tag commit `bef6a0c`.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.5 --release-type minor`, on a fresh clone of `main` at `bef6a0c`, the tag's own commit, passes 202 checks and fails none, no semver update required (2026-12-09 UTC). The one change after `bef6a0c`, [#28](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/28), edits the README only.
   - 5c, no proposed break: met. [1212](../1212-jh7110-clock-and-reset-release-review.md) builds every ruled door, and its items P2-1, P2-2, P2-4 and P2-5 are additions that wait past 0.1.0 (a provisional ruling of the maintainer on 2026-12-08 UTC, accepted).

## What holds the publish

Nothing. Milestone [1231](../1231-jh7110-clock-and-reset-carries-out-a-bring-up-plan.md#follow-on) (`jh7110_clock_and_reset` carries out a bring-up plan), which the ruling on door D6 of [1212](../1212-jh7110-clock-and-reset-release-review.md) set as a gate, reads BUILT: `bring_up` at `v0.1.0-pre.5` brought the TRNG up from a held reset on a VisionFive 2, and the README names that commit. The first publish needs the architect's go.
