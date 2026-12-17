---
crate: jh7110_audio_output
repository: partsfoundry/jh7110_audio_output
review: met
names: met
combine: open
soak: open
next: Tag v0.1.0-pre.1, switch nife's manifests to the tag commit, then judge the soak
hold_bench: ../../../notes/crate-reviews/jh7110-audio-output.md#outstanding
---
# First publish

An appendix to [the milestone](../1321-jh7110-audio-output-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1321-jh7110-audio-output-outside-review.md) reads BUILT, with items 1 to 14 Done in [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1).
2. The names stand ratified: met. The names round of 2026-12-13 (UTC) ruled the names and `#[non_exhaustive]` choices of items 10 and 11, and [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1) applies them; no public name waits on a ruling.
3. The crate stays standalone, or its combine question has settled: open. No release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) exists for the crate yet.
4. The pre-release tag has soaked: open. The crate has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: open. nife's `kernel` and `components` manifests still name the crate by path; [nifeos/nife#5021](https://github.com/nifeos/nife/issues/5021) moves them.
   - 2, the weekly workflow green: open. Not judged before a tag.
   - 3, a green dry run: open. No release run yet.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-12`, set by [partsfoundry/jh7110_audio_output#2](https://github.com/partsfoundry/jh7110_audio_output/pull/2).
   - 5a, nife pinned at the tag: open. No tag to pin.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: met. [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1) carries the item 7 decision and the names round, and no other item proposes a change to the interface before 0.1.0.

## What holds the publish

The playback run on a board that [the review package](../../../notes/crate-reviews/jh7110-audio-output.md#outstanding) names, which settles the hardware limits the README states.
