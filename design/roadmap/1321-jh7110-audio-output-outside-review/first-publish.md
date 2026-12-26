---
crate: jh7110_audio_output
repository: partsfoundry/jh7110_audio_output
review: met
names: met
combine: open
soak: open
next: Build the release review's P0 and P1 findings and rule its one-way doors, then soak the next pre-release tag
hold_bench: ../../../notes/crate-reviews/jh7110-audio-output.md#outstanding
---
# First publish

An appendix to [the milestone](../1321-jh7110-audio-output-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1321-jh7110-audio-output-outside-review.md) reads BUILT, with items 1 to 14 Done in [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1).
2. The names stand ratified: met. The names round of 2026-12-13 (UTC) ruled the names and `#[non_exhaustive]` choices of items 10 and 11, and [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1) applies them; door D11 of [1333](../1333-jh7110-audio-output-release-review.md) asks whether to rename some of them.
3. The crate stays standalone, or its combine question has settled: open. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1333](../1333-jh7110-audio-output-release-review.md). It reads PARTIAL, has open P0 and P1 findings and unruled one-way doors D4 to D12, and recommends that the crate stays standalone.
4. The pre-release tag has soaked: open, on 5a and 5c. Judged against `v0.1.0-pre.2`, at `b8f4e21`, the merge of [partsfoundry/jh7110_audio_output#28](https://github.com/partsfoundry/jh7110_audio_output/pull/28) (the crate-workflows pins moved to v35 and the version set to 0.1.0-pre.2), on which check, proofs and mutation passed; release run [51207056080](https://github.com/partsfoundry/jh7110_audio_output/actions/runs/51207056080) made the tag on 2026-12-23 (UTC). The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. No manifest names a path dependency for the crate, [nifeos/nife#5049](https://github.com/nifeos/nife/pull/5049) deleted `crates/jh7110_audio_output`, and nife's CI passed on `main` at `nifeos/nife@f1bc748e1d` ([run 51248631245](https://github.com/nifeos/nife/actions/runs/51248631245)), the merge of [nifeos/nife#5194](https://github.com/nifeos/nife/pull/5194), which pins `b8f4e21` in `kernel` and `components`. The merge queue run [51246195382](https://github.com/nifeos/nife/actions/runs/51246195382) built and tested the same commit and passed.
   - 2, the weekly workflow green: met. Weekly run [51207217838](https://github.com/partsfoundry/jh7110_audio_output/actions/runs/51207217838) passed on `main` at `b8f4e21` on 2026-12-23 (UTC).
   - 3, a green dry run: met. Release run [51205964894](https://github.com/partsfoundry/jh7110_audio_output/actions/runs/51205964894) at `b8f4e21` passed its gate and rehearsal and made no tag; its gate judged mutation run [51206028043](https://github.com/partsfoundry/jh7110_audio_output/actions/runs/51206028043) green at the same commit.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-12`, set by [partsfoundry/jh7110_audio_output#2](https://github.com/partsfoundry/jh7110_audio_output/pull/2), with its report at `docs/stranger-test-runs/2026-12-12.md`. That run was at `ffa124d`, before any tag; no stranger run exists at `b8f4e21`.
   - 5a, nife pinned at the tag: open. Every manifest in nife that names the crate pins it by `rev` at `b8f4e21c01fc`, version `0.1.0-pre.2`, and no `[patch]` names it. Those pins are a `rev`, and [the condition](../../../notes/crate-move.md#the-soaks-five-end-conditions) asks for the release tag.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.2 --release-type minor` passed 202 checks on 2026-12-23 (UTC), when `main` was the tag's own commit ([partsfoundry/jh7110_audio_output#30](https://github.com/partsfoundry/jh7110_audio_output/pull/30)); it runs again when `main` moves.
   - 5c, no proposed break: open. Checked 2026-12-23 (UTC): no open issue and no entry in the `BUGS` of the crate's README proposes a break; the open interface findings and unruled one-way doors D4 to D12 of [1333](../1333-jh7110-audio-output-release-review.md) propose breaks.

## What holds the publish

The playback run on a board that [the review package](../../../notes/crate-reviews/jh7110-audio-output.md#outstanding) names, which settles the hardware limits the README states.
