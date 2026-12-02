# First publish

An appendix to [the milestone](../1057-e1000e-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1057-e1000e-outside-review.md) reads PARTIAL.
2. The names stand ratified: met. The names round of 2026-11-30 and 2026-12-01 (UTC) ratified every public name, with eleven renames built in [partsfoundry/e1000e_ethernet#61](https://github.com/partsfoundry/e1000e_ethernet/pull/61), and the package takes the name `e1000e_ethernet` (decision 0333) in [partsfoundry/e1000e_ethernet#62](https://github.com/partsfoundry/e1000e_ethernet/pull/62).
3. The crate stays standalone, or its combine question has settled: open. [1145](../1145-e1000e-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In partsfoundry/e1000e_ethernet, the latest tag is `v0.1.0-pre.5`, at `db87eeca`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [46497105031](https://github.com/partsfoundry/e1000e_ethernet/actions/runs/46497105031), failed: Miri reported the region three tests leak on purpose. [partsfoundry/e1000e_ethernet#64](https://github.com/partsfoundry/e1000e_ethernet/pull/64) marks those tests ignored under Miri.
   - 3, a green dry run: open. Release run [46787451836](https://github.com/partsfoundry/e1000e_ethernet/actions/runs/46787451836), for `0.1.0-pre.6` at `59e9d4ca`, passed its gate, and its rehearsal failed: `cargo package` needs the dependency `memory_address_kinds` on crates.io, and that crate has no release.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-11`.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests name version `0.1.0-pre.5` but pin `rev` `adf0ede5a889`, not the tag commit.
   - 5b, the semver check against the tag: open. The names round broke the interface after `v0.1.0-pre.5`, so the next tag is `v0.1.0-pre.6`, prepared in [partsfoundry/e1000e_ethernet#64](https://github.com/partsfoundry/e1000e_ethernet/pull/64).
   - 5c, no proposed break: open. The open interface findings of [1145](../1145-e1000e-release-review.md) propose breaks.
