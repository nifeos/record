---
crate: jh7110_entropy
repository: partsfoundry/jh7110_entropy
review: open
names: open
combine: met
soak: open
next: Run the two board questions of 1049 on a VisionFive 2, then ask the architect for the names round
hold_bench: ../1049-jh7110-entropy-release-review.md#follow-on
---
# First publish

An appendix to [the milestone](../1049-jh7110-entropy-release-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1049-jh7110-entropy-release-review.md) reads PARTIAL.
2. The names stand ratified: open. The maintainer ratified the names that [1150](../1150-jh7110-entropy-release-review.md#names) added provisionally on 2026-12-02 (UTC). The architect's names round waits until the crate asks for the publish go.
3. The crate stays standalone, or its combine question has settled: met. A ruling of 2026-11-02 (UTC) keeps it standalone: [Open decisions](../1049-jh7110-entropy-release-review.md#open-decisions).
4. The pre-release tag has soaked: open, on 5a. Judged against `v0.3.0-pre.4`, at `d7ec947c`, made by the tag-only release run [48392767378](https://github.com/partsfoundry/jh7110_entropy/actions/runs/48392767378). The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Run [47907385100](https://github.com/partsfoundry/jh7110_entropy/actions/runs/47907385100), the latest weekly run, passed.
   - 3, a green dry run: met. Release run [48391207812](https://github.com/partsfoundry/jh7110_entropy/actions/runs/48391207812) for `0.3.0-pre.4` at `main` `d7ec947c` passed its gate and rehearsal and made no tag. The gate needed a full mutation run at that commit first: [48390145855](https://github.com/partsfoundry/jh7110_entropy/actions/runs/48390145855) passed.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-01`.
   - 5a, nife pinned at the tag: open. Every manifest in nife that names the crate pins it by `rev` at `d7ec947cdb06`, version `0.3.0-pre.4`, and no `[patch]` names it. Those pins are a `rev`, and [the condition](../../../notes/crate-move.md#the-soaks-five-end-conditions) asks for the release tag.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.3.0-pre.4 --release-type minor` (cargo-semver-checks 0.51.0) at `main` `d7ec947c` passes 202 checks and fails none, with 58 skipped. `main` is the tagged commit.
   - 5c, no proposed break: met. Every finding of [1150](../1150-jh7110-entropy-release-review.md) reads Done or Will not fix.

## The version that ran on hardware

Milestone [1035](../1035-a-crate-names-the-version-that-ran-on-hardware.md) (a crate names the version that ran on hardware) decides which version the README may say ran on a VisionFive 2.
