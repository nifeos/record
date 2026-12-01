# First publish

An appendix to [the milestone](../1060-extensible-host-controller-interface-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1060-extensible-host-controller-interface-outside-review.md) reads PARTIAL.
2. The names stand ratified: open. The doors [partsfoundry/extensible_host_controller_interface#29](https://github.com/partsfoundry/extensible_host_controller_interface/pull/29) built stay provisional until ruled, with the names they brought.
3. The crate stays standalone, or its combine question has settled: open. [1146](../1146-extensible-host-controller-interface-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In partsfoundry/extensible_host_controller_interface, the latest tag is `v0.1.0-pre.5`, at `218e5d99`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [45240666852](https://github.com/partsfoundry/extensible_host_controller_interface/actions/runs/45240666852), failed on template-release lag.
   - 3, a green dry run: met. Release run [46200677695](https://github.com/partsfoundry/extensible_host_controller_interface/actions/runs/46200677695) passed its gate and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-15`.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin `v0.1.0-pre.4` at `a10790e1`.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 against `v0.1.0-pre.5` at `main` `a5f741ca` passes 202 checks, no semver update required.
   - 5c, no proposed break: open. The open interface findings of [1146](../1146-extensible-host-controller-interface-release-review.md) propose breaks.
