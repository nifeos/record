---
crate: ethernet_link_state
repository: partsfoundry/ethernet_link_state
review: open
names: met
combine: open
soak: open
next: Close the open findings of the outside review, settle the combine review, and ask for the publish go
---
# First publish

An appendix to [the milestone](../1201-shared-network-driver-pieces.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. The outside review milestone, [1337](../1337-ethernet-link-state-outside-review.md), records the review of the crate at `9b994ac` and reads PARTIAL, with items 1 to 5 Open and item 6 for the release commit. Milestone 1201 (the shared network-driver pieces) built the crate, records its independent interface review as done, and reads PARTIAL.
2. The names stand ratified: met. Doors G1 and G2 ruled the crate's names and the link crate's names on 2026-12-08 (UTC), as [the doors appendix](doors.md) records, and [the names appendix](names.md) lists them. `Link`, `Up`, `MegabitsPerSecond` and `Duplex` carry their ruled variants and methods, and no open pull request brings a new name.
3. The crate stays standalone, or its combine question has settled: open. `ethernet_link_state` has no release review under milestone 1129 (the combine review: each crate's interface against the best in its space), and [the block](../1129-crate-interfaces-best-in-class.md) holds no verdict for its interface yet.
4. The pre-release tag has soaked: open, on 5a and 5c. Judged against `v0.1.0-pre.1`, at `d608c86`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records for every partsfoundry crate.
   - 2, the weekly workflow green: met. Weekly run [51016465997](https://github.com/partsfoundry/ethernet_link_state/actions/runs/51016465997) passed on `main` at `9b994ac` on 2026-12-22 (UTC).
   - 3, a green dry run: met. Release run [48275025356](https://github.com/partsfoundry/ethernet_link_state/actions/runs/48275025356) passed its gate and rehearsal at the tag commit, with the tag job skipped, and release run [48275254311](https://github.com/partsfoundry/ethernet_link_state/actions/runs/48275254311) then made the tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` records `Last run: 2026-12-09`, with that run's record beside it, and [partsfoundry/ethernet_link_state#3](https://github.com/partsfoundry/ethernet_link_state/issues/3) carries the fixes to its findings.
   - 5a, nife pinned at the tag: open. Every manifest in nife that names the crate pins it by `rev` at `d608c86cd4e8`, version `0.1.0-pre.1`, and no `[patch]` names it. Those pins are a `rev`, and [the condition](../../../notes/crate-move.md#the-soaks-five-end-conditions) asks for the release tag. The crate [may stay on its `rev`](https://github.com/nifeos/record/pull/901#issuecomment-8080928267) until nifeos/nife#5402 moves it.
   - 5b, the semver check against the tag: met. `cargo-semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.1 --release-type minor` passes 202 checks and skips 58, run on 2026-12-23 (UTC), and the public source is identical from the tag to `main`.
   - 5c, no proposed break: open. No release review under milestone 1129 has read the interface of `ethernet_link_state` yet, so nothing clears this last condition.
