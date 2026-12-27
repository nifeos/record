# P2: may follow

An appendix to [the milestone](../1341-test-and-set-lock-release-review.md).

## P2-1. The guard cannot be mapped or leaked

Verified in source.
`SpinLockGuard<'a, T>` implements `Deref`, `DerefMut`, `Drop`, `Debug` and `Display`, and adds no
inherent method. A caller that holds a `SpinLock<Outer>` and needs one field must lock the whole
`Outer`. Keeping the lock held without a guard takes `core::mem::forget`, which loses the `&mut T`
reference; the crate's own tests do that to model `force_unlock`. `spinning_top` 0.4.0's
`SpinlockGuard`, an alias of `lock_api::MutexGuard`, offers `map`, `try_map`, `try_map_or_err`,
`unlocked` and `leak`. `spin` 0.12.3's `MutexGuard` offers `leak`. Change: add
`SpinLockGuard::map(s: Self, f: impl FnOnce(&mut T) -> &mut U) -> SpinLockGuard<'a, U>`,
`try_map(s: Self, f: impl FnOnce(&mut T) -> Option<&mut U>) -> Result<SpinLockGuard<'a, U>, Self>`
and `leak(s: Self) -> &'a mut T`. The design must keep the guard's auto traits and a loom-tracked
access on each dereference. If it cannot, the mapped guard is a second type, whose name goes to a
names round. Door: two-way, an addition after
0.1.0. Effort: S.

## P2-2. The README's dependency revision is stale

Verified in source and by a run.
The `## EXAMPLES` section of `README.md` gives `rev = "a70da7a832b2e3f93b13030d016c410df52f7cf9"`, the move commit. That
commit is 28 commits behind `main` at `c19be5a1`. It predates the stranger run's fixes in
[partsfoundry/test_and_set_lock#21](https://github.com/partsfoundry/test_and_set_lock/pull/21),
[partsfoundry/test_and_set_lock#22](https://github.com/partsfoundry/test_and_set_lock/pull/22)
and [partsfoundry/test_and_set_lock#26](https://github.com/partsfoundry/test_and_set_lock/pull/26).
Its README lacks the prerequisites, the `rustup target add` step, the MSRV commands and the
corrected comparison of `get_mut` and `into_inner` with `std::sync::Mutex`. A stranger who copies the line gets that older
text. Change: update the example revision to the current `main` commit, or replace the literal
with a placeholder that says to name a commit of `main`. The first release issue replaces it with
the version line. Door: two-way. Effort: XS.

## P2-3. The wait loop has no backoff

Verified in source and by a run.
`SpinLock::lock` spins on a Relaxed load and calls `pause()` once per iteration. Under `not(loom)`,
`pause` calls `core::hint::spin_loop()` once. The benchmark under *Measured performance* matches
the crate against `spin` 0.12.3 and `spinning_top` 0.4.0. The crate matches the default spin loops
in that run, but `spinning_top`'s `BackoffSpinlock` is about 3 to 9 times faster per lock under two
and four contending threads. That gap comes from the wait loop, not the public interface. The
second benchmark shows the cost: one thread retakes the lock about 1,500 times in a row, and the
handoff to a waiting thread is 8 to 10 times slower. Change: consider exponential backoff only if
a smaller cap measured for handoff and fairness improves throughput without those costs; keep the
current loop otherwise. A local step starts at 0, performs `1 << step` `spin_loop` hints, and then
grows while it is at most 10, as `spinning_top::relax::Backoff` does. One wait is at most 2,048
hints. Keep one `loom::thread::yield_now()` per wait under `--cfg loom`, so the five models and the
falsification patch replay unchanged. No public item changes. Door: two-way. Effort: S.
