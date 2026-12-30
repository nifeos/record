---
crate: page_frames
repository: partsfoundry/page_frames
review: met
names: met
combine: met
soak: met
next: Move nife's pins to the release tag (nifeos/nife#5459, waiting on nifeos/nife#5447), and publish after the memory_address_kinds release
hold_dependency: ../0200-address-kinds-are-types/first-publish.md
---
# First publish

An appendix to [the milestone](../1103-page-frames-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1103-page-frames-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect ruled on 2026-11-20 (UTC) that the package's names as they stood then ship, under Rulings in [the milestone](../1103-page-frames-outside-review.md#rulings). The ruling of 2026-12-27 (UTC), in [the ruling comment](https://github.com/partsfoundry/page_frames/pull/21#issuecomment-8127450339), ratified `allocate`, `allocate_contiguous` and `allocate_contiguous_aligned`, `AllocateError` and `PhysicalAddressError`, and kept `bitmap_size_bytes` and `free_contiguous` as the review recommended. [The review package](../../../notes/crate-reviews/page-frames.md#names) records them.
3. The crate stays standalone, or its combine question has settled: met. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1336](../1336-page-frames-release-review.md). It reads BUILT: P0-1 to P0-3 and P1-1 to P1-5 are Done in [partsfoundry/page_frames#21](https://github.com/partsfoundry/page_frames/pull/21) and [partsfoundry/page_frames#26](https://github.com/partsfoundry/page_frames/pull/26), the latter merged at `partsfoundry/page_frames@5a37bacdc383427db81fad04dd6af88111a97509`; the architect ruled D1 to D4 on 2026-12-27 (UTC); and P2-1 to P2-5 are Will not fix for 0.1.0 provisionally. It recommends that the crate stays standalone. Its borrowed bitmap, typed physical frames, absence of `unsafe` and Kani proofs separate it from the buddy, segment-tree and free-list comparators.
4. The pre-release tag has soaked: met. Judged against `v0.1.0-pre.1`, at `dc33b99`, read on 2026-12-29 (UTC), with end condition 5c checked on 2026-12-30 (UTC). The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [52485266850](https://github.com/partsfoundry/page_frames/actions/runs/52485266850) passed on `main` at `dc33b99` on 2026-12-29 (UTC).
   - 3, a green dry run: met. Release run [52485661301](https://github.com/partsfoundry/page_frames/actions/runs/52485661301) (`version=0.1.0-pre.1`, `dry-run=true`, `publish=false`) concluded `success`: its `gate` and `rehearse` jobs succeeded, it skipped its `tag` and `publish` jobs, and it made no tag. Tag-only run [52485950097](https://github.com/partsfoundry/page_frames/actions/runs/52485950097) concluded `success`: its `gate` and `tag` jobs succeeded, it skipped its `rehearse` and `publish` jobs, and `v0.1.0-pre.1` resolves to `dc33b99`.
   - 4, the stranger test dated: met. The crate's `docs/stranger-test.md` reads `Last run: 2026-12-23`, and the 2026-12-23 report sits in `docs/stranger-test-runs/`.
   - 5b, the semver check against the tag: met. On `main` at `dc33b99`, `cargo semver-checks --baseline-rev v0.1.0-pre.1 --release-type minor` (cargo-semver-checks 0.51.0) exited 0: `202 checks: 202 pass, 58 skip`, and no check fails.
   - 5c, no proposed break: met. Checked on 2026-12-30 (UTC): no open issue, BUGS entry or unbuilt milestone proposes a break, and [1336](../1336-page-frames-release-review.md) reads BUILT with P2-1 to P2-5 as two-way fixes and additions that may follow 0.1.0.

## The mutation run

The last full mutation run is green: run [52485272319](https://github.com/partsfoundry/page_frames/actions/runs/52485272319) recorded `full 17d19ed2755b5fea4c227ba07ecdbb9f5ed5a424a5034531a6d2c5a82004a2bb` on `main` at `dc33b99` on 2026-12-29 (UTC). The mutation run is no soak end condition.

## What holds the publish

`page_frames` takes `memory_address_kinds`, which has no crates.io release. [That crate's appendix](../0200-address-kinds-are-types/first-publish.md) says what it waits for.
