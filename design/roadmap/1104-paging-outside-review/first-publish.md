---
crate: page_tables
repository: partsfoundry/page_tables
review: met
names: met
combine: open
soak: open
next: Turn the release dry run green (partsfoundry/page_tables#43), cut the first pre-release tag and pin nife to it (partsfoundry/page_tables#38), and settle the combine review (partsfoundry/page_tables#39)
hold_dependency: https://github.com/nifeos/moho_abi
---
# First publish

An appendix to [the milestone](../1104-paging-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1104-paging-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect ruled the published name on 2026-11-14 (UTC), ratified the public names as built on 2026-11-20 (UTC) and cleared the review, all in [the milestone](../1104-paging-outside-review.md).
3. The crate stays standalone, or its combine question has settled: open. [partsfoundry/page_tables#39](https://github.com/partsfoundry/page_tables/issues/39) asks for its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), recorded as [nifeos/record#955](https://github.com/nifeos/record/issues/955), and [the block](../1129-crate-interfaces-best-in-class.md) has no verdict for it.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0-pre.1`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. No manifest names the crate by path, and nife's CI passes.
   - 2, the weekly workflow green: met. Weekly run [52015460828](https://github.com/partsfoundry/page_tables/actions/runs/52015460828) passed on `main` at `38cc819` on 2026-12-26 (UTC).
   - 3, a green dry run: open. Release run [52016259309](https://github.com/partsfoundry/page_tables/actions/runs/52016259309) failed at `38cc819` on 2026-12-26 (UTC), and [partsfoundry/page_tables#43](https://github.com/partsfoundry/page_tables/issues/43) carries the repair.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-22`, and the 2026-12-22 report sits in `docs/stranger-test-runs/`.
   - 5a, nife pinned at the tag: open. nife pins an untagged commit at version `0.1.0`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. No release review under milestone 1129 has read the interface of `page_tables` yet.

## What holds the publish

`page_tables` takes `moho_abi` as a development dependency by release tag and version, so its publish waits for a `moho_abi` release or for a manifest without that version.

It also takes `memory_address_kinds`, which has no crates.io release. [That crate's appendix](../0200-address-kinds-are-types/first-publish.md) says what it waits for.
