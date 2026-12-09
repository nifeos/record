---
crate: device_tree_blob
repository: partsfoundry/device_tree_blob
review: met
names: met
combine: met
soak: open
next: Tag v0.1.0-pre.5 with the typed region start, then judge the soak again
hold_ruling: first-publish.md#the-typed-start-ruling
---
# First publish

An appendix to [the milestone](../1085-device-tree-blob-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1085-device-tree-blob-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect ratified the names of [partsfoundry/device_tree_blob#7](https://github.com/partsfoundry/device_tree_blob/pull/7) on 2026-11-29 (UTC) and the error names that [partsfoundry/device_tree_blob#10](https://github.com/partsfoundry/device_tree_blob/pull/10) added under decision 0329 on 2026-12-01 (UTC). The names round of 2026-12-08 (UTC) ratified the PCI `ranges` decoder's names, built in [partsfoundry/device_tree_blob#24](https://github.com/partsfoundry/device_tree_blob/pull/24) and carried by `v0.1.0-pre.2`. The architect ratified `ErrorKind::BadLayout` and the field `version` of `ErrorKind::UnsupportedVersion`, added in `v0.1.0-pre.4`, on 2026-12-10 (UTC). The *Names* section of [1144](../1144-device-tree-blob-release-review.md#names) records every round, and covers every name through `v0.1.0-pre.4`.
3. The crate stays standalone, or its combine question has settled: met. [1144](../1144-device-tree-blob-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and the architect ruled D1 to D6.
4. The pre-release tag has soaked: open. `v0.1.0-pre.4`, at `40d36eb`, met every end condition but 5c, and a planned break leaves 5c open, so the soak is judged again against `v0.1.0-pre.5`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Weekly run [48288224013](https://github.com/partsfoundry/device_tree_blob/actions/runs/48288224013) passed on `main` at `ca97147` (2026-12-09 UTC).
   - 3, a green dry run: met. Release run [48272124182](https://github.com/partsfoundry/device_tree_blob/actions/runs/48272124182) passed at `40d36eb`, and run [48272361934](https://github.com/partsfoundry/device_tree_blob/actions/runs/48272361934) made `v0.1.0-pre.4`.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-01`.
   - 5a, nife pinned at the tag: met. [nifeos/nife#4641](https://github.com/nifeos/nife/pull/4641) merged at `528ba38`, and nife's `ci.yml` is green on `main`; the nifeos/nife manifests pin `v0.1.0-pre.4` at `40d36eb`.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.4 --release-type minor`, on `main` at `ca97147`, passes 202 checks and fails none.
   - 5c, no proposed break: open. A break is planned: the architect ruled on 2026-12-10 (UTC) that `Region::start` takes a crate-local address type in place of `u64` before 0.1.0, as [the typed start ruling](#the-typed-start-ruling) below says. Milestone [0200](../0200-address-kinds-are-types.md) (address kinds are types) does not change `Region::new` or `Region::start`. Every finding of [1144](../1144-device-tree-blob-release-review.md) reads Done.

## The typed start ruling

Ruled 2026-12-10 (UTC): `device_tree_blob` types the `reg` start before 0.1.0, with a crate-local address type in place of `u64`. This replaces the provisional ruling of milestone [1194](../1194-typing-mmio-register-addresses.md) (MMIO register addresses stop being bare `u64`) that kept `Region::start` a bare `u64`. The change lands in `v0.1.0-pre.5`, and the soak is judged against that tag.
