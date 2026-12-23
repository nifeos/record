---
crate: jh7110_watchdog
repository: partsfoundry/jh7110_watchdog
review: met
names: met
combine: open
soak: open
next: Settle the combine review against arm-sp805, soak the next pre-release tag, then release 0.2.0 with the ruled renames
---
# First publish

An appendix to [the milestone](../1322-jh7110-watchdog-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source. 0.1.0 published before conditions 2 to 4 held, and no ruling waived them (ruled 2026-12-20 UTC, on [nifeos/record#722](https://github.com/nifeos/record/issues/722)), so this appendix judges each after the fact.

1. The outside review has closed: met. [The milestone](../1322-jh7110-watchdog-outside-review.md) reads PARTIAL only for item 6, which waits for the 1.0 release, and every item before 0.1.0 reads Done. [partsfoundry/jh7110_watchdog#7](https://github.com/partsfoundry/jh7110_watchdog/pull/7) closes items 1, 2, 4 and 7, and [partsfoundry/jh7110_watchdog#8](https://github.com/partsfoundry/jh7110_watchdog/pull/8) builds option A of item 3, ruled 2026-12-13 (UTC).
2. The names stand ratified: met, though not at the publish. The names rounds of 2026-12-15 and 2026-12-16 (UTC), which followed the publish, ruled every public name ([partsfoundry/jh7110_watchdog#17](https://github.com/partsfoundry/jh7110_watchdog/issues/17)). 0.1.0 carries the names as published, and [partsfoundry/jh7110_watchdog#18](https://github.com/partsfoundry/jh7110_watchdog/pull/18) lands the six ruled renames on `main`, and [partsfoundry/jh7110_watchdog#27](https://github.com/partsfoundry/jh7110_watchdog/issues/27) releases them in 0.2.0.
3. The crate stays standalone, or its combine question has settled: open. Milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) has yet to weigh the overlap with `arm-sp805` at the register level. The README comparison of [partsfoundry/jh7110_watchdog#13](https://github.com/partsfoundry/jh7110_watchdog/pull/13) finds no crate peer and does not weigh `arm-sp805`; that pull request's description compares `arm-sp805` 0.3.0 register by register, a start for the combine review. [partsfoundry/jh7110_watchdog#25](https://github.com/partsfoundry/jh7110_watchdog/issues/25) tracks it.
4. The pre-release tag has soaked: open. Judged after the fact against `v0.1.0-pre.1`, which a release run cut at `90a955a` on 2026-12-13 (UTC), two days before 0.1.0 published. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. [nifeos/nife#4791](https://github.com/nifeos/nife/pull/4791) pinned the tag, and nife's CI passed on its merge commit `nifeos/nife@4830ed3fdd`.
   - 2, the weekly workflow green: not met at the publish. No weekly run had run on `main` before it; the first started after it and failed ([partsfoundry/jh7110_watchdog#16](https://github.com/partsfoundry/jh7110_watchdog/issues/16)), and the next passed.
   - 3, a green dry run: not met as written. No dry run ran; the gate of the run that published passed on the release commit.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-12`.
   - 5a, nife pinned at the tag: met, at `v0.1.0-pre.1`'s commit.
   - 5b, the semver check against the tag: not met. [partsfoundry/jh7110_watchdog#8](https://github.com/partsfoundry/jh7110_watchdog/pull/8) changed the error `discover` returns after the tag, so 0.1.0 is not the interface that soaked.
   - 5c, no proposed break: met at the publish; the names round opened after it.

   [partsfoundry/jh7110_watchdog#26](https://github.com/partsfoundry/jh7110_watchdog/issues/26) holds the next release to all five against its own pre-release tag.

## Published

The crate is on crates.io at 0.1.0, published on 2026-12-15 (UTC) with the first-publish token, from
the version that
[partsfoundry/jh7110_watchdog#14](https://github.com/partsfoundry/jh7110_watchdog/pull/14) set.
`github:partsfoundry:crate-maintainers` is its owner beside calef. nife takes it from git: `kernel`,
its one consumer, pins a commit of `main` by `rev`, at version 0.2.0 with the six renames and
`device_tree_blob` 0.2.0, so `Cargo.lock` records that commit and no registry checksum
([nifeos/nife#5165](https://github.com/nifeos/nife/pull/5165)). The next release carries the six
renames, under the crate's semver rules. The two board runs that [the review
package](../../../notes/crate-reviews/jh7110-watchdog.md#outstanding) names, a reset into a boot
from a memory card and a pet while a first expiry is pending, have not run yet, and the milestone's
BUGS keeps them.
