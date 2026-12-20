---
crate: jh7110_watchdog
repository: partsfoundry/jh7110_watchdog
review: met
names: met
combine: open
soak: open
next: None. The crate is on crates.io
---
# First publish

An appendix to [the milestone](../1322-jh7110-watchdog-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1322-jh7110-watchdog-outside-review.md) reads PARTIAL only for item 6, which waits for the 1.0 release, and every item before 0.1.0 reads Done. [partsfoundry/jh7110_watchdog#7](https://github.com/partsfoundry/jh7110_watchdog/pull/7) closes items 1, 2, 4 and 7, and [partsfoundry/jh7110_watchdog#8](https://github.com/partsfoundry/jh7110_watchdog/pull/8) builds option A of item 3, ruled 2026-12-13 (UTC).
2. The names stand ratified: met, though not at the publish. The names rounds of 2026-12-15 and 2026-12-16 (UTC), which followed the publish, ruled every public name ([partsfoundry/jh7110_watchdog#17](https://github.com/partsfoundry/jh7110_watchdog/issues/17)). 0.1.0 carries the names as published, and [partsfoundry/jh7110_watchdog#18](https://github.com/partsfoundry/jh7110_watchdog/pull/18) lands the six ruled renames on `main` for 0.2.0.
3. The crate stays standalone, or its combine question has settled: open. Milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) has yet to weigh the overlap with `arm-sp805` at the register level. The README comparison of [partsfoundry/jh7110_watchdog#13](https://github.com/partsfoundry/jh7110_watchdog/pull/13) finds no crate peer and does not weigh `arm-sp805`; that pull request's description compares `arm-sp805` 0.3.0 register by register, a start for the combine review.
4. The pre-release tag has soaked: open. A release run cut `v0.1.0-pre.1` at `90a955a` on 2026-12-13 (UTC), and nife pinned it (nifeos/nife@01267d72e3). 0.1.0 published on 2026-12-15 (UTC), two days later and before any weekly run on `main`. The first weekly run started after the publish and failed ([partsfoundry/jh7110_watchdog#16](https://github.com/partsfoundry/jh7110_watchdog/issues/16)), and the next passed. The record holds no judgment of the [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions) against the tag.

## Published

The crate is on crates.io at 0.1.0, published on 2026-12-15 (UTC) with the first-publish token,
from the version that [partsfoundry/jh7110_watchdog#14](https://github.com/partsfoundry/jh7110_watchdog/pull/14) set.
`github:partsfoundry:crate-maintainers` is its owner beside calef. nife consumes it by version:
`kernel`, its one consumer, states `jh7110_watchdog = "0.1.0"`, and `Cargo.lock` records the
registry checksum ([nifeos/nife#4949](https://github.com/nifeos/nife/pull/4949)). The record holds
no publish go for it. Names were open at the publish, and the rounds since have ratified them, and conditions 3 and 4 stay open as the publish found them. The two board runs
that [the review package](../../../notes/crate-reviews/jh7110-watchdog.md#outstanding) names, a
reset into a boot from a memory card and a pet while a first expiry is pending, have not run yet, and
the milestone's BUGS keeps them.
