---
crate: device_tree_blob
repository: partsfoundry/device_tree_blob
review: met
names: met
combine: met
soak: met
next: None. The crate is on crates.io
---
# First publish

An appendix to [the milestone](../1085-device-tree-blob-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

The four conditions judge `v0.1.0-pre.7`, at `98af522`, the tag before the first publish; 0.1.0 changes no public item. Its public types are `DeviceTreeBlob`, `Node` and its iterators (`Nodes`, `Children`, `Properties`, `CompatibleNodes`), `Property`, `Region`, `BusAddress`, `BusRegion`, `MissingCellCounts`, `ReadOptions`, `Error` and `ErrorKind`, and the PCI `ranges` decoder (`PciRanges`, `PciRange`, `PciAddressSpace`, `PciBusAddressHighCell`).

A `Region` is a span of the root's address space, with a `u64` start. A register lookup hands out a `BusRegion`, whose start is a `BusAddress` on the bus the node sits on, and `Node::translate_to_root` follows every `ranges` up to the root and returns a `Region`. `from_bytes` reads `MissingCellCounts::Strict`, and `from_bytes_with_options` takes a `ReadOptions` for `Inherited` or `SpecificationDefaults`; `ReadOptions` has setters and no getters.

`ErrorKind` is `#[non_exhaustive]`: `BadMagic`, `UnsupportedVersion`, `Truncated`, `BadValue`, `BadToken`, `BufferTooSmall`, `BadStructure`, `TooDeep`, `TooLarge`, `RegionOverflow`, `BadLayout`, `Untranslatable` and `AmbiguousCellCounts`.

1. The outside review has closed: met. [The milestone](../1085-device-tree-blob-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect ratified the names of [partsfoundry/device_tree_blob#7](https://github.com/partsfoundry/device_tree_blob/pull/7) on 2026-11-29 (UTC) and the error names that [partsfoundry/device_tree_blob#10](https://github.com/partsfoundry/device_tree_blob/pull/10) added under decision 0329 on 2026-12-01 (UTC). The names round of 2026-12-08 (UTC) ratified the PCI `ranges` decoder's names, built in [partsfoundry/device_tree_blob#24](https://github.com/partsfoundry/device_tree_blob/pull/24). The architect ratified `ErrorKind::BadLayout` and the field `version` of `ErrorKind::UnsupportedVersion` on 2026-12-09 (UTC). The same day the architect ratified the names that [partsfoundry/device_tree_blob#29](https://github.com/partsfoundry/device_tree_blob/pull/29) put to a ruling: `CompatibleNodes`, `BusAddress::untranslated`, the widened `ErrorKind::Untranslatable`, and the removal of `node_register_regions_compatible`. The same day the architect ratified the names of the missing-cell-counts mode built in [partsfoundry/device_tree_blob#30](https://github.com/partsfoundry/device_tree_blob/pull/30): `MissingCellCounts` with `Strict`, `Inherited` and `SpecificationDefaults`, `ReadOptions`, `DeviceTreeBlob::from_bytes_with_options`, and `ErrorKind::AmbiguousCellCounts`. The same day the architect ratified `BusAddress`, `BusRegion`, `DeviceTreeBlob::find_compatible`, `Node::register_regions`, `Node::translate_to_root` and the `ReadOptions` setter `missing_cell_counts`, and dropped the getter `missing_cell_counts_mode`, which [partsfoundry/device_tree_blob#31](https://github.com/partsfoundry/device_tree_blob/pull/31) removed in `v0.1.0-pre.6`. `v0.1.0-pre.7` ([#33](https://github.com/partsfoundry/device_tree_blob/pull/33)) changes no public item. No open pull request brings a name. The *Names* section of [1144](../1144-device-tree-blob-release-review.md#names) records every round through `v0.1.0-pre.6`.
3. The crate stays standalone, or its combine question has settled: met. [1144](../1144-device-tree-blob-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and the architect ruled D1 to D6.
4. The pre-release tag has soaked: met. `v0.1.0-pre.7`, at `98af522`, is the tag to judge: `v0.1.0-pre.5` carried the typed `reg` start, `v0.1.0-pre.6` dropped the getter and `v0.1.0-pre.7` shrank the stack frames of the lookups, so every condition below judges it afresh. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Weekly run [48609126365](https://github.com/partsfoundry/device_tree_blob/actions/runs/48609126365), dispatched on `main` at `98af522`, the tag's commit, finished green on 2026-12-10 (UTC).
   - 3, a green dry run: met. Release run [48461002105](https://github.com/partsfoundry/device_tree_blob/actions/runs/48461002105) rehearsed the package at `98af522` and passed, and run [48461418647](https://github.com/partsfoundry/device_tree_blob/actions/runs/48461418647) made `v0.1.0-pre.7`.
   - 4, the stranger test dated: met. [partsfoundry/device_tree_blob#34](https://github.com/partsfoundry/device_tree_blob/pull/34), merged as `e84a425`, set `Last run: 2026-12-10` in `docs/stranger-test.md` for a run against `v0.1.0-pre.7` at `98af522`. The stranger built the crate, passed every test, proved all fourteen Kani harnesses, turned all fourteen falsification patches red, and found five documentation gaps, which that pull request fixed, and one suggestion that needs code, [partsfoundry/device_tree_blob#35](https://github.com/partsfoundry/device_tree_blob/issues/35).
   - 5a, nife pinned at the tag: met. [nifeos/nife#4673](https://github.com/nifeos/nife/pull/4673) pins `v0.1.0-pre.7` at `98af522` in every manifest that names the crate, and moved the callers onto `BusRegion` and `translate_to_root`.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.7` and `--release-type minor`, run at `98af522`, the tag's own commit, passes 202 checks and fails none, no semver update required (2026-12-10 UTC).
   - 5c, no proposed break: met. The planned break, a typed `reg` start, is built in `v0.1.0-pre.5` ([the ruling](../1194-typing-mmio-register-addresses.md)). `Region::start` stays a `u64` because `Region` is now the root's address space only. Every finding of [1144](../1144-device-tree-blob-release-review.md) reads Done.

## Published

The crate's first release on crates.io is 0.1.0, from the tag `v0.1.0` of
`partsfoundry/device_tree_blob` at `60104d7`, published by release run
[48685203714](https://github.com/partsfoundry/device_tree_blob/actions/runs/48685203714).
`github:partsfoundry:crate-maintainers` is its owner beside calef. The crates.io and docs.rs badges
are in its README
([partsfoundry/device_tree_blob#38](https://github.com/partsfoundry/device_tree_blob/pull/38)). nife
consumes it by version: the manifests of the root and `fuzz` workspaces and of
`tools/jh7110_entropy_board_check` that name it state `device_tree_blob = "0.2.0"`, and their lock
files record the registry checksum (nifeos/nife@5c549fc1f). `tools/jh7110_clock_board_check`, a
board-check payload in a workspace of its own, pins the pre-release `0.1.0-pre.4` by git `rev`.
