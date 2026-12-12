---
crate: jh7110_audio_output
repository: partsfoundry/jh7110_audio_output
review: open
names: open
combine: open
soak: open
next: Close the two P0 items of milestone 1321 (the README's proof claim and its example as a doctest) before the first tag
hold_bench: ../../../notes/crate-reviews/jh7110-audio-output.md#outstanding
---
# First publish

An appendix to [the milestone](../1321-jh7110-audio-output-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1321-jh7110-audio-output-outside-review.md) reads PARTIAL.
2. The names stand ratified: open. The architect ratified the module name `verification`; the other 95 names of [the review package](../../../notes/crate-reviews/jh7110-audio-output.md#names) are provisional, and items 10 and 11 of the milestone wait for the names round at the first publish.
3. The crate stays standalone, or its combine question has settled: open. No release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) exists for the crate yet.
4. The pre-release tag has soaked: open. The crate has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: open. nife's `kernel` and `components` manifests still name the crate by path (read 2026-12-12 UTC at nifeos/nife main).
   - 2, the weekly workflow green: open. Not judged before a tag.
   - 3, a green dry run: open. No release run yet.
   - 4, the stranger test dated: open. `docs/stranger-test.md` reads `Last run: none`.
   - 5a, nife pinned at the tag: open. No tag to pin.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: open. The open decision of [the milestone](../1321-jh7110-audio-output-outside-review.md#open-decisions) proposes new parameters for `pin_routing` and `control_word`.

## What holds the publish

The playback run on a board that [the review package](../../../notes/crate-reviews/jh7110-audio-output.md#outstanding) names, which settles the hardware limits the README states.
