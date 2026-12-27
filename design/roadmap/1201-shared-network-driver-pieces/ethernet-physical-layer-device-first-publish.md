---
crate: ethernet_physical_layer_device
repository: partsfoundry/ethernet_physical_layer_device
review: open
names: open
combine: met
soak: met
next: Close the open items of the outside review, run the names round, and ask for the publish go
hold_dependency: ethernet-link-state-first-publish.md
---
# First publish

An appendix to [the milestone](../1201-shared-network-driver-pieces.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. The outside review milestone, [1347](../1347-ethernet-physical-layer-device-outside-review.md), records the review of the crate at `2925135` and reads PARTIAL, with items 1 to 5 Open and item 6 for the release commit. Milestone 1201 (the shared network-driver pieces) built it, records the independent interface review as done, and reads PARTIAL.
2. The names stand ratified: open. Door G1 ruled the crate name on 2026-12-08 (UTC), as [the doors appendix](doors.md) records. The register names in [the names appendix](names.md) are the maintainer's provisional names, stated under 1201. The release review [1346](../1346-ethernet-physical-layer-device-release-review.md#names) recommends keeping the provisional register names and sends them to the names round.
3. The crate stays standalone, or its combine question has settled: met. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1346](../1346-ethernet-physical-layer-device-release-review.md). It reads BUILT, opens no one-way door, and recommends that the crate stays standalone. Its fallible bus trait with a clause 45 access window, its split between readable and writable registers, and its unknown speed and duplex separate it from the comparators. Its decode's isolation and register 15 checks, its 1000BASE-X-only rule and its one Kani proof over the OpenBSD-derived decode also separate it. partsfoundry/ethernet_physical_layer_device#26 builds P1-1 and P1-2, and P2-1 to P2-6 wait past 0.1.0.
4. The pre-release tag has soaked: met. Judged against `v0.1.0-pre.1`, at `d4d4e6e`. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [52162515873](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/52162515873) passed on `main` at `d4d4e6e` on 2026-12-27 (UTC); partsfoundry/ethernet_physical_layer_device#24 has closed.
   - 3, a green dry run: met. Release run [52163378336](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/52163378336) (`version=0.1.0-pre.1`, `dry-run=true`, `publish=false`) concluded `success`: its `gate` and `rehearse` jobs succeeded, it skipped its `tag` and `publish` jobs, and it made no tag. Tag-only run [52163596320](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/52163596320) concluded `success`: its `gate` and `tag` jobs succeeded, it skipped its `rehearse` and `publish` jobs, and `v0.1.0-pre.1` resolves to `d4d4e6e`.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-26`, with its report at `docs/stranger-test-runs/2026-12-26.md`.
   - 5b, the semver check against the tag: met. On `main` at `d4d4e6e`, `cargo semver-checks --baseline-rev v0.1.0-pre.1 --release-type minor` (cargo-semver-checks 0.52.0) exited 0: `208 checks: 208 pass, 71 skip`, and no check fails.
   - 5c, no proposed break: met. Checked on 2026-12-27 (UTC): no open issue, no BUGS entry and no unbuilt milestone proposes a break to the 0.1.0 interface. The release review [1346](../1346-ethernet-physical-layer-device-release-review.md) has no open finding that proposes a break; its P1 findings were two-way and partsfoundry/ethernet_physical_layer_device#26 built them, and its P2 additions may follow 0.1.0. The register names stay provisional under condition 2, and the review proposes no rename.

## What holds the publish

`ethernet_physical_layer_device` takes `ethernet_link_state` by release tag, which has no crates.io release, so it publishes after that crate does.
