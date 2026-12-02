# First publish

An appendix to [the milestone](../1072-jh7110-clock-and-reset-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1072-jh7110-clock-and-reset-outside-review.md) reads BUILT.
2. The names stand ratified: met. The public names stand ratified ([1072](../1072-jh7110-clock-and-reset-outside-review.md) baseline), `POWER_MANAGEMENT_CHIP_BUS_BRING_UP` among them ([1072](../1072-jh7110-clock-and-reset-outside-review.md) decision 1).
3. The crate stays standalone, or its combine question has settled: open. [1212](../1212-jh7110-clock-and-reset-release-review.md), its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In partsfoundry/jh7110_clock_and_reset, the latest tag is `v0.1.0-pre.1`, at `29ef3bb8`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [46496957134](https://github.com/partsfoundry/jh7110_clock_and_reset/actions/runs/46496957134), failed on settings drift.
   - 3, a green dry run: met. Release run [45888388621](https://github.com/partsfoundry/jh7110_clock_and_reset/actions/runs/45888388621) passed its gate and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-26`.
   - 5a, nife pinned at the tag: met. The nifeos/nife manifests pin `v0.1.0-pre.1` at the tag commit `29ef3bb8`.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 against `v0.1.0-pre.1` at `main` `9ba6446e` passes 202 checks, no semver update required.
   - 5c, no proposed break: open. The open interface findings of [1212](../1212-jh7110-clock-and-reset-release-review.md) propose breaks.
