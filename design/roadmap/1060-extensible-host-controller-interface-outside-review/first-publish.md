---
crate: extensible_host_controller_interface
repository: partsfoundry/extensible_host_controller_interface
review: open
names: met
combine: open
soak: met
next: The remaining hardware checks of milestone 1060
hold_bench: ../1060-extensible-host-controller-interface-outside-review.md#follow-on
---
# First publish

An appendix to [the milestone](../1060-extensible-host-controller-interface-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1060-extensible-host-controller-interface-outside-review.md) reads PARTIAL.
2. The names stand ratified: met. The architect ratified the names of [1146](../1146-extensible-host-controller-interface-release-review.md) on 2026-11-30 (UTC), as built, and [its appendix](../1146-extensible-host-controller-interface-release-review/ruled-doors-and-names.md#names) lists them. No open pull request brings a new name.
3. The crate stays standalone, or its combine question has settled: open. The architect ruled D1 to D11 of [1146](../1146-extensible-host-controller-interface-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), on 2026-12-01 (UTC), as built. The block reads PARTIAL: P2-4 and P2-6 wait on the doorbell and simulator decisions of 1129.
4. The pre-release tag has soaked: met. Judged against `v0.1.0-pre.7`, at `d58cca3`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Weekly run [47907195670](https://github.com/partsfoundry/extensible_host_controller_interface/actions/runs/47907195670) passed at `d58cca3`, the tag's commit (2026-12-07 UTC).
   - 3, a green dry run: met. Release run [47855360631](https://github.com/partsfoundry/extensible_host_controller_interface/actions/runs/47855360631) at `d58cca3` passed, and run [47855536940](https://github.com/partsfoundry/extensible_host_controller_interface/actions/runs/47855536940) made `v0.1.0-pre.7`.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-15`.
   - 5a, nife pinned at the tag: met. The nifeos/nife manifests pin the tag's commit, `d58cca3` ([nifeos/nife#4569](https://github.com/nifeos/nife/pull/4569)).
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.7 --release-type minor` passes 202 checks against `main` at `ab29a07`, and no check fails.
   - 5c, no proposed break: met. The crate builds every door of [1146](../1146-extensible-host-controller-interface-release-review.md) as ruled, and its two open findings, P2-4 and P2-6, propose additions.

## What holds the publish

The hardware checks of [the milestone](../1060-extensible-host-controller-interface-outside-review.md#follow-on), those not presented on 2026-12-02 (UTC). The crate publishes after `universal_serial_bus_host`, which no longer waits for it (ruled 2026-12-07 UTC).
