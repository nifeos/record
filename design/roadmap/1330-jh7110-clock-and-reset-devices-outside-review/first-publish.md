---
crate: jh7110_clock_and_reset_devices
repository: partsfoundry/jh7110_clock_and_reset_devices
review: open
names: open
combine: open
soak: open
next: Close item 9, apply Decisions 1, 2 and 4 in the crate, then fix the release run and cut v0.1.0-pre.1
hold_bench: ../../../notes/crate-reviews/jh7110-clock-and-reset-devices.md#outstanding
---
# First publish

An appendix to [the milestone](../1330-jh7110-clock-and-reset-devices-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1330-jh7110-clock-and-reset-devices-outside-review.md) reads PARTIAL. Items 1 to 3 closed in [partsfoundry/jh7110_clock_and_reset_devices#32](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/32), [partsfoundry/jh7110_clock_and_reset_devices#34](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/34) and [partsfoundry/jh7110_clock_and_reset_devices#31](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/31); items 5, 7 and 8 closed in [partsfoundry/jh7110_clock_and_reset_devices#40](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/40); item 6 closed in [partsfoundry/jh7110_clock_and_reset_devices#41](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/41); item 9 remains open; and Decisions 1 to 4 carry rulings recorded in [Decisions](../1330-jh7110-clock-and-reset-devices-outside-review.md#decisions). Decision 1 carries option C, ruled 2026-12-23 (UTC), and [partsfoundry/jh7110_clock_and_reset_devices#42](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/42) builds it; [partsfoundry/jh7110_clock_and_reset_devices#45](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/45) builds Decision 3; Decisions 2 and 4 carry their rulings in that section, with crate changes in [partsfoundry/jh7110_clock_and_reset_devices#43](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/43) and [partsfoundry/jh7110_clock_and_reset_devices#44](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/44). The condition reads met once items 1 to 3, 5 to 7 and 9 have closed, Decisions 1 to 4 carry a ruling, and the crate carries what each ruling changes, even while item 8 stays open. [nifeos/record#727](https://github.com/nifeos/record/issues/727) tracks the review.
2. The names stand ratified: open. One module name has a standing ratification, Decision 2 of the outside review ratifies five more names, and the crate's other names are provisional ([the review package](../../../notes/crate-reviews/jh7110-clock-and-reset-devices.md#names)). [partsfoundry/jh7110_clock_and_reset_devices#26](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/26) tracks the round.
3. The crate stays standalone, or its combine question has settled: open. No release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) exists for the crate yet, and [partsfoundry/jh7110_clock_and_reset_devices#27](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/27) tracks one.
4. The pre-release tag has soaked: open. The crate has no tag yet. Its first release run stopped at the gate, and nife pins a commit that no tag names. [partsfoundry/jh7110_clock_and_reset_devices#24](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/24) tracks the first tag and nife's pin, after the outside review.

## What holds the publish

The bring-up of each device on a board that [the review package](../../../notes/crate-reviews/jh7110-clock-and-reset-devices.md#outstanding) names ([partsfoundry/jh7110_clock_and_reset_devices#25](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/25)), and [the tracking issue](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/28).
