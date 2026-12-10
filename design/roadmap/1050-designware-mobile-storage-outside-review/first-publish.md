---
crate: designware_mobile_storage
repository: partsfoundry/designware_mobile_storage
review: open
names: met
combine: met
soak: met
next: A fresh stranger-test run of designware_mobile_storage, then a green weekly run, and milestone 1050 reads BUILT
---
# First publish

An appendix to [the milestone](../1050-designware-mobile-storage-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1050-designware-mobile-storage-outside-review.md#follow-on) reads PARTIAL. Its decision 5 held the first release for the board confirmation of P1-1 (the `CMD12` recovery) and P1-2 (busy durations against the deadline defaults); radon gave both on 2026-12-09 (UTC) with `v0.1.0-pre.8`, and the README names that commit ([#74](https://github.com/partsfoundry/designware_mobile_storage/pull/74), merge `aebed50`). Its [done-when appendix](done-when.md) also asks for a stranger run dated within the last 28 days, and `docs/stranger-test.md` reads `Last run: 2026-11-11`.
2. The names stand ratified: met. The architect ruled the interface shapes of [partsfoundry/designware_mobile_storage#43](https://github.com/partsfoundry/designware_mobile_storage/pull/43) and [#47](https://github.com/partsfoundry/designware_mobile_storage/pull/47) as built on 2026-12-01 (UTC). The architect ratified the error names of 1142's P0-2 on 2026-12-02 (UTC), and [#61](https://github.com/partsfoundry/designware_mobile_storage/pull/61) carries their renames. The architect ratified the names #43 minted on 2026-12-03 (UTC), and [#62](https://github.com/partsfoundry/designware_mobile_storage/pull/62) carries the two changes among them; #47 minted no public name. The architect ruled on 2026-12-03 (UTC) that the rest of the list stands ratified, so every public name of the crate stands ratified. The crate spells id as id in every name, inside expanded acronyms too. The specification spelling stays as a doc alias.
3. The crate stays standalone, or its combine question has settled: met. [1142](../1142-designware-mobile-storage-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT. The architect ruled its doors D1 to D9 on 2026-12-01 (UTC), every P0 and P1 finding is built, and P2-1, P2-2, P2-3 and P2-5 wait past 0.1.0 as additions.
4. The pre-release tag has soaked: met. Judged against `v0.1.0-pre.7`, at `6d49d7b3`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [47023990652](https://github.com/partsfoundry/designware_mobile_storage/actions/runs/47023990652), passed at `af0cb437`, the commit of the tag before.
   - 3, a green dry run: met. Release run [47198600465](https://github.com/partsfoundry/designware_mobile_storage/actions/runs/47198600465), at `6d49d7b3`, passed its gate and made no tag. Run [47198776670](https://github.com/partsfoundry/designware_mobile_storage/actions/runs/47198776670) made the tag there.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-11`.
   - 5a, nife pinned at the tag: met. [nifeos/nife#4497](https://github.com/nifeos/nife/pull/4497) (merge `25d8c19745`) pins every nifeos/nife manifest at the tag commit `6d49d7b3`, and no `[patch]` names the crate.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.7 --release-type minor` passes 202 checks against `main` at `ceb3226`, and no check fails. The commits after `ceb3226` change workflow and mutation-exemption files only.
   - 5c, no proposed break: met. Each open finding of [1142](../1142-designware-mobile-storage-release-review.md) (P2-1, P2-2, P2-3 and P2-5) waits past 0.1.0 as an addition beside the present interface, and [1206](../1206-one-direct-memory-access-region-trait-for-the-drivers.md) adopts its shared trait through a blanket impl, which breaks no implementer. The repository has no open issue or pull request.

## What holds the publish

The stranger run's date. The board confirmation that decision 5 of [the milestone](../1050-designware-mobile-storage-outside-review.md) waited for has run, and 1142 reads BUILT. The milestone's done-when appendix asks for a stranger run within the last 28 days, and the last one ran on 2026-11-11 (UTC). A fresh run, recorded in `docs/stranger-test.md`, and a green `weekly` after it let the milestone read BUILT.
