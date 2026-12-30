---
crate: page_tables
repository: partsfoundry/page_tables
review: met
names: met
combine: met
soak: open
next: Cut a later pre-release tag that carries the new interface and judge the soak at it, move nife's pins to the release tag (nifeos/nife#5447), and publish after the moho_abi and memory_address_kinds releases (partsfoundry/page_tables#59)
hold_dependency: https://github.com/nifeos/moho_abi
---
# First publish

An appendix to [the milestone](../1104-paging-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1104-paging-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect ruled the published name on 2026-11-14 (UTC) and ratified the public names as built on 2026-11-20 (UTC), in [the milestone](../1104-paging-outside-review.md). The names round of 2026-12-30 (UTC) at [comment 8236952008](https://github.com/nifeos/record/pull/1090#issuecomment-8236952008) ratified the names [1335](../1335-page-tables-release-review.md#names) lists as provisional and the names its findings add, with `DirectMemoryAccessRegion::size_bytes` and `PageFormat::LOW_HALF_MAPPING_END_VIRTUAL_ADDRESS` changed and `is_writable` kept; [the appendix](../1335-page-tables-release-review/provisional-names.md) lists them.
3. The crate stays standalone, or its combine question has settled: met. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1335](../1335-page-tables-release-review.md). It reads BUILT: [partsfoundry/page_tables#54](https://github.com/partsfoundry/page_tables/pull/54), [partsfoundry/page_tables#60](https://github.com/partsfoundry/page_tables/pull/60) and [partsfoundry/page_tables#61](https://github.com/partsfoundry/page_tables/pull/61) built P0-1 to P0-8 and P1-1 to P1-4, and the architect ruled D1 to D9. P2-1 and P2-2 are Will not fix for 0.1.0 provisionally. It finds that the crate stays standalone.
4. The pre-release tag has soaked: open. Judged against `v0.1.0-pre.1`, at `6832f25`, read on 2026-12-27 (UTC); the release review changed the interface since, so a later pre-release tag carries it and the soak is judged at that tag. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [52178565588](https://github.com/partsfoundry/page_tables/actions/runs/52178565588) passed on `main` at `6832f25` on 2026-12-27 (UTC); [partsfoundry/page_tables#49](https://github.com/partsfoundry/page_tables/issues/49) has closed.
   - 3, a green dry run: met. Release run [52181732232](https://github.com/partsfoundry/page_tables/actions/runs/52181732232) (`version=0.1.0-pre.1`, `dry-run=true`, `publish=false`) concluded `success`: its `gate` and `rehearse` jobs succeeded, it skipped its `tag` and `publish` jobs, and it made no tag. Tag-only run [52181931121](https://github.com/partsfoundry/page_tables/actions/runs/52181931121) concluded `success`: its `gate` and `tag` jobs succeeded, it skipped its `rehearse` and `publish` jobs, and `v0.1.0-pre.1` resolves to `6832f25`.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-22`, and the 2026-12-22 report sits in `docs/stranger-test-runs/`.
   - 5b, the semver check against the tag: met. On `main` at `6832f25`, `cargo semver-checks --baseline-rev v0.1.0-pre.1 --release-type minor` (cargo-semver-checks 0.52.0) exited 0: `208 checks: 208 pass, 71 skip`, and no check fails.
   - 5c, no proposed break: met. The P0 and P1 findings of [1335](../1335-page-tables-release-review.md) landed in [partsfoundry/page_tables#54](https://github.com/partsfoundry/page_tables/pull/54), [partsfoundry/page_tables#60](https://github.com/partsfoundry/page_tables/pull/60) and [partsfoundry/page_tables#61](https://github.com/partsfoundry/page_tables/pull/61), so they propose no break. The crate's other open issues are the first publish ([partsfoundry/page_tables#59](https://github.com/partsfoundry/page_tables/issues/59)), the release review request ([partsfoundry/page_tables#39](https://github.com/partsfoundry/page_tables/issues/39)) and the repository ledger ([partsfoundry/page_tables#2](https://github.com/partsfoundry/page_tables/issues/2)), and none proposes a break. The `BUGS` entries of `README.md` state limits, and propose no break. No other unbuilt milestone that names the crate proposes a break.

## The mutation run

The last full mutation run is green: run [52034166942](https://github.com/partsfoundry/page_tables/actions/runs/52034166942) recorded `full 1107ba28734e5f4b6fbaa6c2605b4542bdb3f00260d71b8ced544944ec4f89fd` on `main` at `c990696` on 2026-12-27 (UTC). Run [52131610061](https://github.com/partsfoundry/page_tables/actions/runs/52131610061) at `6832f25` started outside the 08:00-13:00 UTC window, so it tested nothing. Run [52181580507](https://github.com/partsfoundry/page_tables/actions/runs/52181580507) at `6832f25` recorded `unchanged 1107ba28734e5f4b6fbaa6c2605b4542bdb3f00260d71b8ced544944ec4f89fd since run 52034166942`, because only `.github/` changed since `c990696` and the fingerprint excludes it. The mutation run is no soak end condition.

## What holds the publish

`page_tables` takes `moho_abi` as a development dependency by release tag and version, so its publish waits for a `moho_abi` release or for a manifest without that version.

It also takes `memory_address_kinds`, which has no crates.io release. [That crate's appendix](../0200-address-kinds-are-types/first-publish.md) says what it waits for.
