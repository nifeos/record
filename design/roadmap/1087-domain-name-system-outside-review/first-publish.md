# First publish

An appendix to [the milestone](../1087-domain-name-system-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1087-domain-name-system-outside-review.md) reads BUILT, and every item of the review stands DONE.
2. The names stand ratified: met. Every public name stands ratified (ruled 2026-11-16 UTC, [1087](../1087-domain-name-system-outside-review.md) item 1, and 2026-11-29 UTC, [1136](../1136-domain-name-system-release-review.md#one-way-doors) for the names [partsfoundry/domain_name_system#14](https://github.com/partsfoundry/domain_name_system/pull/14) built), and no open pull request brings a new one.
3. The crate stays standalone, or its combine question has settled: met. [1136](../1136-domain-name-system-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and a ruling of 2026-11-29 (UTC) covers each of its five one-way doors.
4. The pre-release tag has soaked: met. In partsfoundry/domain_name_system, the latest tag is `v0.1.0-pre.2`, at `e6f92511`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [46497409867](https://github.com/partsfoundry/domain_name_system/actions/runs/46497409867), passed at `e6f92511`, its `stranger cadence` job included.
   - 3, a green dry run: met. Release run [46317008779](https://github.com/partsfoundry/domain_name_system/actions/runs/46317008779) at `e6f92511` passed its gate and its rehearsal and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-20`, which is inside the 28 days its cadence rule allows, and the weekly `stranger cadence` job passes. A fresh run is due only when that window ends.
   - 5a, nife pinned at the tag: met. The nifeos/nife manifests (`components/Cargo.toml` and `crates/domain_name_resolution_contract`) pin `v0.1.0-pre.2` at `e6f92511`, with no `[patch]` naming the crate.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.2` (the tag, at `e6f92511`) and `--release-type minor`, run at `main` `a6644cdd`, passes 202 checks, no semver update required. `main` differs from the tag only in `.github/workflows`.
   - 5c, no proposed break: met. No open issue or pull request in either organization names the crate, and it has no `BUGS` file. No unbuilt milestone proposes a break: the doors of [1136](../1136-domain-name-system-release-review.md) carry rulings.
