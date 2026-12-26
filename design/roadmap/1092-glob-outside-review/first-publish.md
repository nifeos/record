---
crate: byte_glob
repository: partsfoundry/byte_glob
review: met
names: met
combine: met
soak: open
next: Nothing until the publish decision reopens
hold_ruling: first-publish.md#the-publish-decision
---
# First publish

An appendix to [the milestone](../1092-glob-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1092-glob-outside-review.md) reads BUILT.
2. The names stand ratified: met. [1134](../1134-byte-glob-release-review.md#one-way-doors) ratifies `MatchOutcome`, which [partsfoundry/byte_glob#13](https://github.com/partsfoundry/byte_glob/pull/13) built, the names [partsfoundry/byte_glob#10](https://github.com/partsfoundry/byte_glob/pull/10) minted, and the `MatchOptions` fields `leading_dot` and `case` with their read methods, which [partsfoundry/byte_glob#14](https://github.com/partsfoundry/byte_glob/pull/14) built (2026-11-29 UTC).
3. The crate stays standalone, or its combine question has settled: met. [1134](../1134-byte-glob-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and a ruling of 2026-11-29 (UTC) covers each of its five one-way doors. Its item 3 follows 0.1.0 as an addition (the maintainer's provisional ruling of 2026-11-29 UTC).
4. The pre-release tag has soaked: open, on 5a. Judged against `v0.1.0-pre.2`, at `50817b4`. `v0.1.0-pre.1`, at `0df4760`, came before it. The crate has no release on crates.io. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Weekly run [47907346187](https://github.com/partsfoundry/byte_glob/actions/runs/47907346187) passed at `50817b4`, the tag's commit (2026-12-07 UTC).
   - 3, a green dry run: met. Release run [47753163950](https://github.com/partsfoundry/byte_glob/actions/runs/47753163950) at `50817b4` passed the version check and the release gate, and run [47753338307](https://github.com/partsfoundry/byte_glob/actions/runs/47753338307) made `v0.1.0-pre.2`.
   - 4, the stranger test dated: met. [partsfoundry/byte_glob#16](https://github.com/partsfoundry/byte_glob/pull/16) landed on `main` (merge `ba93dd1`, 2026-12-01 UTC). `docs/stranger-test.md` reads `Last run: 2026-12-01`, and `docs/stranger-test-run-2026-12-01.md` records the run: all seven proofs, one falsification patch, a fuzz run and 120 checks of the stranger's own, with no wrong answer from the crate. The `check` and `proofs` runs on `main` after the merge, [46635587499](https://github.com/partsfoundry/byte_glob/actions/runs/46635587499) and [46635587558](https://github.com/partsfoundry/byte_glob/actions/runs/46635587558), are green.
   - 5a, nife pinned at the tag: open. Every manifest in nife that names the crate pins it by `rev` at `5e580786338e`, version `0.1.0-pre.3`, and no `[patch]` names it. That is the commit of `v0.1.0-pre.3`, a later tag than the one judged here. Those pins are a `rev`, and [the condition](../../../notes/crate-move.md#the-soaks-five-end-conditions) asks for the release tag.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.2 --release-type minor`, on a fresh clone of `main` at `0cb220d`, passes 202 checks and fails none, no semver update required (2026-12-09 UTC). `main` differs from the tag in `.github/` and `.gitignore` only.
   - 5c, no proposed break: met. A ruling of 2026-11-29 (UTC) covers doors 1 to 5 of [1134](../1134-byte-glob-release-review.md), [partsfoundry/byte_glob#10](https://github.com/partsfoundry/byte_glob/pull/10) and [partsfoundry/byte_glob#13](https://github.com/partsfoundry/byte_glob/pull/13) built them, and no open issue or pull request proposes a break.

## The publish decision

`byte_glob` 0.1.0 is not published (ruled 2026-12-09 UTC), whatever the four conditions above read. It is the best in its narrow niche (`no_std`, no allocation, character classes, Kani proofs), and nife keeps it. The measured demand for a `no_std` matcher is small: `wildcard` draws about 0.8 million downloads per 90 days outside its one large dependent, `rama-utils`, and the others 620 to 64,100. Under fatal risk 8 each publish is a six-month attempt at uptake, and `byte_glob` is plumbing that tests none of nife's mechanisms. The question reopens when a stranger asks for the crate, a kernel or `no_std` project wants it, or a dependent like `rama` appears. The four conditions do not bring the publish go on their own.
