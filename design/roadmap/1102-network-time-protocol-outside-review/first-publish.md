---
crate: network_time_protocol
repository: partsfoundry/network_time_protocol
review: met
names: open
combine: open
soak: open
next: Build the release review's P0 and P1 findings, rule its one-way doors and names, cut the first pre-release tag and pin nife to it (partsfoundry/network_time_protocol#28), and settle the combine review (partsfoundry/network_time_protocol#29)
---
# First publish

An appendix to [the milestone](../1102-network-time-protocol-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1102-network-time-protocol-outside-review.md) reads BUILT.
2. The names stand ratified: open. The architect cleared the package and ratified the names on 2026-11-20 (UTC), as the rulings under Decisions recorded in [the milestone](../1102-network-time-protocol-outside-review.md#decisions-recorded) say. Rule 10 of §329 (one error convention for the library crates) reopens `Reject`, and 1345 recommends `RejectError`. The new error names `TimestampError`, its variants and the P0-1 accessors are provisional; D4 of [1345](../1345-network-time-protocol-release-review.md#one-way-doors) holds the names round.
3. The crate stays standalone, or its combine question has settled: open. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1345](../1345-network-time-protocol-release-review.md). The block reads PARTIAL with open P0 and P1 findings and unruled doors D1 and D4; it recommends that the crate stays standalone. Its `no_std`, dependency-free, allocation-free interface, refusal of out-of-window times and nine Kani harnesses separate it from the socket clients and the parsers.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0-pre.1`. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [51452183800](https://github.com/partsfoundry/network_time_protocol/actions/runs/51452183800) passed on `main` at `72c83e9` on 2026-12-23 (UTC), and [partsfoundry/network_time_protocol#3](https://github.com/partsfoundry/network_time_protocol/issues/3) has closed.
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. The open interface findings and D1 of [1345](../1345-network-time-protocol-release-review.md) propose breaks.
