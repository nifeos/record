---
crate: e1000e_ethernet
repository: partsfoundry/e1000e_ethernet
review: open
names: met
combine: open
soak: open
next: Measure the receive tail write of P2-4, settle the open findings of 1145, and get the rulings that 1186 and 1187 ask for before 0.1.0
hold_dependency: ../0200-address-kinds-are-types/first-publish.md
---
# First publish

An appendix to [the milestone](../1057-e1000e-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1057-e1000e-outside-review.md) reads PARTIAL.
2. The names stand ratified: met. The names round of 2026-11-30 and 2026-12-01 (UTC) ratified every public name, with eleven renames built in [partsfoundry/e1000e_ethernet#61](https://github.com/partsfoundry/e1000e_ethernet/pull/61), and the package takes the name `e1000e_ethernet` (decision 0333) in [partsfoundry/e1000e_ethernet#62](https://github.com/partsfoundry/e1000e_ethernet/pull/62).
3. The crate stays standalone, or its combine question has settled: open. [1145](../1145-e1000e-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open, on 5c. Judged against `v0.1.0-pre.9`, at `f33a364a`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [51486723463](https://github.com/partsfoundry/e1000e_ethernet/actions/runs/51486723463), passed at `8f51afdd`, a commit before the tag.
   - 3, a green dry run: met. Release run [51651352272](https://github.com/partsfoundry/e1000e_ethernet/actions/runs/51651352272), for `0.1.0-pre.9` at `f33a364a`, passed its gate and its rehearsal. Run [51651868264](https://github.com/partsfoundry/e1000e_ethernet/actions/runs/51651868264) made the tag there.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5a, nife pinned at the tag: met. [nifeos/nife#5258](https://github.com/nifeos/nife/pull/5258) (merge `c2964cc86c`) pins every nifeos/nife manifest at the tag commit `f33a364a`, and no `[patch]` names the crate.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.9 --release-type minor` passes 202 checks against `main` at `f33a364a`, the tag's own commit, and no check fails.
   - 5c, no proposed break: open. Two unbuilt milestones each ask for a one-way ruling on the interface before 0.1.0, and partsfoundry/e1000e_ethernet#108 tracks both. [1187](../1187-the-e1000e-carries-jumbo-frames.md) (the driver carries jumbo frames) asks how the buffer size, a public constant today, enters the interface. [1186](../1186-the-e1000e-offloads-checksums-and-segmentation.md) (checksum and segmentation offload) narrows what `can_transmit` promises. Nothing else proposes a break. P2-1 and P2-2 of [1145](../1145-e1000e-release-review.md) are additions, so they hold condition 3 and not this one, and partsfoundry/e1000e_ethernet#88 tracks them. The ring sizes stay fixed for 0.1 (P2-6 of [the milestone](../1057-e1000e-outside-review.md)). The breaks of [1201](../1201-shared-network-driver-pieces.md) (the shared network-driver pieces) are in the tag: the crate takes the link crate (partsfoundry/e1000e_ethernet#73) and the PHY crate (partsfoundry/e1000e_ethernet#107).

## What holds the publish

The crate takes three crates that have no crates.io release, and each one's appendix says what it waits for:

- `memory_address_kinds`: [its appendix](../0200-address-kinds-are-types/first-publish.md).
- `ethernet_link_state`: [its appendix](../1201-shared-network-driver-pieces/ethernet-link-state-first-publish.md).
- `ethernet_physical_layer_device`: [its appendix](../1201-shared-network-driver-pieces/ethernet-physical-layer-device-first-publish.md).
