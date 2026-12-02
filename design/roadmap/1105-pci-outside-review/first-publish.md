# First publish

An appendix to [the milestone](../1105-pci-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1105-pci-outside-review.md) reads PARTIAL.
2. The names stand ratified: met. Every `Name:` block in the crate reads ratified (ruled 2026-11-20 UTC, [1105](../1105-pci-outside-review.md) item P1-5).
3. The crate stays standalone, or its combine question has settled: open. [1211](../1211-pci-configuration-space-release-review.md), its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space), is PARTIAL.
4. The pre-release tag has soaked: open. In partsfoundry/pci_configuration_space, the repository has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [46497187383](https://github.com/partsfoundry/pci_configuration_space/actions/runs/46497187383), failed on stranger cadence and settings drift.
   - 3, a green dry run: open. The repository has no release run.
   - 4, the stranger test dated: met when [partsfoundry/pci_configuration_space#5](https://github.com/partsfoundry/pci_configuration_space/pull/5)
     merges. It sets `Last run: 2026-12-01` in `docs/stranger-test.md`. That run, at `2eb2a64`
     before any tag, passed with no false claim found. The same pull request fills the README and
     rustdoc gaps it found. Its appendix lists four interface questions for the maintainers.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin an untagged `rev`.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: open. The open interface findings of [1211](../1211-pci-configuration-space-release-review.md) propose breaks.
