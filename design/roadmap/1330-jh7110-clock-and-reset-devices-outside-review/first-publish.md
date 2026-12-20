---
crate: jh7110_clock_and_reset_devices
repository: partsfoundry/jh7110_clock_and_reset_devices
review: open
names: open
combine: open
soak: open
next: Run the outside review of milestone 1330, then fix the release run and cut v0.1.0-pre.1
hold_bench: ../../../notes/crate-reviews/jh7110-clock-and-reset-devices.md#outstanding
---
# First publish

An appendix to [the milestone](../1330-jh7110-clock-and-reset-devices-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1330-jh7110-clock-and-reset-devices-outside-review.md) reads NOT-STARTED; it holds the brief, and [nifeos/record#727](https://github.com/nifeos/record/issues/727) tracks the review.
2. The names stand ratified: open. One module name is ratified as a standing name, and the other 21 public names are provisional ([the review package](../../../notes/crate-reviews/jh7110-clock-and-reset-devices.md#names)). [partsfoundry/jh7110_clock_and_reset_devices#26](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/26) tracks the round.
3. The crate stays standalone, or its combine question has settled: open. No release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) exists for the crate yet, and [partsfoundry/jh7110_clock_and_reset_devices#27](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/27) tracks one.
4. The pre-release tag has soaked: open. The crate has no tag yet. Its first release run stopped at the gate, and nife pins a commit that no tag names. [partsfoundry/jh7110_clock_and_reset_devices#24](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/24) tracks the first tag and nife's pin, after the outside review.

## What holds the publish

The bring-up of each device on a board that [the review package](../../../notes/crate-reviews/jh7110-clock-and-reset-devices.md#outstanding) names ([partsfoundry/jh7110_clock_and_reset_devices#25](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/25)), and [the tracking issue](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/28).
