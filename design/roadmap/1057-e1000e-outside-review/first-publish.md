---
crate: e1000e_ethernet
repository: partsfoundry/e1000e_ethernet
review: open
names: met
combine: open
soak: open
next: Measure the receive tail write of P2-4 and settle the open findings of 1145
hold_dependency: ../0200-address-kinds-are-types/first-publish.md
---
# First publish

An appendix to [the milestone](../1057-e1000e-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1057-e1000e-outside-review.md) reads PARTIAL.
2. The names stand ratified: met. The names round of 2026-11-30 and 2026-12-01 (UTC) ratified every public name, with eleven renames built in [partsfoundry/e1000e_ethernet#61](https://github.com/partsfoundry/e1000e_ethernet/pull/61), and the package takes the name `e1000e_ethernet` (decision 0333) in [partsfoundry/e1000e_ethernet#62](https://github.com/partsfoundry/e1000e_ethernet/pull/62).
3. The crate stays standalone, or its combine question has settled: open. [1145](../1145-e1000e-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open, on 5a. Judged against `v0.1.0-pre.9`, at `f33a364a`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [51486723463](https://github.com/partsfoundry/e1000e_ethernet/actions/runs/51486723463), passed at `8f51afdd`, a commit before the tag.
   - 3, a green dry run: met. Release run [51651352272](https://github.com/partsfoundry/e1000e_ethernet/actions/runs/51651352272), for `0.1.0-pre.9` at `f33a364a`, passed its gate and its rehearsal. Run [51651868264](https://github.com/partsfoundry/e1000e_ethernet/actions/runs/51651868264) made the tag there.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-23`.
   - 5a, nife pinned at the tag: open. Every manifest in nife that names the crate pins it by `rev` at `f33a364ab1fd`, version `0.1.0-pre.9`, and no `[patch]` names it. Those pins are a `rev`, and [the condition](../../../notes/crate-move.md#the-soaks-five-end-conditions) asks for the release tag.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.9 --release-type minor` passes 202 checks against `main` at `6cd5d2d2`, and no check fails.
   - 5c, no proposed break: met. Release 0.1.0 keeps its fixed 2048-byte buffers (ruled 2026-12-24 UTC on partsfoundry/e1000e_ethernet#108). [partsfoundry/e1000e_ethernet#109](https://github.com/partsfoundry/e1000e_ethernet/pull/109) (merge `6cd5d2d2`) words the buffer and layout constants for standard frames, and `can_transmit` for one frame of `transmit`, so larger frames and offloads can come later as additions. Nothing else proposes a break. P2-1 and P2-2 of [1145](../1145-e1000e-release-review.md) are additions, so they hold condition 3 and not this one, and partsfoundry/e1000e_ethernet#88 tracks them. The ring sizes stay fixed for 0.1 (P2-6 of [the milestone](../1057-e1000e-outside-review.md)). The breaks of [1201](../1201-shared-network-driver-pieces.md) (the shared network-driver pieces) are in the tag: the crate takes the link crate (partsfoundry/e1000e_ethernet#73) and the PHY crate (partsfoundry/e1000e_ethernet#107).

## What holds the publish

The crate takes three crates that have no crates.io release, and each one's appendix says what it waits for:

- `memory_address_kinds`: [its appendix](../0200-address-kinds-are-types/first-publish.md).
- `ethernet_link_state`: [its appendix](../1201-shared-network-driver-pieces/ethernet-link-state-first-publish.md).
- `ethernet_physical_layer_device`: [its appendix](../1201-shared-network-driver-pieces/ethernet-physical-layer-device-first-publish.md).
