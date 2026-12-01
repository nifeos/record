# First publish

An appendix to [the milestone](../1098-line-editor-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1098-line-editor-outside-review.md) reads BUILT.
2. The names stand ratified: met. Every public name stands ratified (2026-11-29 UTC, [1140](../1140-line-editor-release-review.md#one-way-doors), for the names [partsfoundry/line_editor#5](https://github.com/partsfoundry/line_editor/pull/5) and [partsfoundry/line_editor#8](https://github.com/partsfoundry/line_editor/pull/8) built), and no open pull request brings a new one.
3. The crate stays standalone, or its combine question has settled: met. [1140](../1140-line-editor-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and a ruling of 2026-11-29 (UTC) covers each of its six one-way doors. Its P2-2 and P2-3 follow 0.1.0 as additions (the maintainer's provisional ruling of 2026-11-29 UTC).
4. The pre-release tag has soaked: open. In partsfoundry/line_editor, the repository has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [45239444139](https://github.com/partsfoundry/line_editor/actions/runs/45239444139), failed on stranger cadence.
   - 3, a green dry run: open. The repository has no release run.
   - 4, the stranger test dated: open. The first stranger run, on 2026-12-01 against `main` at `40d266f`, passed. The stranger built and tested the crate, built it for bare metal, ran both proofs and one falsification patch, checked the minimum Rust version and wrote a program of its own. It found two behavior defects (`^Y` truncated a yank silently, and the editor echoed typed-ahead bytes twice) and thirteen gaps in the README and rustdoc. [partsfoundry/line_editor#9](https://github.com/partsfoundry/line_editor/pull/9) fixes all fifteen, sets `docs/stranger-test.md` to `Last run: 2026-12-01` and adds the run's record; the condition holds once it lands on `main`.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin an untagged `rev`.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: met. A ruling of 2026-11-29 (UTC) covers doors D1 to D6 of [1140](../1140-line-editor-release-review.md), [partsfoundry/line_editor#5](https://github.com/partsfoundry/line_editor/pull/5) and [partsfoundry/line_editor#8](https://github.com/partsfoundry/line_editor/pull/8) built them, and no open pull request proposes a break.
