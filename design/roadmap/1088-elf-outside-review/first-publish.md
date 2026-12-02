# First publish

An appendix to [the milestone](../1088-elf-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1088-elf-outside-review.md) reads PARTIAL.
2. The names stand ratified: met. The public names stand ratified (ruled 2026-11-21 UTC, [1088](../1088-elf-outside-review.md)).
3. The crate stays standalone, or its combine question has settled: open. [1210](../1210-static-elf-release-review.md), its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In partsfoundry/static_elf, the repository has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [46497559795](https://github.com/partsfoundry/static_elf/actions/runs/46497559795), failed on stranger cadence and settings drift.
   - 3, a green dry run: open. The repository has no release run.
   - 4, the stranger test dated: met when [partsfoundry/static_elf#3](https://github.com/partsfoundry/static_elf/pull/3)
     merges. It sets `Last run: 2026-12-01` in `docs/stranger-test.md`. That run, at `5eb09ec`
     before any tag, passed. It found four documentation statements the code contradicts, among
     them that the parse refused a file naming an interpreter, and the same pull request corrects
     them to match the code. Its appendix lists six behavior questions for the maintainers.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin an untagged `rev`.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: open. The open interface findings of [1210](../1210-static-elf-release-review.md) propose breaks.
