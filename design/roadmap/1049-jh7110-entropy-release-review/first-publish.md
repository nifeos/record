# First publish

An appendix to [the milestone](../1049-jh7110-entropy-release-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1049-jh7110-entropy-release-review.md) reads PARTIAL.
2. The names stand ratified: met. The twelve public names added since the last ratification stand as built (ruled 2026-11-19 UTC, [1049](../1049-jh7110-entropy-release-review.md)).
3. The crate stays standalone, or its combine question has settled: open. [1150](../1150-jh7110-entropy-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In partsfoundry/jh7110_entropy, the latest tag is `v0.3.0-pre.2`, at `eac91efd`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [45240859756](https://github.com/partsfoundry/jh7110_entropy/actions/runs/45240859756), failed on template-release lag.
   - 3, a green dry run: met. Release run [45780405259](https://github.com/partsfoundry/jh7110_entropy/actions/runs/45780405259) passed its gate and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-10-31`.
   - 5a, nife pinned at the tag: met. The nifeos/nife manifests pin `v0.3.0-pre.2` at the tag commit `eac91efd`.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 against `v0.3.0-pre.2` at `main` `14b8aecf` passes 202 checks, no semver update required.
   - 5c, no proposed break: open. The open interface findings of [1150](../1150-jh7110-entropy-release-review.md) propose breaks.
