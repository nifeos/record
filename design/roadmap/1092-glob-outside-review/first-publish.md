# First publish

An appendix to [the milestone](../1092-glob-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1092-glob-outside-review.md) reads BUILT.
2. The names stand ratified: met. [1134](../1134-byte-glob-release-review.md#one-way-doors) ratifies `MatchOutcome`, which [partsfoundry/byte_glob#13](https://github.com/partsfoundry/byte_glob/pull/13) built, the names [partsfoundry/byte_glob#10](https://github.com/partsfoundry/byte_glob/pull/10) minted, and the `MatchOptions` fields `leading_dot` and `case` with their read methods, which [partsfoundry/byte_glob#14](https://github.com/partsfoundry/byte_glob/pull/14) built (2026-11-29 UTC).
3. The crate stays standalone, or its combine question has settled: met. [1134](../1134-byte-glob-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and a ruling of 2026-11-29 (UTC) covers each of its five one-way doors. Its item 3 follows 0.1.0 as an addition (the maintainer's provisional ruling of 2026-11-29 UTC).
4. The pre-release tag has soaked: open. In partsfoundry/byte_glob, the repository has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [45240797284](https://github.com/partsfoundry/byte_glob/actions/runs/45240797284), failed on stranger cadence and settings drift.
   - 3, a green dry run: open. The repository has no release run.
   - 4, the stranger test dated: open. The first stranger run, on 2026-12-01 against `main` at `153bf2c`, passed. The stranger built and tested the crate, built it for bare metal, ran all seven proofs, one falsification patch and a fuzz run, and made 120 checks of its own, with no wrong answer from the crate. It found twelve gaps in the README and rustdoc, among them a minimum Rust version higher than the crate needs. [partsfoundry/byte_glob#16](https://github.com/partsfoundry/byte_glob/pull/16) fixes all twelve, lowers the minimum to Rust 1.85, sets `docs/stranger-test.md` to `Last run: 2026-12-01` and adds the run's record; the condition holds once it lands on `main`.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin an untagged `rev`.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: met. A ruling of 2026-11-29 (UTC) covers doors 1 to 5 of [1134](../1134-byte-glob-release-review.md), [partsfoundry/byte_glob#10](https://github.com/partsfoundry/byte_glob/pull/10) and [partsfoundry/byte_glob#13](https://github.com/partsfoundry/byte_glob/pull/13) built them, and no open pull request proposes a break.
