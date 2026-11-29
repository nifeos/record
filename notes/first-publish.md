# The first publish of a crate

*Name: provisional. The file name says what the page holds: the rule for a crate's first publish.*

The first publish of a crate depends on that crate's own readiness, not on every crate's (ruled
2026-11-29 UTC). A crate may ask the architect for the go to publish once four conditions hold.

1. Its own outside review milestone has closed.
2. Its names stand ratified.
3. It stays standalone, or its combine question has settled.
4. Its pre-release tag has soaked.

Each first publish still needs the architect's go. The architect places the first-publish token
(step 17 of [the runbook](crate-move.md#publication-and-consumption-by-version)).

## How the conditions are read

The maintainer reads the conditions this way, provisionally.

- Names ratified means each public name carries a recorded ruling by calef, or the release name review
  cleared it.
- Combine question settled means milestone 1129 (the combine review: each crate's interface against the best in its space) has a verdict for that crate. The crate does not wait
  for the whole review.
- Soaked means the end conditions in
  [the runbook](crate-move.md#the-soaks-five-end-conditions) hold.
- Contract crates never publish, so the bar does not apply to them.
