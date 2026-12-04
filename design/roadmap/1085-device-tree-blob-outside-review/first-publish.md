# First publish

An appendix to [the milestone](../1085-device-tree-blob-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1085-device-tree-blob-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect ratified the names of [partsfoundry/device_tree_blob#7](https://github.com/partsfoundry/device_tree_blob/pull/7) on 2026-11-29 (UTC) and the error names that [partsfoundry/device_tree_blob#10](https://github.com/partsfoundry/device_tree_blob/pull/10) added under decision 0329 on 2026-12-01 (UTC), as the *Names* section of [1144](../1144-device-tree-blob-release-review.md#names) records, and no open pull request brings a new one.
3. The crate stays standalone, or its combine question has settled: met. [1144](../1144-device-tree-blob-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and the architect ruled D1 to D6.
4. The pre-release tag has soaked: met. In partsfoundry/device_tree_blob, the latest tag is `v0.1.0-pre.1`, at `3b07534e`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [46987691678](https://github.com/partsfoundry/device_tree_blob/actions/runs/46987691678), passed at `3b07534e`.
   - 3, a green dry run: met. Release run [46796516558](https://github.com/partsfoundry/device_tree_blob/actions/runs/46796516558) passed at `3b07534e` and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-01`.
   - 5a, nife pinned at the tag: met. The nifeos/nife manifests pin `v0.1.0-pre.1` at `3b07534e`.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.1 --release-type minor` on `main` at `a3fce9d` ran 202 checks: 202 passed, 58 skipped, no semver update required (2026-12-04 UTC).
   - 5c, no proposed break: met. `Region::start` stays `u64`, by a provisional maintainer ruling of 2026-12-04 (UTC) that milestone [1194](../1194-typing-mmio-register-addresses.md) (MMIO register addresses stop being bare `u64`) records: the start is an address on the parent bus, and a driver types it after translation through `ranges`. Every finding of [1144](../1144-device-tree-blob-release-review.md) reads Done, and no open issue or pull request proposes a break.
