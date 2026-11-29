# First publish

An appendix to [the milestone](../1111-usb-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1111-usb-outside-review.md) reads BUILT.
2. The names stand ratified: open. `DescriptorError` is provisional ([partsfoundry/universal_serial_bus#10](https://github.com/partsfoundry/universal_serial_bus/pull/10)).
3. The crate stays standalone, or its combine question has settled: open. [1148](../1148-universal-serial-bus-release-review.md) reads BUILT, but its seven one-way doors, built as recommended in [partsfoundry/universal_serial_bus#6](https://github.com/partsfoundry/universal_serial_bus/pull/6), wait on a ruling.
4. The pre-release tag has soaked: open. In partsfoundry/universal_serial_bus, the repository has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [45240327468](https://github.com/partsfoundry/universal_serial_bus/actions/runs/45240327468), failed on stranger cadence and template-release lag.
   - 3, a green dry run: open. The repository has no release run.
   - 4, the stranger test dated: open. `docs/stranger-test.md` prints no date.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin an untagged `rev` of the package, as `usb`.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: met. [1148](../1148-universal-serial-bus-release-review.md) reads BUILT, and no open issue, milestone or BUGS entry proposes a break.
