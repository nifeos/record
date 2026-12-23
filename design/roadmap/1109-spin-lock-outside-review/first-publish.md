---
crate: test_and_set_lock
repository: partsfoundry/test_and_set_lock
review: met
names: met
combine: open
soak: open
next: Run the hardware litmus check, tag the first pre-release, and settle the combine review
hold_bench: ../../../notes/crate-reviews/test-and-set-lock.md#what-still-blocks
---
# First publish

An appendix to [the milestone](../1109-spin-lock-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1109-spin-lock-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect cleared the package and ratified `get_mut` and `into_inner` on 2026-11-20 (UTC), as Open decisions in [the milestone](../1109-spin-lock-outside-review.md#open-decisions) records.
3. The crate stays standalone, or its combine question has settled: open. `test_and_set_lock` has no release review under milestone 1129 (the combine review: each crate's interface against the best in its space); [the block](../1129-crate-interfaces-best-in-class.md) has no verdict for it.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. No manifest names the crate by path, and nife's CI passes.
   - 2, the weekly workflow green: met. Weekly run [51242503167](https://github.com/partsfoundry/test_and_set_lock/actions/runs/51242503167) passed on `main` at `142a78e` on 2026-12-23 (UTC).
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: met. `docs/stranger-test.md` records `Last run: 2026-12-22`, and `docs/stranger-test-runs/2026-12-22.md` holds the report.
   - 5a, nife pinned at the tag: open. nife pins an untagged commit at version `0.1.0`.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: open. No release review under milestone 1129 has read the interface of `test_and_set_lock` yet.

## What holds the publish

The first tag waits for `tools/host_reordering_litmus` or an equivalent to run on real Arm and RISC-V hardware, not QEMU TCG, and for that result to join the package. [The review package](../../../notes/crate-reviews/test-and-set-lock.md#what-still-blocks) records the condition: it holds the first tag, and so the publish, but not the repository.
