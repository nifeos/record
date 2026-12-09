---
crate: jh7110_clock_and_reset
repository: partsfoundry/jh7110_clock_and_reset
review: met
names: open
combine: met
soak: met
next: Milestone 1231 (`jh7110_clock_and_reset` carries out a bring-up plan), the VisionFive 2 board run and the names round
hold_bench: ../1231-jh7110-clock-and-reset-carries-out-a-bring-up-plan.md#done-when
---
# First publish

An appendix to [the milestone](../1072-jh7110-clock-and-reset-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1072-jh7110-clock-and-reset-outside-review.md) reads BUILT.
2. The names stand ratified: open. The public names of the [1072](../1072-jh7110-clock-and-reset-outside-review.md) baseline stand ratified, `POWER_MANAGEMENT_CHIP_BUS_BRING_UP` among them ([1072](../1072-jh7110-clock-and-reset-outside-review.md) decision 1). The names round for the names [1212](../1212-jh7110-clock-and-reset-release-review.md)'s changes added is [partsfoundry/jh7110_clock_and_reset#26](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/26) (the `Domain` accessors and counts, `BringUpError::step_index`, `error` and `into_error`, `maximum_polls`, the duplicate GMAC0 transmit parent constant, and the `_count` fields of `Error`). Its rulings of 2026-12-09 (UTC) ratify the first three and leave the rest provisional. The names of the bring-up walk ([#23](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/23)) are provisional too, for the names round of [1231](../1231-jh7110-clock-and-reset-carries-out-a-bring-up-plan.md).
3. The crate stays standalone, or its combine question has settled: met. [1212](../1212-jh7110-clock-and-reset-release-review.md), its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space), reads BUILT.
4. The pre-release tag has soaked: met. Judged against `v0.1.0-pre.4`, at `c9f57ab`; it carries the sealed `DeviceProperties` ([#21](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/21)), the bring-up walk (#23) and the names of #26. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [47906145547](https://github.com/partsfoundry/jh7110_clock_and_reset/actions/runs/47906145547), passed, and `script/check-settings` finds no drift.
   - 3, a green dry run: met. Release run [48221916585](https://github.com/partsfoundry/jh7110_clock_and_reset/actions/runs/48221916585) at `c9f57ab` passed its gate, and run [48242061797](https://github.com/partsfoundry/jh7110_clock_and_reset/actions/runs/48242061797) made `v0.1.0-pre.4`.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-26`.
   - 5a, nife pinned at the tag: met. nifeos/nife@6989c6e816 pins `v0.1.0-pre.4` at the tag commit `c9f57ab`.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.4 --release-type minor`, on a fresh clone of `main` at `c9f57ab`, the tag's own commit, passes 202 checks and fails none, no semver update required (2026-12-09 UTC).
   - 5c, no proposed break: met. [1212](../1212-jh7110-clock-and-reset-release-review.md) builds every ruled door, and its items P2-1, P2-2, P2-4 and P2-5 are additions that wait past 0.1.0 (a provisional ruling of the maintainer on 2026-12-08 UTC, accepted).

## What holds the publish

The first publish waits for milestone [1231](../1231-jh7110-clock-and-reset-carries-out-a-bring-up-plan.md#done-when): its done-when 4, a board run on a VisionFive 2, and its done-when 5, the names round of the bring-up walk's names.
