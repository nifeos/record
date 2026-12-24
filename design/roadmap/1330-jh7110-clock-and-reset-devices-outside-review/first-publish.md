---
crate: jh7110_clock_and_reset_devices
repository: partsfoundry/jh7110_clock_and_reset_devices
review: met
names: open
combine: open
soak: open
next: Land the fold (partsfoundry/jh7110_clock_and_reset#69), then settle the open findings of 1334 and the combined crate's names round
hold_bench: ../../../notes/crate-reviews/jh7110-clock-and-reset-devices.md#outstanding
hold_ruling: ../1334-jh7110-clock-and-reset-devices-release-review.md#one-way-doors
---
# First publish

An appendix to [the milestone](../1330-jh7110-clock-and-reset-devices-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1330-jh7110-clock-and-reset-devices-outside-review.md) reads BUILT. Items 1 to 3 closed in [partsfoundry/jh7110_clock_and_reset_devices#32](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/32), [partsfoundry/jh7110_clock_and_reset_devices#34](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/34) and [partsfoundry/jh7110_clock_and_reset_devices#31](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/31). Items 5, 7 and 8 closed in [partsfoundry/jh7110_clock_and_reset_devices#40](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/40), and item 6 closed in [partsfoundry/jh7110_clock_and_reset_devices#41](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/41). Item 9 closed in [partsfoundry/jh7110_clock_and_reset_devices#47](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/47), and item 4 stands at the release. Decisions 1 to 4 carry rulings in [Decisions](../1330-jh7110-clock-and-reset-devices-outside-review.md#decisions), and the crate carries them in [partsfoundry/jh7110_clock_and_reset_devices#45](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/45), [partsfoundry/jh7110_clock_and_reset_devices#46](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/46), [partsfoundry/jh7110_clock_and_reset_devices#47](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/47) and [partsfoundry/jh7110_clock_and_reset_devices#48](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/48). [nifeos/record#727](https://github.com/nifeos/record/issues/727) tracks the review.
2. The names stand ratified: open. Two module names stand ratified by the standing rule of 2026-11-20 (UTC), and Decision 2 of the outside review ratifies five more names. The crate's other names, including `Error`, `BringUpError` and the `Rate` accessors, are provisional ([the review package](../../../notes/crate-reviews/jh7110-clock-and-reset-devices.md#names)). [partsfoundry/jh7110_clock_and_reset#71](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/71) tracks the combined crate's names round.
3. The crate stays standalone, or its combine question has settled: open. The crate folds into `jh7110_clock_and_reset` (ruled 2026-12-24 UTC), so it does not publish on its own. [1334](../1334-jh7110-clock-and-reset-devices-release-review.md), its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space), records the ruling and reads PARTIAL. The condition holds when 1334 reads BUILT with its doors ruled.
4. The pre-release tag has soaked: open. The crate has no tag yet. Its first release run stopped at the gate, and nife pins a commit that no tag names. [partsfoundry/jh7110_clock_and_reset_devices#24](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/24) tracks the first tag and nife's pin, after the outside review.

## What holds the publish

The crate does not publish on its own: it folds into `jh7110_clock_and_reset` (ruled 2026-12-24
UTC), recorded in [1334](../1334-jh7110-clock-and-reset-devices-release-review.md#one-way-doors).
The bring-up of each device on a board that [the review package](../../../notes/crate-reviews/jh7110-clock-and-reset-devices.md#outstanding) names ([partsfoundry/jh7110_clock_and_reset_devices#25](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/25)), and [the tracking issue](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/28).
