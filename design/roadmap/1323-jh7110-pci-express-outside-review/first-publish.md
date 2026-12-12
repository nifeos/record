---
crate: jh7110_pci_express
repository: partsfoundry/jh7110_pci_express
review: open
names: open
combine: open
soak: open
next: Merge partsfoundry/jh7110_pci_express#3 so the full mutation run turns green, then close the P1 items of milestone 1323
hold_dependency: ../1105-pci-outside-review/first-publish.md
---
# First publish

An appendix to [the milestone](../1323-jh7110-pci-express-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1323-jh7110-pci-express-outside-review.md) reads PARTIAL.
2. The names stand ratified: open. The crate's names are provisional, and items 7 and 8 of the milestone wait for the names round at the first publish.
3. The crate stays standalone, or its combine question has settled: open. No release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) exists for the crate yet.
4. The pre-release tag has soaked: open. The crate has no tag. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: open. nife's `kernel` and `machine_discovery` manifests still name the crate by path (read 2026-12-12 UTC at nifeos/nife main).
   - 2, the weekly workflow green: open. Not judged before a tag.
   - 3, a green dry run: open. `cargo publish --dry-run` fails while `pci_configuration_space` is off crates.io.
   - 4, the stranger test dated: open. `docs/stranger-test.md` reads `Last run: none`.
   - 5a, nife pinned at the tag: open. No tag to pin.
   - 5b, the semver check against the tag: open. No tag to check against.
   - 5c, no proposed break: open. The open decision of [the milestone](../1323-jh7110-pci-express-outside-review.md#open-decisions) proposes a new return type for `configure`.

## What holds the publish

The crate depends on `pci_configuration_space`, which has yet to publish: [its first-publish appendix](../1105-pci-outside-review/first-publish.md) reads review open.
