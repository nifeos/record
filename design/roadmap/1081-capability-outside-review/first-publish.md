---
crate: capability_table
repository: partsfoundry/capability_table
review: met
names: met
combine: met
soak: met
next: None for the first publish. The crate is on crates.io
---
# First publish

An appendix to [the milestone](../1081-capability-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1081-capability-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect ruled on 2026-12-07 (UTC), option A, in the names round of [1151](../1151-capability-table-release-review.md): `Key` and `Error::StaleKey` stand ratified, and `Iter` stands under the rule that the crate takes a standard-library name as it is. The ruling set aside option B, `EntryName` and `StaleName`, and option C, `Handle` and `StaleHandle`. Items P0-5 and P0-6 of [1151](../1151-capability-table-release-review.md) read Done, and [partsfoundry/capability_table#24](https://github.com/partsfoundry/capability_table/pull/24) states it in the crate. [partsfoundry/capability_table#27](https://github.com/partsfoundry/capability_table/pull/27), the P2-3 option B of 2026-12-09 (UTC), changed what `get` returns and what `Iter` yields and added no public name, and no open pull request brings one.
3. The crate stays standalone, or its combine question has settled: met. [1151](../1151-capability-table-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT: a ruling of 2026-12-09 (UTC) chose option B for P2-3, built in [partsfoundry/capability_table#27](https://github.com/partsfoundry/capability_table/pull/27).
4. The pre-release tag has soaked: met. Judged against `v0.1.0-pre.3`, which names `2046879`; [release run 48272288949](https://github.com/partsfoundry/capability_table/actions/runs/48272288949) cut it. [#27](https://github.com/partsfoundry/capability_table/pull/27) changed what `get` returns, so the soak restarted at this tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. [Run 48609135567](https://github.com/partsfoundry/capability_table/actions/runs/48609135567), dispatched on `main` at `2046879`, the tag's commit, passed on 2026-12-10 (UTC).
   - 3, a green dry run: met. [Release run 48272054879](https://github.com/partsfoundry/capability_table/actions/runs/48272054879) on `main` at `2046879`, a dry run, passed the release gate and packaged the crate; it cut no tag. Run 48272288949 made `v0.1.0-pre.3`.
   - 4, the stranger test dated: met. A fresh stranger ran it against `v0.1.0-pre.3` at `2046879` on 2026-12-10 (UTC): it built the crate, ran the tests and all fourteen proofs, and wrote a program from the README alone. It found eight documentation gaps and no code defect; [partsfoundry/capability_table@8da742f](https://github.com/partsfoundry/capability_table/commit/8da742f53ddc8ee4af3a981cce4fc8917aff1750) ([#28](https://github.com/partsfoundry/capability_table/pull/28)) fixed them and sets `Last run: 2026-12-10` in `docs/stranger-test.md`.
   - 5a, nife pinned at the tag: met. [nifeos/nife#4642](https://github.com/nifeos/nife/pull/4642) pins `kernel`, the only consumer, at `v0.1.0-pre.3`'s commit `2046879`, and no `[patch]` names the crate.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.3` and `--release-type minor`, run at `2046879`, the tag's own commit, passes 202 checks and fails none, no semver update required (2026-12-10 UTC).
   - 5c, no proposed break: met. `v0.1.0-pre.2` carried P2-4's break, and `v0.1.0-pre.3` carries P2-3's ([1151](../1151-capability-table-release-review.md)). The key keeps its 16-bit index and 48-bit generation: finding 1 of [1126](../1126-moho-design-review.md) rules word 0 of a system call's answer only a status. Step 11 of milestone 1128 (the Moho review's rulings: the order in which they land) answers a whole key in word 1, in Moho 2.0.

## The publish go

The architect gave the go on 2026-12-12 (UTC), option A: publish 0.1.0 now, without waiting for the fuzz target ([partsfoundry/capability_table#33](https://github.com/partsfoundry/capability_table/issues/33)). Step 16 of [the runbook](../../../notes/crate-move.md#publication-and-consumption-by-version) is in [partsfoundry/capability_table#36](https://github.com/partsfoundry/capability_table/pull/36), which sets the version to 0.1.0 and removes `publish = false` and `allow-unpublished: true`, and in [nifeos/nife#4798](https://github.com/nifeos/nife/pull/4798), which puts the crate on the publish allowlist.

## Published

The crate is on crates.io at 0.1.0, published on 2026-12-12 (UTC) with the first-publish token.
`github:partsfoundry:crate-maintainers` is its owner beside calef. nife consumed 0.1.0 by version ([nifeos/nife#4948](https://github.com/nifeos/nife/pull/4948)), and now pins `v0.2.0-pre.1` by tag for the soak of 0.2.0 ([partsfoundry/capability_table#55](https://github.com/partsfoundry/capability_table/issues/55)).
Step 19 of [the crate move](../../../notes/crate-move.md) is done: crates.io requires trusted publishing for the crate, and the repository's `crates-io` environment no longer holds the first-publish token (checked 2026-12-20 UTC, [partsfoundry/capability_table#53](https://github.com/partsfoundry/capability_table/issues/53)).
