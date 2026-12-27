---
crate: ethernet_link_state
repository: partsfoundry/ethernet_link_state
review: met
names: met
combine: open
soak: open
next: Settle the combine review and ask for the publish go
---
# First publish

An appendix to [the milestone](../1201-shared-network-driver-pieces.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. The outside review milestone, [1337](../1337-ethernet-link-state-outside-review.md), records the review of the crate at `9b994ac` and reads BUILT, with items 1 to 5 Done in [partsfoundry/ethernet_link_state#34](https://github.com/partsfoundry/ethernet_link_state/pull/34), [partsfoundry/ethernet_link_state#35](https://github.com/partsfoundry/ethernet_link_state/pull/35), [partsfoundry/ethernet_link_state#36](https://github.com/partsfoundry/ethernet_link_state/pull/36), [partsfoundry/ethernet_link_state#37](https://github.com/partsfoundry/ethernet_link_state/pull/37) and [partsfoundry/ethernet_link_state#38](https://github.com/partsfoundry/ethernet_link_state/pull/38), and item 6 At the release. Milestone 1201 (the shared network-driver pieces) built the crate, records its independent interface review as done, and reads PARTIAL.
2. The names stand ratified: met. Doors G1 and G2 ruled the crate's names and the link crate's names on 2026-12-08 (UTC), as [the doors appendix](doors.md) records, and [the names appendix](names.md) lists them. `Link`, `Up`, `MegabitsPerSecond` and `Duplex` carry their ruled variants and methods, and no open pull request brings a new name.
3. The crate stays standalone, or its combine question has settled: open. `ethernet_link_state` has no release review under milestone 1129 (the combine review: each crate's interface against the best in its space), and [the block](../1129-crate-interfaces-best-in-class.md) holds no verdict for its interface yet.
4. The pre-release tag has soaked: open, on 5c. Judged against `v0.1.0-pre.1`, at `d608c86`. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [51016465997](https://github.com/partsfoundry/ethernet_link_state/actions/runs/51016465997) passed on `main` at `9b994ac` on 2026-12-22 (UTC).
   - 3, a green dry run: met. Release run [48275025356](https://github.com/partsfoundry/ethernet_link_state/actions/runs/48275025356) passed its gate and rehearsal at the tag commit, with the tag job skipped, and release run [48275254311](https://github.com/partsfoundry/ethernet_link_state/actions/runs/48275254311) then made the tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` records `Last run: 2026-12-09`, with that run's record beside it, and [partsfoundry/ethernet_link_state#3](https://github.com/partsfoundry/ethernet_link_state/issues/3) carries the fixes to its findings.
   - 5b, the semver check against the tag: met. `cargo-semver-checks` 0.52.0 with `--baseline-rev v0.1.0-pre.1 --release-type minor` passes 208 checks and skips 71, run on 2026-12-27 (UTC) on `main` at `af1b093`.
   - 5c, no proposed break: open. No release review under milestone 1129 has read the interface of `ethernet_link_state` yet, so nothing clears this last condition.
