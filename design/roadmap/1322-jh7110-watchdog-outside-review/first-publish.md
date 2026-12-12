---
crate: jh7110_watchdog
repository: partsfoundry/jh7110_watchdog
review: open
names: open
combine: open
soak: open
next: Close the P0 item of milestone 1322 before the first tag
hold_bench: ../../../notes/crate-reviews/jh7110-watchdog.md#outstanding
---
# First publish

An appendix to [the milestone](../1322-jh7110-watchdog-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1322-jh7110-watchdog-outside-review.md) reads PARTIAL.
2. The names stand ratified: open. The names of [the review package](../../../notes/crate-reviews/jh7110-watchdog.md) are provisional, and item 5 of the milestone waits for the names round at the first publish.
3. The crate stays standalone, or its combine question has settled: open. Milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) has yet to weigh the overlap with `arm-sp805` at the register level.
4. The pre-release tag has soaked: open. The crate has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: open. nife's `kernel` manifest still names the crate by path (read 2026-12-12 UTC at nifeos/nife main).
   - 2, the weekly workflow green: open. Not judged before a tag.
   - 3, a green dry run: open. No release run yet.
   - 4, the stranger test dated: open. `docs/stranger-test.md` reads `Last run: none`.
   - 5a, nife pinned at the tag: open. No tag to pin.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: open. The open decision of [the milestone](../1322-jh7110-watchdog-outside-review.md#open-decisions) proposes a new error type for `discover`.

## What holds the publish

The two board runs that [the review package](../../../notes/crate-reviews/jh7110-watchdog.md#outstanding) names: a reset into a boot from a memory card, and a pet while a first expiry is pending.
