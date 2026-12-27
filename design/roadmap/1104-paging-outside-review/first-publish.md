---
crate: page_tables
repository: partsfoundry/page_tables
review: met
names: open
combine: open
soak: open
next: Turn the release dry run green (partsfoundry/page_tables#43), build the release review's P0 and P1 findings, rule D3 to D6, D8 and D9, tag the first pre-release, and move nife's pin (partsfoundry/page_tables#38)
hold_dependency: https://github.com/nifeos/moho_abi
---
# First publish

An appendix to [the milestone](../1104-paging-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1104-paging-outside-review.md) reads BUILT.
2. The names stand ratified: open. The architect ruled the published name on 2026-11-14 (UTC) and ratified the public names as built on 2026-11-20 (UTC), in [the milestone](../1104-paging-outside-review.md). The public names that [1335](../1335-page-tables-release-review.md#names) lists as provisional wait for a names round.
3. The crate stays standalone, or its combine question has settled: open. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1335](../1335-page-tables-release-review.md). It reads PARTIAL, has open P0 and P1 findings and unruled one-way doors D3 to D6, D8 and D9, and finds that the crate stays standalone.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0-pre.1`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. No manifest names the crate by path, and nife's CI passes.
   - 2, the weekly workflow green: met. Weekly run [52015460828](https://github.com/partsfoundry/page_tables/actions/runs/52015460828) passed on `main` at `38cc819` on 2026-12-26 (UTC).
   - 3, a green dry run: open. Release run [52016259309](https://github.com/partsfoundry/page_tables/actions/runs/52016259309) failed at `38cc819` on 2026-12-26 (UTC), and [partsfoundry/page_tables#43](https://github.com/partsfoundry/page_tables/issues/43) carries the repair.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-22`, and the 2026-12-22 report sits in `docs/stranger-test-runs/`.
   - 5a, nife pinned at the tag: open. nife pins an untagged commit at version `0.1.0`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. The open interface findings and unruled one-way doors D3 to D6, D8 and D9 of [1335](../1335-page-tables-release-review.md) propose breaks.

## What holds the publish

`page_tables` takes `moho_abi` as a development dependency by release tag and version, so its publish waits for a `moho_abi` release or for a manifest without that version.

It also takes `memory_address_kinds`, which has no crates.io release. [That crate's appendix](../0200-address-kinds-are-types/first-publish.md) says what it waits for.
