---
crate: line_editor
repository: partsfoundry/line_editor
review: met
names: met
combine: met
soak: open
next: Nothing until the publish decision reopens
hold_ruling: first-publish.md#the-publish-decision
---
# First publish

An appendix to [the milestone](../1098-line-editor-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1098-line-editor-outside-review.md) reads BUILT.
2. The names stand ratified: met. Every public name stands ratified (2026-11-29 UTC, [1140](../1140-line-editor-release-review.md#one-way-doors), for the names [partsfoundry/line_editor#5](https://github.com/partsfoundry/line_editor/pull/5) and [partsfoundry/line_editor#8](https://github.com/partsfoundry/line_editor/pull/8) built), and no open pull request brings a new one.
3. The crate stays standalone, or its combine question has settled: met. [1140](../1140-line-editor-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and a ruling of 2026-11-29 (UTC) covers each of its six one-way doors. Its P2-2 and P2-3 follow 0.1.0 as additions (the maintainer's provisional ruling of 2026-11-29 UTC).
4. The pre-release tag has soaked: open, on 5a. Judged against `v0.1.0-pre.1`, at `5bbee66` ([partsfoundry/line_editor@5bbee66](https://github.com/partsfoundry/line_editor/commit/5bbee66)). [Release run 46716650921](https://github.com/partsfoundry/line_editor/actions/runs/46716650921) cut it with publishing off. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. [Weekly run 46771990817](https://github.com/partsfoundry/line_editor/actions/runs/46771990817), dispatched on `main` at `1d822c4` on 2026-12-01 (UTC), passed every job, settings drift and miri included. [partsfoundry/line_editor#14](https://github.com/partsfoundry/line_editor/pull/14) (merge `1d822c4`) moved the crate's pins to `crate-workflows` [`v13`](https://github.com/partsfoundry/crate-workflows/releases/tag/v13) (partsfoundry/crate-workflows@5ecf0ab), which carries [partsfoundry/crate-workflows#120](https://github.com/partsfoundry/crate-workflows/pull/120): the settings check reads the repository description from `Cargo.toml`. The commits after the tag change only `.github/workflows/`, so the tag stays.
   - 3, a green dry run: met. [Release run 46716650921](https://github.com/partsfoundry/line_editor/actions/runs/46716650921) on `main` at `5bbee66` passed the version check and the release gate, then tagged. [partsfoundry/line_editor#11](https://github.com/partsfoundry/line_editor/pull/11) set the manifest, both lock files and the changelog heading to `0.1.0-pre.1` after an earlier dispatch failed on the version.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-01` on `main` at `9ad9e5b`. [partsfoundry/line_editor#9](https://github.com/partsfoundry/line_editor/pull/9) landed, fixed the fifteen findings of the first stranger run (two behavior defects and thirteen gaps in the README and rustdoc) and added the run's record. The proofs run on that commit, [46634587364](https://github.com/partsfoundry/line_editor/actions/runs/46634587364), passed.
   - 5a, nife pinned at the tag: open. Every manifest in nife that names the crate pins it by `rev` at `836fc289fb2d`, version `0.1.0-pre.2`, and no `[patch]` names it. That is the commit of `v0.1.0-pre.2`, a later tag than the one judged here. Those pins are a `rev`, and [the condition](../../../notes/crate-move.md#the-soaks-five-end-conditions) asks for the release tag.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.1 --release-type minor` on `main` at `5bbee66` ran 202 checks: 202 passed, 58 skipped, no semver update required (2026-12-01 UTC).
   - 5c, no proposed break: met. A ruling of 2026-11-29 (UTC) covers doors D1 to D6 of [1140](../1140-line-editor-release-review.md), [partsfoundry/line_editor#5](https://github.com/partsfoundry/line_editor/pull/5) and [partsfoundry/line_editor#8](https://github.com/partsfoundry/line_editor/pull/8) built them, and no open issue or pull request proposes a break.

## The publish decision

`line_editor` does not publish now (ruled 2026-12-04 UTC). It is not best in class among line
editors: it has no wrapping, no history search, and fixed capacities. nife may also not keep it as
the editor of its prompt. The question reopens if nife decides to keep it. The four conditions
above do not bring the publish go on their own.
