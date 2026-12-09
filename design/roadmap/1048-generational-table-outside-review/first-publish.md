---
crate: generational_table
repository: partsfoundry/generational_table
review: met
names: met
combine: met
soak: met
next: None. The crate is on crates.io
---
# First publish

An appendix to [the milestone](../1048-generational-table-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1048-generational-table-outside-review.md) reads BUILT. Every finding stands Done except items 1, 3 and 13, which only the release pull request can make, and [the publishing rule](../../../notes/first-publish.md#how-the-conditions-are-read) reads those as part of publish step 16 (the maintainers' provisional ruling, 2026-11-30 UTC; a two-way door).
2. The names stand ratified: met. The eight names [partsfoundry/generational_table#29](https://github.com/partsfoundry/generational_table/pull/29) added and the error names [partsfoundry/generational_table#33](https://github.com/partsfoundry/generational_table/pull/33) added stand ratified (2026-11-29 UTC, [1135](../1135-generational-table-release-review.md)), and no open pull request brings a new one.
3. The crate stays standalone, or its combine question has settled: met. [1135](../1135-generational-table-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and rulings cover each one-way door (decision 0329 for door 1, 2026-11-29 UTC for doors 2 to 4).
4. The pre-release tag has soaked: met. Judged before the first publish against `v0.1.0-pre.7`, at `bbf46ac4`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [46497096216](https://github.com/partsfoundry/generational_table/actions/runs/46497096216), passed at `bbf46ac4`.
   - 3, a green dry run: met. Release run [46329141829](https://github.com/partsfoundry/generational_table/actions/runs/46329141829) at `bbf46ac4` passed its gate and its rehearsal and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-30`; that run, at `v0.1.0-pre.7`, passed, and [partsfoundry/generational_table#37](https://github.com/partsfoundry/generational_table/pull/37) recorded it.
   - 5a, nife pinned at the tag: met. The nifeos/nife manifests pin `v0.1.0-pre.7` at `bbf46ac4`, with no `[patch]`; [nifeos/nife#4236](https://github.com/nifeos/nife/pull/4236) moved it.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.7` (the tag, at `bbf46ac4`) and `--release-type minor`, run at `main` `bbf46ac4`, passes 202 checks, no semver update required.
   - 5c, no proposed break: met. No open issue in either organization names the crate, and its `BUGS` proposes no break. No unbuilt milestone proposes one: the doors of [1135](../1135-generational-table-release-review.md) carry rulings, and item 7 reads Will not fix.

## Published

The crate is on crates.io at 0.1.0, from the tag `v0.1.0` of `partsfoundry/generational_table`
at `8f85f90c`. `github:partsfoundry:crate-maintainers` is its owner. nife consumes it by version:
its `kernel` and `crates/memory_regions` manifests state `generational_table = "0.1.0"`, and
`Cargo.lock` records the registry checksum. calef bound the trusted publisher to `partsfoundry/generational_table` (workflow `release.yml`,
environment `crates-io`), deleted and revoked the first-publish token, and the `crates-io`
environment holds no secrets (runbook step 19).

## Later releases

0.2.0 is on crates.io: the handle is a key ([partsfoundry/generational_table#42](https://github.com/partsfoundry/generational_table/pull/42), tag `v0.2.0` at `b885c2a`), and nife requires `"0.2.0"` since nifeos/nife@7429f42fe5e108c9b5f88d54d7d484cd29b14090. 0.2.1 is on crates.io too: `drain` and `extract_if` ([partsfoundry/generational_table#44](https://github.com/partsfoundry/generational_table/pull/44), tag `v0.2.1` at `454e2b4`).
