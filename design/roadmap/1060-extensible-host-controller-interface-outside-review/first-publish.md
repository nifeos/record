---
crate: extensible_host_controller_interface
repository: partsfoundry/extensible_host_controller_interface
review: open
names: met
combine: met
soak: open
next: Run the remaining hardware checks of milestone 1060 and take the address types of nifeos/nife#5110, then the names round, and judge the soak at a later tag
hold_bench: ../1060-extensible-host-controller-interface-outside-review.md#follow-on
---
# First publish

An appendix to [the milestone](../1060-extensible-host-controller-interface-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1060-extensible-host-controller-interface-outside-review.md) reads PARTIAL.
2. The names stand ratified: met. The architect ratified the names of [1146](../1146-extensible-host-controller-interface-release-review.md) on 2026-11-30 (UTC), as built, and [its appendix](../1146-extensible-host-controller-interface-release-review/ruled-doors-and-names.md#names) lists them. The names round of partsfoundry/extensible_host_controller_interface#66 ruled the rest on 2026-12-17 (UTC), and partsfoundry/extensible_host_controller_interface#75 built its renames. No open pull request brings a new name.
3. The crate stays standalone, or its combine question has settled: met. The architect ruled D1 to D11 of [1146](../1146-extensible-host-controller-interface-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), on 2026-12-01 (UTC), as built. The block reads BUILT, and P2-4 and P2-6 wait past 0.1.0 as additions (ruled 2026-12-20 UTC).
4. The pre-release tag has soaked: open on 5b and 5c. Soak conditions 2 and 3 rest on `v0.1.0-pre.7`, at `d58cca3`, and 5a and 5b on `v0.1.0-pre.8` (`9a5245d`). The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Weekly run [47907195670](https://github.com/partsfoundry/extensible_host_controller_interface/actions/runs/47907195670) passed at `d58cca3`, the tag's commit (2026-12-07 UTC).
   - 3, a green dry run: met. Release run [47855360631](https://github.com/partsfoundry/extensible_host_controller_interface/actions/runs/47855360631) at `d58cca3` passed, and run [47855536940](https://github.com/partsfoundry/extensible_host_controller_interface/actions/runs/47855536940) made `v0.1.0-pre.7`.
   - 4, the stranger test dated: met. `docs/stranger-test.md` on `main` reads `Last run: 2026-12-15`.
   - 5a, nife pinned at the tag: met. nife pins `9a5245d`, the commit of `v0.1.0-pre.8`, and no `[patch]` names the crate.
   - 5b, the semver check against the tag: open. `cargo semver-checks --baseline-rev v0.1.0-pre.8 --release-type minor` fails 4 of 202 checks against `main` at `b9f06fc`, on the public names that the 2026-12-17 (UTC) names ruling changed after the tag. partsfoundry/extensible_host_controller_interface#69 asks for a later tag that carries them.
   - 5c, no proposed break: open. The crate builds every door of [1146](../1146-extensible-host-controller-interface-release-review.md) as ruled, and its last two findings, P2-4 and P2-6, wait past 0.1.0 as additions (ruled 2026-12-20 UTC). No open issue of the crate proposes a break. Milestone 200 (a virtual address and a physical address stop being the same type), not started, proposes a break: [its decision 5](../0200-address-kinds-are-types.md#decisions) gives the crate's queue, ring and data addresses the type `VirtualDeviceAddress` and changes their `physical_address` names. The exact new names go to a names round. The soak needs a new judgment on a later tag that carries the new types and names.

## What holds the publish

The hardware checks of [the milestone](../1060-extensible-host-controller-interface-outside-review.md#follow-on), those not presented on 2026-12-02 (UTC). The soak holds it too, open on 5b and 5c (condition 4). `universal_serial_bus_host` published without waiting for this crate (ruled 2026-12-07 UTC).
