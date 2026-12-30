---
crate: jh7110_audio_output
repository: partsfoundry/jh7110_audio_output
review: met
names: met
combine: met
soak: met
next: Run the playback check on a board (partsfoundry/jh7110_audio_output#25), then publish 0.1.0
hold_bench: ../../../notes/crate-reviews/jh7110-audio-output.md#outstanding
---
# First publish

An appendix to [the milestone](../1321-jh7110-audio-output-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1321-jh7110-audio-output-outside-review.md) reads BUILT, with items 1 to 14 Done in [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1).
2. The names stand ratified: met. The names round of 2026-12-13 (UTC) ruled the names and `#[non_exhaustive]` choices of items 10 and 11, and [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1) applies them. The ruling of 2026-12-25 (UTC) on [partsfoundry/jh7110_audio_output#24](https://github.com/partsfoundry/jh7110_audio_output/issues/24#issuecomment-8056098303) ratifies the later names and the renames of door D11 of [1333](../1333-jh7110-audio-output-release-review.md), and [partsfoundry/jh7110_audio_output#43](https://github.com/partsfoundry/jh7110_audio_output/pull/43) builds the renames.
3. The crate stays standalone, or its combine question has settled: met. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1333](../1333-jh7110-audio-output-release-review.md). It reads BUILT, and D1 to D12 have rulings; it recommends that the crate stays standalone. Its P0 and P1 findings read Done in [partsfoundry/jh7110_audio_output#31](https://github.com/partsfoundry/jh7110_audio_output/pull/31), [partsfoundry/jh7110_audio_output#32](https://github.com/partsfoundry/jh7110_audio_output/pull/32), [partsfoundry/jh7110_audio_output#33](https://github.com/partsfoundry/jh7110_audio_output/pull/33), [partsfoundry/jh7110_audio_output#36](https://github.com/partsfoundry/jh7110_audio_output/pull/36), [partsfoundry/jh7110_audio_output#41](https://github.com/partsfoundry/jh7110_audio_output/pull/41) and [partsfoundry/jh7110_audio_output#43](https://github.com/partsfoundry/jh7110_audio_output/pull/43), and P2-1 and P2-2 may follow 0.1.0.
4. The pre-release tag has soaked: met. Judged against `v0.1.0-pre.3`, at `3cea3ae7edfb3583f220816f695a04f051a91c6c` (`3cea3ae`), the merge of [partsfoundry/jh7110_audio_output#43](https://github.com/partsfoundry/jh7110_audio_output/pull/43), which set version `0.1.0-pre.3`. The soak judges `v0.1.0-pre.3` afresh because the release review changed the interface since `v0.1.0-pre.2` ([partsfoundry/jh7110_audio_output#23](https://github.com/partsfoundry/jh7110_audio_output/issues/23) and [partsfoundry/jh7110_audio_output#45](https://github.com/partsfoundry/jh7110_audio_output/issues/45)). [partsfoundry/jh7110_audio_output#45](https://github.com/partsfoundry/jh7110_audio_output/issues/45) records the evidence, copied from [partsfoundry/jh7110_audio_output#46](https://github.com/partsfoundry/jh7110_audio_output/pull/46), read on 2026-12-28 (UTC). The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [52340777269](https://github.com/partsfoundry/jh7110_audio_output/actions/runs/52340777269) succeeded on `main` at `3cea3ae`; all 11 jobs passed.
   - 3, a green dry run: met. Release run [52339624111](https://github.com/partsfoundry/jh7110_audio_output/actions/runs/52339624111) (`version=0.1.0-pre.3`, `dry-run=true`, `publish=false`) succeeded at `3cea3ae`: its `gate` and `rehearse` jobs succeeded, it skipped its `tag` and `publish` jobs, and it made no tag. Its gate judged mutation run [52339678128](https://github.com/partsfoundry/jh7110_audio_output/actions/runs/52339678128) green at the same commit. Tag-only release run [52340596700](https://github.com/partsfoundry/jh7110_audio_output/actions/runs/52340596700) succeeded: its `gate` and `tag` jobs succeeded, it skipped its `rehearse` and `publish` jobs, and `v0.1.0-pre.3` resolves to `3cea3ae`.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-12`, set by [partsfoundry/jh7110_audio_output#2](https://github.com/partsfoundry/jh7110_audio_output/pull/2), with its report at `docs/stranger-test-runs/2026-12-12.md`. That run was at `ffa124d`, before any tag; no stranger run exists at `3cea3ae`. The weekly `stranger cadence` job succeeded.
   - 5b, the semver check against the tag: met. At a head whose tree equals `3cea3ae`'s, `cargo semver-checks --baseline-rev v0.1.0-pre.3 --release-type minor` exited 0 (2026-12-28 UTC): `202 checks: 202 pass, 58 skip`, no semver update required.
   - 5c, no proposed break: met. Checked 2026-12-28 (UTC): no open issue, `BUGS` entry or unbuilt milestone proposes a break, and [1333](../1333-jh7110-audio-output-release-review.md) reads BUILT with P2-1 and P2-2 as additions that may follow 0.1.0.

## What holds the publish

The playback run on a board that [the review package](../../../notes/crate-reviews/jh7110-audio-output.md#outstanding) names, which settles the hardware limits the README states.
