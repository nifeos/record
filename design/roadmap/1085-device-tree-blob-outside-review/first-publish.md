---
crate: device_tree_blob
repository: partsfoundry/device_tree_blob
review: met
names: met
combine: met
soak: met
next: Ask the architect for the publish go
---
# First publish

An appendix to [the milestone](../1085-device-tree-blob-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1085-device-tree-blob-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect ratified the names of [partsfoundry/device_tree_blob#7](https://github.com/partsfoundry/device_tree_blob/pull/7) on 2026-11-29 (UTC) and the error names that [partsfoundry/device_tree_blob#10](https://github.com/partsfoundry/device_tree_blob/pull/10) added under decision 0329 on 2026-12-01 (UTC). The names round of 2026-12-08 (UTC) ratified the PCI `ranges` decoder's names, built in [partsfoundry/device_tree_blob#24](https://github.com/partsfoundry/device_tree_blob/pull/24) and carried by `v0.1.0-pre.2`, as the *Names* section of [1144](../1144-device-tree-blob-release-review.md#names) records.
3. The crate stays standalone, or its combine question has settled: met. [1144](../1144-device-tree-blob-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and the architect ruled D1 to D6.
4. The pre-release tag has soaked: met. Judged against `v0.1.0-pre.2`, at `f6b5b85`; it carries the PCI `ranges` decoder that [1211](../1211-pci-configuration-space-release-review.md)'s D9 moved here. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Weekly run [47907209530](https://github.com/partsfoundry/device_tree_blob/actions/runs/47907209530) passed at `a3fce9d` (2026-12-07 UTC).
   - 3, a green dry run: met. Release run [48108355715](https://github.com/partsfoundry/device_tree_blob/actions/runs/48108355715) passed at `f6b5b85`, and run [48112179944](https://github.com/partsfoundry/device_tree_blob/actions/runs/48112179944) made `v0.1.0-pre.2`.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-01`.
   - 5a, nife pinned at the tag: met. The nifeos/nife manifests pin `v0.1.0-pre.2` at `f6b5b85`.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.2 --release-type minor`, on a fresh clone of `main` at `f6b5b85`, the tag's own commit, passes 202 checks and fails none, no semver update required (2026-12-09 UTC).
   - 5c, no proposed break: met. `Region::start` stays `u64`, by a provisional maintainer ruling of 2026-12-04 (UTC) that milestone [1194](../1194-typing-mmio-register-addresses.md) (MMIO register addresses stop being bare `u64`) records: the start is an address on the parent bus, and a driver types it after translation through `ranges`. Every finding of [1144](../1144-device-tree-blob-release-review.md) reads Done, and no open issue or pull request proposes a break.
