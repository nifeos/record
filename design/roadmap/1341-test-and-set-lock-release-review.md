---
status: BUILT
raised: 2026-12-27
built: 2026-12-27
delivered_by: partsfoundry/test_and_set_lock#32
milestone_dependencies: 1129, 1109
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1341. `test_and_set_lock`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/test_and_set_lock` at commit
`c19be5a1d18f557286dcd475ff7cf960c558b445`, version 0.1.0, under milestone 1129 (the combine
review: each crate's interface against the best in its space), whose
[block](1129-crate-interfaces-best-in-class.md) sets its form. The crate moved to partsfoundry
after 1129 measured its scope and joins at its move. The baseline is milestone 1109
(`test_and_set_lock`: what an outside maintainer would fix before it leaves),
[its block](1109-spin-lock-outside-review.md), and the cleared package
[`notes/crate-reviews/test-and-set-lock.md`](../../notes/crate-reviews/test-and-set-lock.md).
The package, the rename to `test_and_set_lock`, `SpinLock`, `SpinLockGuard`, the standard library's
accessors, the four `unsafe` sites, the five loom models and the no-poisoning design stay closed.
The names ratified on 2026-10-26 (UTC) and 2026-11-20 (UTC) stand, and this review reopens none of
them.

Reuse: the prior-art table below, the crate's own loom models and falsification patch, and the rows
for Linux `qspinlock`, FreeBSD `mtx_lock_spin` and OpenBSD `mtx_enter` in
[the outside review's prior-art appendix](1109-spin-lock-outside-review/prior-art.md), which
marks them unverified.

## The combine question

The verdict of the combine question is that the crate stays standalone. No comparator offers its
combination of one `AtomicBool` flag and an `UnsafeCell` holding any `T: ?Sized`, `no_std` with no
allocator and no runtime dependency, `const fn new`, and five loom models with a falsification
patch over the crate's own source. `spin` and `spinning_top` are multi-primitive crates that offer
`lock_api` types, and neither has a model-checked exclusion proof. `spin-lock` has few users and no
release since 2024. `lock_api` is the trait and guard layer that `spinning_top` builds on and `spin` offers, not a lock.
`std::sync::Mutex` needs the standard library and an operating system's wait path, and poisons.
The Linux, FreeBSD and OpenBSD locks carry fairness, ownership or interrupt discipline that this
crate leaves to its caller. None replaces this crate. `spin`'s `SpinMutex` shares most of its method shape, without the
model-checked proof. [The prior art](#prior-art) gives each difference.

## Finding status

Each line reads against `partsfoundry/test_and_set_lock` at `03d1f27`.

- P1-1, the package ships repository files: Done, partsfoundry/test_and_set_lock#32.
- P1-2, the crate page and public items lack examples: Done, partsfoundry/test_and_set_lock#32.
- P2-1, the guard cannot be mapped or leaked: Will not fix for 0.1, ruled provisionally by the
  maintainer on 2026-12-27 (UTC)
  ([ruling](https://github.com/nifeos/record/pull/1006#issuecomment-8129895122)). It may follow
  0.1.0 as an addition, and a mapped guard's type name would go to a names round then.
- P2-2, the README's dependency revision is stale: At the release, the first release replaces the
  revision with the version line.
- P2-3, the wait loop has no backoff: Will not fix for 0.1, ruled provisionally by the maintainer
  on 2026-12-27 (UTC)
  ([ruling](https://github.com/nifeos/record/pull/1006#issuecomment-8129895122)). It changes no
  public item and may follow 0.1.0; a later change to the wait loop needs a measured backoff cap
  for handoff and fairness.

## Open decisions

None. The names stand ratified, and no later naming rule contradicts one. This review opens no
one-way door: each P1 change is two-way, and P2-1 is an additive change that may follow 0.1.0.

## Goal

A stranger who needs one small spinlock on a bare-metal target picks this crate over `spin`,
`spinning_top`, `lock_api` or a kernel lock. The crate holds one flag and its data, needs no
runtime dependency or feature. It offers a `const fn new` for statics, the standard library's
method spellings, and a loom-checked memory ordering. Its wait loop is level with the default spin
loops under contention.

## What the review read and ran

[The appendix](1341-test-and-set-lock-release-review/what-was-checked.md) lists the files,
commands, comparators and the comparison on each axis.
[The guidelines table](1341-test-and-set-lock-release-review/api-guidelines.md) marks all 54 items.

## Prior art

Measured from the crates.io API on 2026-12-27 (UTC). A stranger wants one test-and-set spinlock
that guards its data on a bare-metal target. Two Rust crates solve the same problem and rank by
90-day downloads; `spin-lock` sits below 10,000 in 90 days and is measured and not ranked.
`lock_api` is the trait and guard layer that `spinning_top` builds on and `spin` offers, and
`std::sync::Mutex` is the standard library neighbor, so neither ranks.

| crate or system | role | version read | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `spin` | ranked 1: spin-based synchronization primitives, with `lock_api` and relax strategies | 0.12.3 | 954,843,192 | 272,941,937 | 900 | 2026-08-17 |
| `spinning_top` | ranked 2: spinlock over `lock_api`, with plain and backoff variants | 0.4.0 | 77,078,888 | 24,432,045 | 20 | 2026-11-02 |
| `spin-lock` | measured, not ranked: a minimal spinlock crate | 0.2.1 | 5,836 | 24 | 0 | 2024-03-29 |
| `lock_api` | neighbor and integration: the `RawMutex` trait and generic mutex guards | 0.5.0 | 1,397,690,475 | 374,957,213 | 152 | 2026-10-21 |
| `std::sync::Mutex` | neighbor: the standard library mutex | Rust 1.101.0 | | | | |

The `updated` column gives the publish date of the version read.

### What `test_and_set_lock` does better

- Than `spin`: it holds one lock, with no runtime dependency and no feature. With default features
  `spin` pulls `lock_api` and ships `RwLock`, `Once`, `LazyLock` and `Barrier`, with ticket and
  fair locks behind features. The crate proves its ordering with five loom models and a falsification patch, where
  `spin` runs its tests under Miri and has no model-checked proof.
- Than `spinning_top`: it needs no `lock_api` dependency and builds on Rust 1.88, where
  `spinning_top` needs 1.95, and it proves its ordering with loom models and a falsification patch.
  `spinning_top` offers mapped and leaked guards (P2-1) and a backoff variant (P2-3).
- Than `spin-lock`: it has a model-checked proof, current maintenance and users. `spin-lock` last
  published on 2024-03-29, holds 24 downloads in 90 days and has no reverse dependency. Its name
  pair `spin_lock` and `spin-lock` collides on crates.io.
- Than `lock_api`: the lock itself lives here, with no dependency and no generic guard layer.
  `lock_api` offers the trait and guard layer, and its guard mapping and leaking are the additive
  features of P2-1.
- Than `std::sync::Mutex`: it is `no_std`, allocates nothing, never waits on an operating system,
  and does not poison. Its guard is `Send` when `T` is, and `lock` answers
  the guard directly rather than a `LockResult`.
- Than all comparators: one source file is both the code that ships and the model that five loom
  models replay.

## The items

Effort is XS (under half a day), S (half a day), M (a day or two) or L (longer). P0 changes a
public item 0.1.0 would freeze. P1 lands before the first release, and P2 may follow.

### P1: before the first release

#### P1-1. The package ships repository files

Verified by a run (C-METADATA).
The manifest has no `include` list and no `documentation` key. `cargo package --list --allow-dirty`
names 44 files. They include `.github/`, `.githooks/`, `.gitignore`, `CODEOWNERS`,
`CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `docs/` and `rustfmt.toml`.
`jh7110_watchdog` names both keys, and `page_frames` names `documentation` alone.
Change: an `include` list naming `/src/**`, `/falsifications/**`, `/README.md`, `/CHANGELOG.md`,
`/LICENSE-APACHE` and `/LICENSE-MIT`, and `documentation = "https://docs.rs/test_and_set_lock"`.
Door: two-way. Effort: XS.

#### P1-2. The crate page and public items lack examples

Verified in source (C-CRATE-DOC, C-EXAMPLE, C-QUESTION-MARK, C-LINK).
The crate page in `src/lib.md` has no code example. The README's examples are not doctests,
because the crate includes `src/lib.md` and not the README. Only `SpinLock` carries an `# Examples`
section. `SpinLock::new`, `into_inner`, `lock`, `try_lock`, `force_unlock`, `get_mut` and
`SpinLockGuard` have none. The one example calls `other.join().unwrap()`. `spinning_top` 0.4.0
gives examples on `Spinlock`, `SpinlockGuard`, `BackoffSpinlock` and `RawSpinlock`, and `spin`
0.12.3 gives examples on its mutex and methods. Change: put a worked example on the crate page in
`src/lib.md`, add an `# Examples` section to each of the six methods and to `SpinLockGuard`, and
avoid `unwrap` with `?` where an example returns a `Result`. Link each standard type that the docs
name. Door: two-way. Effort: S.

### P2: may follow

The P2 items are in [the appendix](1341-test-and-set-lock-release-review/later-items.md). Each is a
two-way fix or addition.

### Measured performance

On a Linux x86_64 host with an Intel Xeon Platinum 8160 CPU, 80 logical processors, rustc 1.101.0
and the release profile, in a scratch crate. The command is `cargo run --release --quiet`. Figures
are the median of nine runs per cell. The uncontended row is 20,000,000 lock, increment and unlock
pairs on one lock, per pair. The contended rows are wall time per lock and increment across the
named threads. Each thread starts at a barrier, and the row includes thread spawn and join. Each
comparator carries its own guard type.

| operation | `test_and_set_lock` | `spin` 0.12.3 | `spinning_top` 0.4.0 | `spinning_top` `BackoffSpinlock` | `std::sync::Mutex` |
|---|---|---|---|---|---|
| uncontended, one thread | 9.95 ns | 9.80 ns | 10.27 ns | 10.72 ns | 18.51 ns |
| contended, two threads | 47.57 ns | 57.03 ns | 63.84 ns | 16.14 ns | 69.33 ns |
| contended, four threads | 138.27 ns | 195.07 ns | 166.58 ns | 16.13 ns | 99.00 ns |

A second, separate benchmark compared the crate with `spinning_top` 0.4.0's `BackoffSpinlock` on
the same CPU model with rustc 1.101.0, at a load average of about 20. It measured time per lock,
the number of acquisitions in a row by one thread, and the median time from a release to the
next acquire after a hold.

| measure | `test_and_set_lock` | `spinning_top` `BackoffSpinlock` |
|---|---|---|
| time per lock, two threads | 132.81 ns | 16.18 ns |
| time per lock, four threads | 180.65 ns | 13.35 ns |
| acquisitions in a row by one thread, two threads | 68 | 1,676 |
| acquisitions in a row by one thread, four threads | 20 | 1,441 |
| release to next acquire after a 20 µs hold, median | 1,383 ns | 13,955 ns |
| release to next acquire after a 200 µs hold, median | 1,539 ns | 12,633 ns |

The faster time per lock of backoff comes with a slower handoff and a less fair lock: one thread
took the lock about 1,500 times in a row. The handoff to a waiting thread is 8 to 10 times
slower. P2-3 records this cost. The crate matches the default spin loops uncontended. It leads them
under contention in the first table, but their order changes between runs, so this review calls
them level. `std::sync::Mutex` is slower uncontended and at two threads, and faster than the plain
spin loops at four threads. `spinning_top`'s exponential backoff variant is fastest under
contention (P2-3). The uncontended figures vary by about a nanosecond between sessions, and the
contended rows vary with the host's scheduler.

## One-way doors

None open. No finding changes a public item of 0.1.0 or renames a public name. P2-1 is an additive
change that may follow 0.1.0. If its mapped guard needs a second type, that type's name goes to a
names round then.

## Names

The crate, package and repository name `test_and_set_lock` stands ratified on 2026-11-19 (UTC).
`SpinLock`, `SpinLockGuard`, both `new`, `lock`, `try_lock` and `force_unlock` stand ratified on
2026-10-26 (UTC). `get_mut` and `into_inner` stand ratified on 2026-11-20 (UTC), in the standard
library's spelling and meaning. No later naming rule contradicts any of them. P2-1, if it lands
after 0.1.0, adds `SpinLockGuard::map`, `try_map` and `leak`. The first two are `lock_api`'s
spellings, and `spin` uses `leak`. They are not part of the 0.1.0 interface.

## Evidence for the shared decisions

[The appendix](1341-test-and-set-lock-release-review/shared-decisions.md) gives this crate's
evidence for each shared decision.

## Follow-on

- **Done.** P1-1 and P1-2, in
  [partsfoundry/test_and_set_lock#32](https://github.com/partsfoundry/test_and_set_lock/pull/32).
- **Recorded.** P2-1 to P2-3 do not hold 0.1.0 and may follow it; the maintainer ruled P2-1 and
  P2-3 Will not fix for 0.1 provisionally on 2026-12-27 (UTC)
  ([ruling](https://github.com/nifeos/record/pull/1006#issuecomment-8129895122)), and P2-2 is At
  the release.
- **Recorded.** P1-1, P1-2 and P2-1 to P2-3 are two-way; no break needs an architect under
  [the documentation standard](../tenets/documentation-standard.md#a-break-needs-an-architect).
- **Recorded.** [The first-publish appendix](1109-spin-lock-outside-review/first-publish.md)
  records condition 3 met and 5c met.

## Done when

The review closes once every finding reads Done, At the release or Will not fix, and
`script/review-status` lists BUILT.

## BUGS

- The review ran no Kani, mutation, fuzz, bare-metal build or hardware litmus. The crate has no
  Kani harness, and its five loom models and falsification patch carry the proof.
- Four of the crate's five models run two threads with no preemption bound, and the three-taker
  model has a bound of one. All of them check C11, not the silicon, as the crate's BUGS section says.
- The benchmark compares crates with different guard types and contracts. Each row shows that
  crate's own call shape, not a drop-in replacement.
- The second, separate benchmark was not run by the review, and its program is not kept, so its
  figures cannot be repeated. Whether its acquisitions in a row are means or medians is not
  recorded.
- The crates.io figures move after the measurement date.
- The comparison with Linux `qspinlock`, FreeBSD `mtx_lock_spin` and OpenBSD `mtx_enter` rests on
  the outside review's rows. That review wrote them from memory and marked them unverified, and this
  review did not read the sources either.

## Index row

The release review of `test_and_set_lock` against `spin` 0.12.3 and `spinning_top` 0.4.0, with
`spin-lock` 0.2.1, `lock_api` 0.5.0 and `std::sync::Mutex` in the table. It finds that the crate
stays standalone: it holds one flag and its data, is `no_std` with no runtime dependency, and five
loom models replay its source. Two P1 items come before the first release, and three P2 items may
follow; the review opens no one-way door.
