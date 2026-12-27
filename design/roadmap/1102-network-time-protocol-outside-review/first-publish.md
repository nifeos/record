---
crate: network_time_protocol
repository: partsfoundry/network_time_protocol
review: met
names: met
combine: open
soak: open
next: Cut the first pre-release tag and pin nife to it (partsfoundry/network_time_protocol#28), and settle the combine review (partsfoundry/network_time_protocol#29)
---
# First publish

An appendix to [the milestone](../1102-network-time-protocol-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1102-network-time-protocol-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect cleared the package and ratified the names on 2026-11-20 (UTC), as the rulings under Decisions recorded in [the milestone](../1102-network-time-protocol-outside-review.md#decisions-recorded) say.
3. The crate stays standalone, or its combine question has settled: open. `network_time_protocol` lacks its release review under milestone 1129 (the combine review: each crate's interface against the best in its space); [the block](../1129-crate-interfaces-best-in-class.md) has no verdict for it. [partsfoundry/network_time_protocol#29](https://github.com/partsfoundry/network_time_protocol/issues/29) asks for the review.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0-pre.1`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. No manifest names the crate by path, and nife's CI passes.
   - 2, the weekly workflow green: met. Weekly run [51452183800](https://github.com/partsfoundry/network_time_protocol/actions/runs/51452183800) passed on `main` at `72c83e9` on 2026-12-23 (UTC), and [partsfoundry/network_time_protocol#3](https://github.com/partsfoundry/network_time_protocol/issues/3) has closed.
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5a, nife pinned at the tag: open. nife pins an untagged commit at version `0.1.0`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. No release review under milestone 1129 has read the interface of `network_time_protocol` yet.
