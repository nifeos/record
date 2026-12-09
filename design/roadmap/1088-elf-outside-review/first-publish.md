---
crate: static_elf
repository: partsfoundry/static_elf
review: open
names: open
combine: open
soak: open
next: Close milestones 1088 and 1210, then the names round of 1210
---
# First publish

An appendix to [the milestone](../1088-elf-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1088-elf-outside-review.md) reads PARTIAL.
2. The names stand ratified: open. The public names of the move stand ratified (ruled 2026-11-21 UTC, [1088](../1088-elf-outside-review.md)). The names [1210](../1210-static-elf-release-review.md)'s changes add are provisional, and its names round is outstanding.
3. The crate stays standalone, or its combine question has settled: open. [1210](../1210-static-elf-release-review.md), its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open, on 5c. Judged against `v0.1.0-pre.1`, at `ae5b40a`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Weekly run [47907342734](https://github.com/partsfoundry/static_elf/actions/runs/47907342734) passed at `ae5b40a`, the tag's commit (2026-12-07 UTC).
   - 3, a green dry run: met. Release run [47871563266](https://github.com/partsfoundry/static_elf/actions/runs/47871563266) at `ae5b40a` passed, and run [47871732374](https://github.com/partsfoundry/static_elf/actions/runs/47871732374) made `v0.1.0-pre.1`.
   - 4, the stranger test dated: met. [partsfoundry/static_elf#3](https://github.com/partsfoundry/static_elf/pull/3) set `Last run: 2026-12-01` in `docs/stranger-test.md`. That run, at `5eb09ec`
     before any tag, passed. It found four documentation statements the code contradicts, among
     them that the parse refused a file naming an interpreter, and the same pull request corrects
     them to match the code. Its appendix lists six behavior questions for the maintainers.
   - 5a, nife pinned at the tag: met. The nifeos/nife manifests pin the tag's commit, `ae5b40a` ([nifeos/nife#4569](https://github.com/nifeos/nife/pull/4569)).
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.1 --release-type minor`, on a fresh clone of `main` at `d11bd68`, passes 202 checks and fails none, no semver update required (2026-12-09 UTC). `main` differs from the tag in workflow files, `.gitignore`, `.github/mutants-exempts` and the fuzz target, nothing under `src/`.
   - 5c, no proposed break: open. [1210](../1210-static-elf-release-review.md) reads PARTIAL: P2-2, P2-4 and P2-5 read Open, D5 stands as the maintainer's provisional ruling, and its names round is outstanding.

## What the review still holds

[The milestone](../1088-elf-outside-review.md) reads PARTIAL: item 15 waits on the first weekly mutation run in the repository, which names the four mutation timeouts for triage, and the stranger run of item 10 left six behavior questions open for the maintainers.
