# First publish

An appendix to [the milestone](../1111-usb-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1111-usb-outside-review.md) reads BUILT.
2. The names stand ratified: met. [1148](../1148-universal-serial-bus-release-review.md#one-way-doors) ratifies `DescriptorError` and the names of [partsfoundry/universal_serial_bus#6](https://github.com/partsfoundry/universal_serial_bus/pull/6), among them `KeyChange` and `RequestType` (2026-11-29 UTC). The open pull request that removes the raw bit masks brings no new name.
3. The crate stays standalone, or its combine question has settled: met. [1148](../1148-universal-serial-bus-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and a ruling of 2026-11-29 (UTC) covers each of its seven one-way doors.
4. The pre-release tag has soaked: open. In partsfoundry/universal_serial_bus, the repository has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [45240327468](https://github.com/partsfoundry/universal_serial_bus/actions/runs/45240327468), failed on stranger cadence and template-release lag.
   - 3, a green dry run: open. The repository has no release run.
   - 4, the stranger test dated: open. `docs/stranger-test.md` prints no date.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin an untagged `rev` of the package, as `usb`.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: met. A ruling of 2026-11-29 (UTC) covers the seven doors of [1148](../1148-universal-serial-bus-release-review.md), and no open issue, milestone or BUGS entry proposes a break.
