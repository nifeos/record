---
crate: capability_table
repository: partsfoundry/capability_table
review: met
names: open
combine: met
soak: open
next: Tag 0.1.0-pre.3 and move nife's pin to it
---
# First publish

An appendix to [the milestone](../1081-capability-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1081-capability-outside-review.md) reads BUILT.
2. The names stand ratified: open. The maintainer ratified `Key` and `Error::StaleKey`, from [partsfoundry/capability_table#11](https://github.com/partsfoundry/capability_table/pull/11), and `Iter`, from [partsfoundry/capability_table#14](https://github.com/partsfoundry/capability_table/pull/14), provisionally on 2026-12-02 (UTC); [partsfoundry/capability_table#20](https://github.com/partsfoundry/capability_table/pull/20) states it in the crate. The architect's names round waits until the crate asks for the publish go. Items P0-5 and P0-6 of [1151](../1151-capability-table-release-review.md) read Done.
3. The crate stays standalone, or its combine question has settled: met. [1151](../1151-capability-table-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT: a ruling of 2026-12-09 (UTC) chose option B for P2-3, built in [partsfoundry/capability_table#27](https://github.com/partsfoundry/capability_table/pull/27).
4. The pre-release tag has soaked: open, on 5a and 5b. Judged against `v0.1.0-pre.2`, which names `c7417e5`; [release run 47142697768](https://github.com/partsfoundry/capability_table/actions/runs/47142697768) cut it. [#27](https://github.com/partsfoundry/capability_table/pull/27) set the manifest to `0.1.0-pre.3` and changes what `get` returns, so the soak restarts at the next tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. [Weekly run 47143058486](https://github.com/partsfoundry/capability_table/actions/runs/47143058486), dispatched on `main` at `c7417e5`, the tag's commit, passed every job, stranger cadence and settings drift included.
   - 3, a green dry run: met. [Release run 47142448384](https://github.com/partsfoundry/capability_table/actions/runs/47142448384) on `main` at `c7417e5`, a dry run, passed the release gate and packaged the crate; it cut no tag. [partsfoundry/capability_table#23](https://github.com/partsfoundry/capability_table/pull/23) set the version to `0.1.0-pre.2`.
   - 4, the stranger test dated: met. [partsfoundry/capability_table#15](https://github.com/partsfoundry/capability_table/pull/15) landed on `main` (merge `103a191`, 2026-12-02 UTC). `docs/stranger-test.md` reads `Last run: 2026-12-01`, and `docs/stranger-test-run-2026-12-01.md` records the run: all fourteen proofs, one falsification patch and 108 checks of the stranger's own, one of which found a wrong size in the rustdoc. The pull request fixed fourteen of the sixteen gaps the run found and says why the other two need no change.
   - 5a, nife pinned at the tag: open. [nifeos/nife#4480](https://github.com/nifeos/nife/pull/4480) pins `kernel`, the only consumer, at `v0.1.0-pre.2`'s commit, and no `[patch]` names the crate; `main` has moved past it by #27's break.
   - 5b, the semver check against the tag: open. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.2` and `--release-type minor` passed 202 checks at `c7417e5`, the tag's own commit; #27 breaks `v0.1.0-pre.2`, so the check waits on `v0.1.0-pre.3`.
   - 5c, no proposed break: met. `v0.1.0-pre.2` carries P2-4's break, and #27 carries P2-3's ([1151](../1151-capability-table-release-review.md)). The key keeps its 16-bit index and 48-bit generation: finding 1 of [1126](../1126-moho-design-review.md) rules word 0 of a system call's answer only a status. Step 11 of milestone 1128 (the Moho review's rulings: the order in which they land) answers a whole key in word 1, in Moho 2.0.
