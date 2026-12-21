---
crate: static_elf
repository: partsfoundry/static_elf
review: met
names: open
combine: open
soak: open
next: Close milestone 1210 (the release review's findings), then its names round
---
# First publish

An appendix to [the milestone](../1088-elf-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1088-elf-outside-review.md) reads BUILT, and
   [partsfoundry/static_elf#41](https://github.com/partsfoundry/static_elf/pull/41) closes its last item and
   answers the stranger run's six behavior questions.
2. The names stand ratified: open. The public names of the move stand ratified (ruled 2026-11-21 UTC, [1088](../1088-elf-outside-review.md)). The names [1210](../1210-static-elf-release-review.md)'s changes add are provisional, and its names round is outstanding.
3. The crate stays standalone, or its combine question has settled: open. [1210](../1210-static-elf-release-review.md), its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open, on 5c. Judged against `v0.1.0-pre.1`, at `ae5b40a`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Weekly run [47907342734](https://github.com/partsfoundry/static_elf/actions/runs/47907342734) passed at `ae5b40a`, the tag's commit (2026-12-07 UTC).
   - 3, a green dry run: met. Release run [47871563266](https://github.com/partsfoundry/static_elf/actions/runs/47871563266) at `ae5b40a` passed, and run [47871732374](https://github.com/partsfoundry/static_elf/actions/runs/47871732374) made `v0.1.0-pre.1`.
   - 4, the stranger test dated: met. [partsfoundry/static_elf#3](https://github.com/partsfoundry/static_elf/pull/3) set `Last run: 2026-12-01` in `docs/stranger-test.md`. That run, at `5eb09ec`
     before any tag, passed. It found four documentation statements the code contradicts, among
     them that the parse refused a file naming an interpreter, and the same pull request corrects
     them to match the code. [partsfoundry/static_elf#41](https://github.com/partsfoundry/static_elf/pull/41)
     answers its appendix's six behavior questions.
   - 5a, nife pinned at the tag: met. The nifeos/nife manifests pin the tag's commit, `ae5b40a` ([nifeos/nife#4569](https://github.com/nifeos/nife/pull/4569)).
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.1 --release-type minor`, on a fresh clone of `main` at `d11bd68`, passes 202 checks and fails none, no semver update required (2026-12-09 UTC). `main` differs from the tag in workflow files, `.gitignore`, `.github/mutants-exempts` and the fuzz target, nothing under `src/`.
   - 5c, no proposed break: open. [1210](../1210-static-elf-release-review.md) reads PARTIAL: P2-2, P2-4 and P2-5 read Open, D5 stands as the maintainer's provisional ruling, and its names round is outstanding.

## What the review holds

[partsfoundry/static_elf#41](https://github.com/partsfoundry/static_elf/pull/41) triages item 15's
mutation timeouts and answers the stranger run's six behavior questions, so
[the milestone](../1088-elf-outside-review.md) reads BUILT and holds nothing. Conditions 2, 3 and 4
remain open on [1210](../1210-static-elf-release-review.md) and the soak, as they stand.
