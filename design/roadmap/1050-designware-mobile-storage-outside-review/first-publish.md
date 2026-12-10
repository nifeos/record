---
crate: designware_mobile_storage
repository: partsfoundry/designware_mobile_storage
review: open
names: met
combine: met
soak: met
next: Decide whether milestone 1050 reads BUILT with its remaining board items open, then ask the architect for the publish go
---
# First publish

An appendix to [the milestone](../1050-designware-mobile-storage-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1050-designware-mobile-storage-outside-review.md#follow-on) reads PARTIAL. Its decision 5 held the first release for the board confirmation of P1-1 (the `CMD12` recovery) and P1-2 (busy durations against the deadline defaults), and radon gave both on 2026-12-09 (UTC) with `v0.1.0-pre.8`. The README names that commit ([#74](https://github.com/partsfoundry/designware_mobile_storage/pull/74), merge `aebed50`). Its [done-when appendix](done-when.md) also asks for a stranger run dated within the last 28 days, and `docs/stranger-test.md` now reads `Last run: 2026-12-10` ([#75](https://github.com/partsfoundry/designware_mobile_storage/pull/75), merge `e5c3c7d`; see condition 4). The appendix still lists the eMMC socket, hot removal and clock-assumption board items as open.
2. The names stand ratified: met. The architect ruled the interface shapes of [partsfoundry/designware_mobile_storage#43](https://github.com/partsfoundry/designware_mobile_storage/pull/43) and [#47](https://github.com/partsfoundry/designware_mobile_storage/pull/47) as built on 2026-12-01 (UTC). The architect ratified the error names of 1142's P0-2 on 2026-12-02 (UTC), and [#61](https://github.com/partsfoundry/designware_mobile_storage/pull/61) carries their renames. The architect ratified the names #43 minted on 2026-12-03 (UTC), and [#62](https://github.com/partsfoundry/designware_mobile_storage/pull/62) carries the two changes among them; #47 minted no public name. The architect ruled on 2026-12-03 (UTC) that the rest of the list stands ratified, so every public name of the crate stands ratified. The crate spells id as id in every name, inside expanded acronyms too. The specification spelling stays as a doc alias.
3. The crate stays standalone, or its combine question has settled: met. [1142](../1142-designware-mobile-storage-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT. The architect ruled its doors D1 to D9 on 2026-12-01 (UTC), every P0 and P1 finding is built, and P2-1, P2-2, P2-3 and P2-5 wait past 0.1.0 as additions.
4. The pre-release tag has soaked: met. Judged against `v0.1.0-pre.8` (`f3cf970`), at `main` `e5c3c7d`, which differs from the tag in the README and `docs/` only. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Run [48634003968](https://github.com/partsfoundry/designware_mobile_storage/actions/runs/48634003968), dispatched on 2026-12-10 (UTC) after the stranger run merged, passed every job at `e5c3c7d`, its `stranger cadence` among them.
   - 3, a green dry run: met. Release run [48641283966](https://github.com/partsfoundry/designware_mobile_storage/actions/runs/48641283966), at `e5c3c7d`, passed its gate and its rehearsal and made no tag. Its first attempt, [48637106697](https://github.com/partsfoundry/designware_mobile_storage/actions/runs/48637106697), passed the `stranger-recorded` step and stopped at the gate for want of a green full mutation run at the commit; [mutation run 48637236381](https://github.com/partsfoundry/designware_mobile_storage/actions/runs/48637236381) then passed.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-10`, the run of `aebed50` that [#75](https://github.com/partsfoundry/designware_mobile_storage/pull/75) (merge `e5c3c7d`) recorded. All 22 proof harnesses verified, and the run found two problems: the README listed warnings that no longer appear (fixed in #75) and the falsification patches had drifted from the source ([#76](https://github.com/partsfoundry/designware_mobile_storage/issues/76)).
   - 5a, nife pinned at the tag: met. nife pins `f3cf970`, the commit of `v0.1.0-pre.8`, and no `[patch]` names the crate.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.8 --release-type minor` passes 202 checks against `main` at `e5c3c7d`, and no check fails.
   - 5c, no proposed break: met. Each open finding of [1142](../1142-designware-mobile-storage-release-review.md) (P2-1, P2-2, P2-3 and P2-5) waits past 0.1.0 as an addition beside the present interface, and [1206](../1206-one-direct-memory-access-region-trait-for-the-drivers.md) adopts its shared trait through a blanket impl, which breaks no implementer. The one open issue, [#76](https://github.com/partsfoundry/designware_mobile_storage/issues/76), regenerates test patches and changes no interface.

## What holds the publish

The stranger run's date no longer holds it: the run is dated 2026-12-10 (UTC) and the weekly run after it is green. What remains is whether milestone 1050 reads BUILT. Its [done-when appendix](done-when.md) still lists board items as open (the eMMC socket, hot removal, the clock assumption), and the architect decides whether the first publish waits for them.
