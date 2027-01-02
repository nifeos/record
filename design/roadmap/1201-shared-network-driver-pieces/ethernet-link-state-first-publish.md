---
crate: ethernet_link_state
repository: partsfoundry/ethernet_link_state
review: met
names: met
combine: met
soak: met
next: Ask for the publish go
---
# First publish

An appendix to [the milestone](../1201-shared-network-driver-pieces.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. The outside review milestone, [1337](../1337-ethernet-link-state-outside-review.md), records the review of the crate at `9b994ac` and reads BUILT, with items 1 to 5 Done in [partsfoundry/ethernet_link_state#34](https://github.com/partsfoundry/ethernet_link_state/pull/34), [partsfoundry/ethernet_link_state#35](https://github.com/partsfoundry/ethernet_link_state/pull/35), [partsfoundry/ethernet_link_state#36](https://github.com/partsfoundry/ethernet_link_state/pull/36), [partsfoundry/ethernet_link_state#37](https://github.com/partsfoundry/ethernet_link_state/pull/37) and [partsfoundry/ethernet_link_state#38](https://github.com/partsfoundry/ethernet_link_state/pull/38), and item 6 At the release. Milestone 1201 (the shared network-driver pieces) built the crate, records its independent interface review as done, and reads PARTIAL.
2. The names stand ratified: met. Doors G1 and G2 ruled the crate's names and the link crate's names on 2026-12-08 (UTC), as [the doors appendix](doors.md) records, and [the names appendix](names.md) lists them. `Link`, `Up`, `MegabitsPerSecond` and `Duplex` carry their ruled variants and methods, and no open pull request brings a new name.
3. The crate stays standalone, or its combine question has settled: met. [Door R](doors.md) (ruled A, 2026-12-08 UTC) kept the link crate and the PHY crate as two crates in two repositories. It names `ieee802_3_miim` only as prior art and did not compare the link crate with the crates.io comparators, so it does not settle the combine question. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1344](../1344-ethernet-link-state-release-review.md). It reads BUILT, opens no one-way door, and recommends that the crate stays standalone. Its report alone, `no_std` with no dependency, any-rate speed, unknown speed and duplex as `None`, private `Up` fields, and two Kani harnesses separate it from the `embassy-net-driver`, `xarxa-driver`, `ieee802_3_miim` and `eth-mdio-phy` comparators. partsfoundry/ethernet_link_state#41 builds P1-1 and P1-2, and P2-1 to P2-4 wait past 0.1.0.
4. The pre-release tag has soaked: met. Judged against `v0.1.0-pre.1`, at `d608c86`. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [51016465997](https://github.com/partsfoundry/ethernet_link_state/actions/runs/51016465997) passed on `main` at `9b994ac` on 2026-12-22 (UTC).
   - 3, a green dry run: met. Release run [48275025356](https://github.com/partsfoundry/ethernet_link_state/actions/runs/48275025356) passed its gate and rehearsal at the tag commit, with the tag job skipped, and release run [48275254311](https://github.com/partsfoundry/ethernet_link_state/actions/runs/48275254311) then made the tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` records `Last run: 2026-12-09`, with that run's record beside it, and [partsfoundry/ethernet_link_state#3](https://github.com/partsfoundry/ethernet_link_state/issues/3) carries the fixes to its findings.
   - 5b, the semver check against the tag: met. `cargo-semver-checks` 0.52.0 with `--baseline-rev v0.1.0-pre.1 --release-type minor` passes 208 checks and skips 71, run on 2026-12-27 (UTC) on `main` at `af1b093`.
   - 5c, no proposed break: met. Read on 2026-12-27 (UTC): no open issue, BUGS entry or unbuilt milestone proposes a break to the 0.1.0 interface. The open issues ask for this review and its record updates, and the cleanup line moves a workflow pin. The release review [1344](../1344-ethernet-link-state-release-review.md) has no open finding that proposes a break; its P1 findings were two-way and partsfoundry/ethernet_link_state#41 built them, and its P2 additions may follow 0.1.0.
