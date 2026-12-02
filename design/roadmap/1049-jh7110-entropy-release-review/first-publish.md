# First publish

An appendix to [the milestone](../1049-jh7110-entropy-release-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1049-jh7110-entropy-release-review.md) reads PARTIAL.
2. The names stand ratified: provisional. The maintainer ratified the names that [1150](../1150-jh7110-entropy-release-review.md#names) added provisionally on 2026-12-02 (UTC). The names round with the architect stays held until the first publish.
3. The crate stays standalone, or its combine question has settled: met. A ruling of 2026-11-02 (UTC) keeps it standalone: [Open decisions](../1049-jh7110-entropy-release-review.md#open-decisions).
4. The pre-release tag has soaked: open. In partsfoundry/jh7110_entropy, the latest tag is `v0.3.0-pre.3`, at `af8cd170`, made by the tag-only release run [46814450725](https://github.com/partsfoundry/jh7110_entropy/actions/runs/46814450725). The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Run [46788954985](https://github.com/partsfoundry/jh7110_entropy/actions/runs/46788954985) at `main` `a01418b0`, pinned at `crate-workflows` v13, passed every job.
   - 3, a green dry run: met. Release run [46799557316](https://github.com/partsfoundry/jh7110_entropy/actions/runs/46799557316) for `0.3.0-pre.3` at `main` `af8cd170` passed its gate and rehearsal and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-01`.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin `v0.3.0-pre.2` at `eac91efd`; nifeos/nife#4339 moves every pin to `v0.3.0-pre.3` at `af8cd170`.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.3.0-pre.3 --release-type minor` (cargo-semver-checks 0.51.0) at `main` `f0cd1be0` passes 202 checks and fails none, with 58 skipped, run locally on 2026-12-02 (UTC). Against `v0.3.0-pre.2` it fails the four breaks 1150 built.
   - 5c, no proposed break: met. Every finding of [1150](../1150-jh7110-entropy-release-review.md) reads Done or Will not fix.
