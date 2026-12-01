# First publish

An appendix to [the milestone](../1060-extensible-host-controller-interface-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1060-extensible-host-controller-interface-outside-review.md) reads PARTIAL.
2. The names stand ratified: met. The architect ratified the names of [1146](../1146-extensible-host-controller-interface-release-review.md) on 2026-11-30 (UTC), as built, and [its appendix](../1146-extensible-host-controller-interface-release-review/ruled-doors-and-names.md#names) lists them. No open pull request brings a new name.
3. The crate stays standalone, or its combine question has settled: open. The architect ruled D1 to D11 of [1146](../1146-extensible-host-controller-interface-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), on 2026-12-01 (UTC), as built. The block reads PARTIAL: P2-4 and P2-6 wait on the doorbell and simulator decisions of 1129.
4. The pre-release tag has soaked: open. In partsfoundry/extensible_host_controller_interface, the latest tag is `v0.1.0-pre.5`, at `218e5d99`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [46497455722](https://github.com/partsfoundry/extensible_host_controller_interface/actions/runs/46497455722), passed.
   - 3, a green dry run: met. Release run [46754920868](https://github.com/partsfoundry/extensible_host_controller_interface/actions/runs/46754920868), a dry run of `0.1.0-pre.6` at `main` `7a5724b3`, passed its gate and its rehearsal and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-15`.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin `v0.1.0-pre.4` at `a10790e1`.
   - 5b, the semver check against the tag: open. `main` breaks `v0.1.0-pre.5` by the doors of 1146, so the check waits on the next tag, `v0.1.0-pre.6`.
   - 5c, no proposed break: met. The crate builds every door of [1146](../1146-extensible-host-controller-interface-release-review.md) as ruled, and its two open findings, P2-4 and P2-6, propose additions.
