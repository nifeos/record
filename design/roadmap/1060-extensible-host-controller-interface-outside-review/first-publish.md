---
crate: extensible_host_controller_interface
repository: partsfoundry/extensible_host_controller_interface
review: open
names: met
combine: met
soak: open
next: Run the remaining hardware checks of milestone 1060, tag a later pre-release that carries the address types and the ruled names, and judge the soak at it
hold_bench: ../1060-extensible-host-controller-interface-outside-review.md#follow-on
hold_dependency: ../0200-address-kinds-are-types/first-publish.md
---
# First publish

An appendix to [the milestone](../1060-extensible-host-controller-interface-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1060-extensible-host-controller-interface-outside-review.md) reads PARTIAL.
2. The names stand ratified: met. The architect ratified the names of [1146](../1146-extensible-host-controller-interface-release-review.md) on 2026-11-30 (UTC), as built, and [its appendix](../1146-extensible-host-controller-interface-release-review/ruled-doors-and-names.md#names) lists them. The names round of partsfoundry/extensible_host_controller_interface#66 ruled the rest on 2026-12-17 (UTC), and partsfoundry/extensible_host_controller_interface#75 built its renames. The ruling of 2026-12-24 18:03 (UTC) on [partsfoundry/extensible_host_controller_interface#80](https://github.com/partsfoundry/extensible_host_controller_interface/issues/80) settled the names of the device addresses, and [partsfoundry/extensible_host_controller_interface#81](https://github.com/partsfoundry/extensible_host_controller_interface/pull/81) built them. No open pull request brings a new name.
3. The crate stays standalone, or its combine question has settled: met. The architect ruled D1 to D11 of [1146](../1146-extensible-host-controller-interface-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), on 2026-12-01 (UTC), as built. The block reads BUILT, and P2-4 and P2-6 wait past 0.1.0 as additions (ruled 2026-12-20 UTC).
4. The pre-release tag has soaked: open on 5a and 5b. Soak conditions 2 and 3 rest on `v0.1.0-pre.7`, at `d58cca3`, and 5a and 5b on the newest tag, `v0.1.0-pre.9` at `a7f6534`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Weekly run [47907195670](https://github.com/partsfoundry/extensible_host_controller_interface/actions/runs/47907195670) passed at `d58cca3`, the tag's commit (2026-12-07 UTC).
   - 3, a green dry run: met. Release run [47855360631](https://github.com/partsfoundry/extensible_host_controller_interface/actions/runs/47855360631) at `d58cca3` passed, and run [47855536940](https://github.com/partsfoundry/extensible_host_controller_interface/actions/runs/47855536940) made `v0.1.0-pre.7`.
   - 4, the stranger test dated: met. `docs/stranger-test.md` on `main` reads `Last run: 2026-12-15`.
   - 5a, nife pinned at the tag: open. nife pins `2ae91133` (`0.1.0-pre.10`) in every manifest that names the crate ([nifeos/nife#5276](https://github.com/nifeos/nife/pull/5276)), and no `[patch]` names the crate. That revision is not a tag's commit; the newest tag is `v0.1.0-pre.9` at `a7f6534`.
   - 5b, the semver check against the tag: open. `cargo semver-checks --baseline-rev v0.1.0-pre.9 --release-type minor` fails 2 of 202 checks against `main` at `2ae91133`, on the public names that [partsfoundry/extensible_host_controller_interface#81](https://github.com/partsfoundry/extensible_host_controller_interface/pull/81) changed after the tag. [partsfoundry/extensible_host_controller_interface#69](https://github.com/partsfoundry/extensible_host_controller_interface/issues/69) asks for a later tag that carries them.
   - 5c, no proposed break: met. The crate builds every door of [1146](../1146-extensible-host-controller-interface-release-review.md) as ruled, and its last two findings, P2-4 and P2-6, wait past 0.1.0 as additions (ruled 2026-12-20 UTC). No open issue of the crate proposes a break. Milestone 200 (a virtual address and a physical address stop being the same type) landed its types for this crate in `v0.1.0-pre.9`. [partsfoundry/extensible_host_controller_interface#79](https://github.com/partsfoundry/extensible_host_controller_interface/pull/79) gives the crate's queue, ring and data addresses the type `VirtualDeviceAddress`. The 2026-12-24 (UTC) names ruling settled the new names of [decision 5](../0200-address-kinds-are-types.md#decisions), built in [partsfoundry/extensible_host_controller_interface#81](https://github.com/partsfoundry/extensible_host_controller_interface/pull/81), which nife pins at `2ae91133`.

## What holds the publish

The hardware checks of [the milestone](../1060-extensible-host-controller-interface-outside-review.md#follow-on), those not presented on 2026-12-02 (UTC). The soak holds it too, open on 5a and 5b (condition 4). The first release of `memory_address_kinds` comes before this one. [Its appendix](../0200-address-kinds-are-types/first-publish.md) lists what it waits for. `universal_serial_bus_host` published without waiting for this crate (ruled 2026-12-07 UTC).
