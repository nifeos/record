---
crate: device_tree_blob
repository: partsfoundry/device_tree_blob
review: met
names: open
combine: met
soak: open
next: Rule the two provisional names of `ReadOptions`, then judge the soak against `v0.1.0-pre.5` once nife pins it
---
# First publish

An appendix to [the milestone](../1085-device-tree-blob-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

The crate stands at `v0.1.0-pre.5`, at `57245c3`. Its public types are `DeviceTreeBlob`, `Node` and its iterators (`Nodes`, `Children`, `Properties`, `CompatibleNodes`), `Property`, `Region`, `BusAddress`, `BusRegion`, `MissingCellCounts`, `ReadOptions`, `Error` and `ErrorKind`, and the PCI `ranges` decoder (`PciRanges`, `PciRange`, `PciAddressSpace`, `PciBusAddressHighCell`).

A `Region` is a span of the root's address space, with a `u64` start. A register lookup hands out a `BusRegion`, whose start is a `BusAddress` on the bus the node sits on, and `Node::translate_to_root` follows every `ranges` up to the root and returns a `Region`. `from_bytes` reads `MissingCellCounts::Strict`, and `from_bytes_with_options` takes a `ReadOptions` for `Inherited` or `SpecificationDefaults`.

`ErrorKind` is `#[non_exhaustive]`: `BadMagic`, `UnsupportedVersion`, `Truncated`, `BadValue`, `BadToken`, `BufferTooSmall`, `BadStructure`, `TooDeep`, `TooLarge`, `RegionOverflow`, `BadLayout`, `Untranslatable` and `AmbiguousCellCounts`.

1. The outside review has closed: met. [The milestone](../1085-device-tree-blob-outside-review.md) reads BUILT.
2. The names stand ratified: open. The architect ratified the names of [partsfoundry/device_tree_blob#7](https://github.com/partsfoundry/device_tree_blob/pull/7) on 2026-11-29 (UTC) and the error names that [partsfoundry/device_tree_blob#10](https://github.com/partsfoundry/device_tree_blob/pull/10) added under decision 0329 on 2026-12-01 (UTC). The names round of 2026-12-08 (UTC) ratified the PCI `ranges` decoder's names, built in [partsfoundry/device_tree_blob#24](https://github.com/partsfoundry/device_tree_blob/pull/24). The architect ratified `ErrorKind::BadLayout` and the field `version` of `ErrorKind::UnsupportedVersion` on 2026-12-09 (UTC). The same day the architect ratified the names that [partsfoundry/device_tree_blob#29](https://github.com/partsfoundry/device_tree_blob/pull/29) put to a ruling: `CompatibleNodes`, `BusAddress::untranslated`, the widened `ErrorKind::Untranslatable`, and the removal of `node_register_regions_compatible`. The same day the architect ratified the names of the missing-cell-counts mode built in [partsfoundry/device_tree_blob#30](https://github.com/partsfoundry/device_tree_blob/pull/30): `MissingCellCounts` with `Strict`, `Inherited` and `SpecificationDefaults`, `ReadOptions`, `DeviceTreeBlob::from_bytes_with_options`, and `ErrorKind::AmbiguousCellCounts`. Two names are provisional until ruled: the `ReadOptions` setter `missing_cell_counts` and its getter `missing_cell_counts_mode`. The record holds no ruling for `BusAddress`, `BusRegion`, `DeviceTreeBlob::find_compatible`, `Node::register_regions` and `Node::translate_to_root`, which [#29](https://github.com/partsfoundry/device_tree_blob/pull/29) built, so those need a ratification as built or a rename before the publish go. The *Names* section of [1144](../1144-device-tree-blob-release-review.md#names) records every round through `v0.1.0-pre.5`.
3. The crate stays standalone, or its combine question has settled: met. [1144](../1144-device-tree-blob-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and the architect ruled D1 to D6.
4. The pre-release tag has soaked: open. `v0.1.0-pre.5`, at `57245c3`, carries the typed `reg` start, so every condition below judges it afresh. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest weekly run, [48288224013](https://github.com/partsfoundry/device_tree_blob/actions/runs/48288224013), passed on `main` at `ca97147`, before the tag; the next run is the one to read.
   - 3, a green dry run: met. Release run [48403995254](https://github.com/partsfoundry/device_tree_blob/actions/runs/48403995254) rehearsed the package at `57245c3` and passed, and run [48404188144](https://github.com/partsfoundry/device_tree_blob/actions/runs/48404188144) made `v0.1.0-pre.5`.
   - 4, the stranger test dated: open. `docs/stranger-test.md` reads `Last run: 2026-12-01`, which names the crate at `v0.1.0-pre.4`, before the typed start and the mode.
   - 5a, nife pinned at the tag: open. The nifeos/nife manifests pin `v0.1.0-pre.4` at `40d36eb`. The bump is a nife pull request, and it moves callers off `node_register_regions_compatible` and onto `BusRegion`.
   - 5b, the semver check against the tag: open. The baseline is `v0.1.0-pre.5`, and the check runs on a `main` that has moved past it.
   - 5c, no proposed break: met. The planned break, a typed `reg` start, is built in `v0.1.0-pre.5` ([the ruling](../1194-typing-mmio-register-addresses.md)). `Region::start` stays a `u64` because `Region` is now the root's address space only. Every finding of [1144](../1144-device-tree-blob-release-review.md) reads Done.
