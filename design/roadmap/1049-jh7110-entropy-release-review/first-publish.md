---
crate: jh7110_entropy
repository: partsfoundry/jh7110_entropy
review: open
names: met
combine: met
soak: open
next: Tag and soak the ruled names (partsfoundry/jh7110_entropy#71)
---
# First publish

An appendix to [the milestone](../1049-jh7110-entropy-release-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1049-jh7110-entropy-release-review.md) reads PARTIAL.
2. The names stand ratified: met. The architect's ruling of 2026-12-31 (UTC) on [partsfoundry/jh7110_entropy#83](https://github.com/partsfoundry/jh7110_entropy/pull/83#issuecomment-8238756318) ratifies the names that [1150](../1150-jh7110-entropy-release-review.md#names) lists, with three renames.
3. The crate stays standalone, or its combine question has settled: met. A ruling of 2026-11-02 (UTC) keeps it standalone: [Open decisions](../1049-jh7110-entropy-release-review.md#open-decisions).
4. The pre-release tag has soaked: open. The soak needs a new judgment on a later tag that carries the ruled names (partsfoundry/jh7110_entropy#71), since the names round of [partsfoundry/jh7110_entropy#83](https://github.com/partsfoundry/jh7110_entropy/pull/83) renamed public items. Judged against `v0.3.0-pre.5`, at `3cd5354`, made by the tag-only release run [52253370567](https://github.com/partsfoundry/jh7110_entropy/actions/runs/52253370567), the [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions) then read:
   - 2, the weekly workflow green: met. Run [52252415922](https://github.com/partsfoundry/jh7110_entropy/actions/runs/52252415922) at `main` `3cd5354` passed.
   - 3, a green dry run: met. Release run [52252439822](https://github.com/partsfoundry/jh7110_entropy/actions/runs/52252439822) for `0.3.0-pre.5` at `main` `3cd5354` passed its gate and rehearsal and made no tag. The gate needed a full mutation run at that commit first: [52252504857](https://github.com/partsfoundry/jh7110_entropy/actions/runs/52252504857) passed.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-01`, with its report at `docs/stranger-test-run-2026-12-01.md`.
   - 5b, the semver check against the tag: open. The ruled renames break the interface since `v0.3.0-pre.5`, so the check needs the later tag. Before them, `cargo semver-checks --baseline-rev v0.3.0-pre.5 --release-type minor` (cargo-semver-checks 0.51.0) at `main` `3cd5354` passes 202 checks and fails none, with 58 skipped. `main` was then the tagged commit.
   - 5c, no proposed break: open. Every finding of [1150](../1150-jh7110-entropy-release-review.md) reads Done or Will not fix, and the open issues read on 2026-12-28 (`partsfoundry/jh7110_entropy#66, #70, #71, #79`) proposed no break. The names round of [partsfoundry/jh7110_entropy#83](https://github.com/partsfoundry/jh7110_entropy/pull/83) renamed public items, so the soak needs a new judgment on a later tag that carries the ruled names (partsfoundry/jh7110_entropy#71). The crate's `README.md` `## BUGS` entries and the unbuilt milestones that name the crate propose no break.

## The version that ran on hardware

Milestone [1035](../1035-a-crate-names-the-version-that-ran-on-hardware.md) (a crate names the version that ran on hardware) decides which version the README may say ran on a VisionFive 2.
