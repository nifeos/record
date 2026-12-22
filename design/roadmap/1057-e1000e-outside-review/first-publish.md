---
crate: e1000e_ethernet
repository: partsfoundry/e1000e_ethernet
review: open
names: met
combine: open
soak: open
next: Measure the receive tail write of P2-4, settle the open findings of 1145, and land the move onto the PHY crate
hold_dependency: ../0200-address-kinds-are-types/first-publish.md
---
# First publish

An appendix to [the milestone](../1057-e1000e-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1057-e1000e-outside-review.md) reads PARTIAL.
2. The names stand ratified: met. The names round of 2026-11-30 and 2026-12-01 (UTC) ratified every public name, with eleven renames built in [partsfoundry/e1000e_ethernet#61](https://github.com/partsfoundry/e1000e_ethernet/pull/61), and the package takes the name `e1000e_ethernet` (decision 0333) in [partsfoundry/e1000e_ethernet#62](https://github.com/partsfoundry/e1000e_ethernet/pull/62).
3. The crate stays standalone, or its combine question has settled: open. [1145](../1145-e1000e-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open, on 5c. Judged against `v0.1.0-pre.7`, at `485b65f0`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [46987661062](https://github.com/partsfoundry/e1000e_ethernet/actions/runs/46987661062), passed at `0b271115`, a commit before the tag.
   - 3, a green dry run: met. Release run [47194975871](https://github.com/partsfoundry/e1000e_ethernet/actions/runs/47194975871), for `0.1.0-pre.7` at `485b65f0`, passed its gate and its rehearsal. Run [47195219237](https://github.com/partsfoundry/e1000e_ethernet/actions/runs/47195219237) made the tag there.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-11`.
   - 5a, nife pinned at the tag: met. [nifeos/nife#4497](https://github.com/nifeos/nife/pull/4497) (merge `25d8c19745`) pins every nifeos/nife manifest at the tag commit `485b65f0`, and no `[patch]` names the crate.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.7 --release-type minor` passes 202 checks against `main` at `485b65f`, the tag's own commit, and no check fails. The move onto the link crate landed after that commit and breaks the interface, so partsfoundry/e1000e_ethernet#89 judges the soak again at a new tag.
   - 5c, no proposed break: open. [1201](../1201-shared-network-driver-pieces.md) (the shared network-driver pieces) moves the crate onto shared crates. Rulings settle its doors: `LinkReport` becomes `{ NotChecked, Checked(Link) }` over the shared link crate, `partsfoundry/ethernet_link_state`, and `LinkSpeed` leaves the interface. The move onto the link crate landed on 2026-12-09 (UTC) in partsfoundry/e1000e_ethernet#73. The PHY crate of 1201 is partsfoundry/ethernet_physical_layer_device, whose crate is partsfoundry/ethernet_physical_layer_device#2 and whose move is partsfoundry/e1000e_ethernet#95. The open interface findings of [1145](../1145-e1000e-release-review.md) propose breaks.

## What holds the publish

The crate takes `memory_address_kinds`, which has no crates.io release; [its appendix](../0200-address-kinds-are-types/first-publish.md) says what it waits for.
