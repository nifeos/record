---
crate: page_tables
repository: partsfoundry/page_tables
review: met
names: met
combine: open
soak: open
next: Fix the weekly run, tag the first pre-release, move nife's pin, and settle the combine review
hold_dependency: https://github.com/nifeos/moho_abi
---
# First publish

An appendix to [the milestone](../1104-paging-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1104-paging-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect ruled the published name on 2026-11-14 (UTC), ratified the public names as built on 2026-11-20 (UTC) and cleared the review, all in [the milestone](../1104-paging-outside-review.md).
3. The crate stays standalone, or its combine question has settled: open. The release review of `page_tables` under milestone 1129 (the combine review: each crate's interface against the best in its space) has not started; [the block](../1129-crate-interfaces-best-in-class.md) has no verdict for it.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. No manifest names the crate by path, and nife's CI passes.
   - 2, the weekly workflow green: open. The latest weekly run failed on 2026-12-21 at `0c0c7e0`, and the later crate-workflows v35 move has had no weekly run yet.
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-22`, and the 2026-12-22 report sits in `docs/stranger-test-runs/`.
   - 5a, nife pinned at the tag: open. nife pins an untagged commit at version `0.1.0`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. No release review under milestone 1129 has read the interface of `page_tables` yet.

## What holds the publish

`page_tables` takes `moho_abi` as a development dependency by git revision and version, so its publish waits for a `moho_abi` release or for a manifest without that version.

It also takes `memory_address_kinds`, which has no crates.io release. [That crate's appendix](../0200-address-kinds-are-types/first-publish.md) says what it waits for.
