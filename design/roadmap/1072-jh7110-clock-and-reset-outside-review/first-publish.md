# First publish

An appendix to [the milestone](../1072-jh7110-clock-and-reset-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1072-jh7110-clock-and-reset-outside-review.md) reads BUILT.
2. The names stand ratified: met. The public names stand ratified ([1072](../1072-jh7110-clock-and-reset-outside-review.md) baseline), `POWER_MANAGEMENT_CHIP_BUS_BRING_UP` among them ([1072](../1072-jh7110-clock-and-reset-outside-review.md) decision 1).
3. The crate stays standalone, or its combine question has settled: open. [1212](../1212-jh7110-clock-and-reset-release-review.md), its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In partsfoundry/jh7110_clock_and_reset, the latest tag is `v0.1.0-pre.3`, at `627cf09`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [47906145547](https://github.com/partsfoundry/jh7110_clock_and_reset/actions/runs/47906145547), passed, and `script/check-settings` finds no drift.
   - 3, a green dry run: met. Release run [48107513392](https://github.com/partsfoundry/jh7110_clock_and_reset/actions/runs/48107513392) passed its gate, and the tag run [48107669012](https://github.com/partsfoundry/jh7110_clock_and_reset/actions/runs/48107669012) made `v0.1.0-pre.3`.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-26`.
   - 5a, nife pinned at the tag: met once nifeos/nife#4601 merges. It pins `v0.1.0-pre.3` at the tag commit `627cf09`.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 against `v0.1.0-pre.3` at `main` `627cf09`, the tag's own commit, passes 202 checks, no semver update required.
   - 5c, no proposed break: met. Every ruled door of [1212](../1212-jh7110-clock-and-reset-release-review.md) is built, and its open items P2-1, P2-2, P2-4 and P2-5 are additions that wait past 0.1.0.
