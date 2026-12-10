---
crate: capability_table
repository: partsfoundry/capability_table
review: met
names: open
combine: met
soak: open
next: Run the weekly workflow and a dated stranger test against `v0.1.0-pre.3`, then judge the soak; the architect's names round waits for the publish go
---
# First publish

An appendix to [the milestone](../1081-capability-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1081-capability-outside-review.md) reads BUILT.
2. The names stand ratified: open. The maintainer ratified `Key` and `Error::StaleKey`, from [partsfoundry/capability_table#11](https://github.com/partsfoundry/capability_table/pull/11), and `Iter`, from [partsfoundry/capability_table#14](https://github.com/partsfoundry/capability_table/pull/14), provisionally on 2026-12-02 (UTC); [partsfoundry/capability_table#20](https://github.com/partsfoundry/capability_table/pull/20) states it in the crate. The architect's names round waits until the crate asks for the publish go. Items P0-5 and P0-6 of [1151](../1151-capability-table-release-review.md) read Done.
3. The crate stays standalone, or its combine question has settled: met. [1151](../1151-capability-table-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT: a ruling of 2026-12-09 (UTC) chose option B for P2-3, built in [partsfoundry/capability_table#27](https://github.com/partsfoundry/capability_table/pull/27).
4. The pre-release tag has soaked: open, on 2 and 4. Judged against `v0.1.0-pre.3`, which names `2046879`; [release run 48272288949](https://github.com/partsfoundry/capability_table/actions/runs/48272288949) cut it. [#27](https://github.com/partsfoundry/capability_table/pull/27) changed what `get` returns, so the soak restarted at this tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest weekly run that has finished, [47907329900](https://github.com/partsfoundry/capability_table/actions/runs/47907329900), passed on `main` at `33427f5`, before the tag. A run dispatched on `main` at `2046879`, the tag's commit, is [48609135567](https://github.com/partsfoundry/capability_table/actions/runs/48609135567); this condition reads met once it passes.
   - 3, a green dry run: met. [Release run 48272054879](https://github.com/partsfoundry/capability_table/actions/runs/48272054879) on `main` at `2046879`, a dry run, passed the release gate and packaged the crate; it cut no tag. Run 48272288949 made `v0.1.0-pre.3`.
   - 4, the stranger test dated: open. `docs/stranger-test.md` reads `Last run: 2026-12-01`, and `docs/stranger-test-run-2026-12-01.md` records a run of the crate before #27 changed what `get` returns ([partsfoundry/capability_table#15](https://github.com/partsfoundry/capability_table/pull/15) landed it).
   - 5a, nife pinned at the tag: met. [nifeos/nife#4642](https://github.com/nifeos/nife/pull/4642) pins `kernel`, the only consumer, at `v0.1.0-pre.3`'s commit `2046879`, and no `[patch]` names the crate.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.3` and `--release-type minor`, run at `2046879`, the tag's own commit, passes 202 checks and fails none, no semver update required (2026-12-10 UTC).
   - 5c, no proposed break: met. `v0.1.0-pre.2` carried P2-4's break, and `v0.1.0-pre.3` carries P2-3's ([1151](../1151-capability-table-release-review.md)). The key keeps its 16-bit index and 48-bit generation: finding 1 of [1126](../1126-moho-design-review.md) rules word 0 of a system call's answer only a status. Step 11 of milestone 1128 (the Moho review's rulings: the order in which they land) answers a whole key in word 1, in Moho 2.0.
