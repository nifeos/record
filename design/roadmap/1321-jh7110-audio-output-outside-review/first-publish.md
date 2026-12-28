---
crate: jh7110_audio_output
repository: partsfoundry/jh7110_audio_output
review: met
names: met
combine: met
soak: open
next: Make and soak the tag v0.1.0-pre.3, run the playback check on a board, then publish 0.1.0
hold_bench: ../../../notes/crate-reviews/jh7110-audio-output.md#outstanding
---
# First publish

An appendix to [the milestone](../1321-jh7110-audio-output-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1321-jh7110-audio-output-outside-review.md) reads BUILT, with items 1 to 14 Done in [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1).
2. The names stand ratified: met. The names round of 2026-12-13 (UTC) ruled the names and `#[non_exhaustive]` choices of items 10 and 11, and [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1) applies them. The ruling of 2026-12-25 (UTC) on [partsfoundry/jh7110_audio_output#24](https://github.com/partsfoundry/jh7110_audio_output/issues/24#issuecomment-8056098303) ratifies the later names and the renames of door D11 of [1333](../1333-jh7110-audio-output-release-review.md), and [partsfoundry/jh7110_audio_output#43](https://github.com/partsfoundry/jh7110_audio_output/pull/43) builds the renames.
3. The crate stays standalone, or its combine question has settled: met. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1333](../1333-jh7110-audio-output-release-review.md). It reads BUILT, and D1 to D12 have rulings; it recommends that the crate stays standalone. Its P0 and P1 findings read Done in [partsfoundry/jh7110_audio_output#31](https://github.com/partsfoundry/jh7110_audio_output/pull/31), [partsfoundry/jh7110_audio_output#32](https://github.com/partsfoundry/jh7110_audio_output/pull/32), [partsfoundry/jh7110_audio_output#33](https://github.com/partsfoundry/jh7110_audio_output/pull/33), [partsfoundry/jh7110_audio_output#36](https://github.com/partsfoundry/jh7110_audio_output/pull/36), [partsfoundry/jh7110_audio_output#41](https://github.com/partsfoundry/jh7110_audio_output/pull/41) and [partsfoundry/jh7110_audio_output#43](https://github.com/partsfoundry/jh7110_audio_output/pull/43), and P2-1 and P2-2 may follow 0.1.0.
4. The pre-release tag has soaked: open, on 2, 3 and 5b. The soak judges `v0.1.0-pre.3` afresh because the release review changed the interface since `v0.1.0-pre.2` ([partsfoundry/jh7110_audio_output#23](https://github.com/partsfoundry/jh7110_audio_output/issues/23) and [partsfoundry/jh7110_audio_output#45](https://github.com/partsfoundry/jh7110_audio_output/issues/45)). The tag does not exist yet, and [partsfoundry/jh7110_audio_output#45](https://github.com/partsfoundry/jh7110_audio_output/issues/45) makes it at `3cea3ae`. The `v0.1.0-pre.2` soak stood against `v0.1.0-pre.2`, at `b8f4e21`, the merge of [partsfoundry/jh7110_audio_output#28](https://github.com/partsfoundry/jh7110_audio_output/pull/28) (the crate-workflows pins moved to v35 and the version set to 0.1.0-pre.2), on which check, proofs and mutation passed; release run [51207056080](https://github.com/partsfoundry/jh7110_audio_output/actions/runs/51207056080) made the tag on 2026-12-23 (UTC). The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: open against `v0.1.0-pre.3`. Weekly run [51207217838](https://github.com/partsfoundry/jh7110_audio_output/actions/runs/51207217838) passed on `main` at `b8f4e21` on 2026-12-23 (UTC).
   - 3, a green dry run: open against `v0.1.0-pre.3`. Release run [51205964894](https://github.com/partsfoundry/jh7110_audio_output/actions/runs/51205964894) at `b8f4e21` passed its gate and rehearsal and made no tag; its gate judged mutation run [51206028043](https://github.com/partsfoundry/jh7110_audio_output/actions/runs/51206028043) green at the same commit.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-12`, set by [partsfoundry/jh7110_audio_output#2](https://github.com/partsfoundry/jh7110_audio_output/pull/2), with its report at `docs/stranger-test-runs/2026-12-12.md`. That run was at `ffa124d`, before any tag; no stranger run exists at `b8f4e21`.
   - 5b, the semver check against the tag: open against `v0.1.0-pre.3`. `cargo semver-checks --baseline-rev v0.1.0-pre.2 --release-type minor` passed 202 checks on 2026-12-23 (UTC), when `main` was the tag's own commit ([partsfoundry/jh7110_audio_output#30](https://github.com/partsfoundry/jh7110_audio_output/pull/30)); it runs again when `main` moves.
   - 5c, no proposed break: met. Checked 2026-12-28 (UTC): no open issue, `BUGS` entry or unbuilt milestone proposes a break, and [1333](../1333-jh7110-audio-output-release-review.md) reads BUILT with P2-1 and P2-2 as additions that may follow 0.1.0.

## What holds the publish

The playback run on a board that [the review package](../../../notes/crate-reviews/jh7110-audio-output.md#outstanding) names, which settles the hardware limits the README states.
