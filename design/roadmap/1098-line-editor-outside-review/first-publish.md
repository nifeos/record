# First publish

An appendix to [the milestone](../1098-line-editor-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1098-line-editor-outside-review.md) reads BUILT.
2. The names stand ratified: open. The doors [partsfoundry/line_editor#5](https://github.com/partsfoundry/line_editor/pull/5) built stay provisional until ruled, and door D3 of [1140](../1140-line-editor-release-review.md) names a provisional type.
3. The crate stays standalone, or its combine question has settled: open. [1140](../1140-line-editor-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In partsfoundry/line_editor, the repository has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [45239444139](https://github.com/partsfoundry/line_editor/actions/runs/45239444139), failed on stranger cadence.
   - 3, a green dry run: open. The repository has no release run.
   - 4, the stranger test dated: open. `docs/stranger-test.md` prints no date.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin an untagged `rev`.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: open. The doors of [1140](../1140-line-editor-release-review.md) wait on a ruling.
