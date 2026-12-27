---
crate: test_and_set_lock
repository: partsfoundry/test_and_set_lock
review: met
names: met
combine: met
soak: open
next: Run the hardware litmus check, then cut the first pre-release tag (partsfoundry/test_and_set_lock#27)
hold_bench: ../../../notes/crate-reviews/test-and-set-lock.md#what-still-blocks
---
# First publish

An appendix to [the milestone](../1109-spin-lock-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1109-spin-lock-outside-review.md) reads BUILT.
2. The names stand ratified: met. The architect cleared the package and ratified `get_mut` and `into_inner` on 2026-11-20 (UTC), as Open decisions in [the milestone](../1109-spin-lock-outside-review.md#open-decisions) records.
3. The crate stays standalone, or its combine question has settled: met. The release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space) is [1341](../1341-test-and-set-lock-release-review.md), which reads BUILT and recommends that the crate stays standalone. Its flag-and-cell lock, `no_std` build with no runtime dependency, and five loom models separate it from the `spin`, `spinning_top` and `lock_api` comparators. P1-1 and P1-2 landed in [partsfoundry/test_and_set_lock#32](https://github.com/partsfoundry/test_and_set_lock/pull/32), and P2-1 to P2-3 may follow 0.1.0.
4. The pre-release tag has soaked: open. The crate has no tag, and its manifest reads `0.1.0`. The [end conditions](../../../notes/crate-move.md#the-soaks-end-conditions):
   - 2, the weekly workflow green: met. Weekly run [51242503167](https://github.com/partsfoundry/test_and_set_lock/actions/runs/51242503167) passed on `main` at `142a78e` on 2026-12-23 (UTC).
   - 3, a green dry run: open. The crate has no release run.
   - 4, the stranger test dated: met. `docs/stranger-test.md` records `Last run: 2026-12-22`, and `docs/stranger-test-runs/2026-12-22.md` holds the report.
   - 5b, the semver check against the tag: open. No tag exists to measure from.
   - 5c, no proposed break: met. Checked on 2026-12-27 (UTC): no open issue, BUGS entry or unbuilt milestone proposes a break to the 0.1.0 interface. The release review [1341](../1341-test-and-set-lock-release-review.md) has no open finding that proposes a break; its P1 findings landed in [partsfoundry/test_and_set_lock#32](https://github.com/partsfoundry/test_and_set_lock/pull/32), and its P2 additions may follow 0.1.0.

## What holds the publish

The first tag waits for `tools/host_reordering_litmus` or an equivalent to run on real Arm and RISC-V hardware, not QEMU TCG, and for that result to join the package. [The review package](../../../notes/crate-reviews/test-and-set-lock.md#what-still-blocks) records the condition: it holds the first tag, and so the publish, but not the repository.
