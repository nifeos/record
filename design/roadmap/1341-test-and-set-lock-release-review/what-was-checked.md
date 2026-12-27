# What the review read and ran

An appendix to [the milestone](../1341-test-and-set-lock-release-review.md).

## The crate

`partsfoundry/test_and_set_lock` at commit `c19be5a1d18f557286dcd475ff7cf960c558b445`, version
0.1.0, edition 2024, `rust-version` 1.88, no features and `publish = false`. Read in full:
`Cargo.toml`, `README.md`, `CHANGELOG.md`, `src/lib.rs`, `src/lib.md`, `SECURITY.md`,
`CONTRIBUTING.md`, `docs/stranger-test.md` and `docs/stranger-test-runs/2026-12-22.md`. Read in
part: `.github/mutants-exempts`, `.github/workflows/ci.yml`, `.github/workflows/proofs.yml`,
`.github/workflows/release.yml`, `.github/workflows/weekly.yml` and
`falsifications/interleavings.two_takers_are_exclusive_and_ordered.patch`. Listed and not read: the
other workflow files and the repository settings files. The review read the crate repository at
`origin/main` and wrote nothing to it.

## The commands

The commands ran in scratch copies at the commit above, so the review wrote nothing to the crate
repository. The host is x86_64 Linux with an Intel Xeon Platinum 8160 CPU, 80 logical processors,
rustc 1.101.0 and cargo 1.101.0.

- `cargo test --quiet`: 7 host tests and 1 doctest pass.
- `cargo clippy --all-targets --quiet -- -D warnings`: exit 0.
- `RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --quiet`: exit 0.
- `RUSTFLAGS="--cfg loom" cargo test --release --lib`: five loom models pass, in 0.02 s.
- The falsification patch, applied with `patch -p1 --no-backup-if-mismatch < falsifications/interleavings.two_takers_are_exclusive_and_ordered.patch`, made `interleavings::two_takers_are_exclusive_and_ordered` fail. It printed `Causality violation: Concurrent read and write accesses.` and `test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 4 filtered out; finished in 0.00s`. The review then reverted it with `patch -R -p1 --no-backup-if-mismatch`.
- `cargo package --list --allow-dirty`: 44 files, including `.github/`, `.githooks/`, `.gitignore`, `CODEOWNERS`, `CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `docs/` and `rustfmt.toml` (P1-1).
- The benchmark crate, `cargo run --release --quiet`: the first table under *Measured performance* in the block.
- A second, separate benchmark, which the review did not run and whose program and command are not kept, compared the crate at `c19be5a` with `spinning_top` 0.4.0's `BackoffSpinlock`. It ran on the same CPU model with rustc 1.101.0 at a load average of about 20. It gives the second table under *Measured performance* in the block.
- `git rev-parse HEAD` printed the commit above.

Not run: Kani (the crate has no harness), mutation testing, fuzzing, the three bare-metal builds
and anything on a board.

## The comparators read

The crate figures came from the crates.io API on 2026-12-27 (UTC), from `/api/v1/crates/<name>`
and `/api/v1/crates/<name>/reverse_dependencies`. The searches were `spinlock`, `spin lock`,
`mutex`, `lock api` and `spinning top`.

- `spin` 0.12.3, read in part from its crates.io archive: `Cargo.toml.orig`, `README.md`,
  `src/lib.rs`, `src/mutex.rs`, `src/mutex/spin.rs` and `src/relax.rs`. Its default features enable
  `mutex`, `spin_mutex`, `rwlock`, `once`, `lazylock`, `barrier` and `lock_api`, which adds the
  optional `lock_api` 0.4 dependency. `Mutex<T, R = Spin>` takes a `RelaxStrategy`, with `Spin`,
  `Loop` and a `std` feature's `Yield`. Its methods include `is_locked`, `force_unlock`,
  `try_lock_weak`, `get_mut` and `into_inner`; its guard has `leak`. It has no loom models.
- `spinning_top` 0.4.0, read in part from its archive: `Cargo.toml.orig`, `README.md`,
  `src/relax.rs` and `src/spinlock.rs`. It depends on `lock_api` 0.5 and needs Rust 1.95. It exports
  `RawSpinlock<R: Relax = Spin>`, `Spinlock<T>`, `BackoffSpinlock<T>`, their guards, and the `map`
  guard aliases. `src/relax.rs` gives `Spin` and `Backoff`, the latter doubling `spin_loop` hints
  per wait up to `1 << 11`. Its raw lock is a test-and-test-and-set loop over `AtomicBool`.
- `lock_api` 0.5.0, read in part from its archive: `src/lib.rs`, `src/mutex.rs` and `src/guard.rs`.
  It holds the unsafe `RawMutex` trait, the generic `Mutex<R, T>` and `MutexGuard`, and the mapped
  guard types. `MutexGuard` offers `map`, `try_map`, `try_map_or_err`, `unlocked` and `leak`.
  `Mutex::new` and `get_mut` are `const`.
- `spin-lock` 0.2.1: measured and not read.
- `std::sync::Mutex` at rustc 1.101.0: compared for shape from its documented interface. It needs
  the standard library, poisons, returns `LockResult` and `TryLockResult`, and its guard is not
  `Send`.
- Linux `qspinlock`, FreeBSD `mtx_lock_spin` and OpenBSD `mtx_enter`: not read. The
  comparison rests on the rows in
  [the outside review's prior-art appendix](../1109-spin-lock-outside-review/prior-art.md), which that
  review wrote from memory and marked unverified.

## The comparison on the axes

1. Misuse made unrepresentable: `SpinLock<T: ?Sized>` keeps its flag and `UnsafeCell<T>` private.
   The guard holds a lifetime borrow and carries `#[must_use]`. `Sync` requires `T: Send`, and
   `force_unlock` is the only unsafe function and has a `# Safety` section. `spin`, `spinning_top`
   and `lock_api` also keep the flag and data private. Unlike `std`, the guard is `Send` when `T`
   is, and the lock does not poison. The guard cannot be mapped or leaked (P2-1).
2. Errors: the crate has no error type. `try_lock` answers `Option` for the one cause, another
   holder, and documents `None`. `force_unlock` carries its safety contract, and no public function
   panics. `spin`, `spinning_top` and `lock_api` also answer `Option` from `try_lock`. `std` adds
   `Poisoned` to its lock results; this crate has no poisoning by design.
3. `no_std` and `alloc`: the crate is `#![no_std]` off tests, uses no allocator and declares no
   feature. Its only manifest dependency is `loom` 0.7 under `cfg(loom)`. No normal build compiles
   it, but a consumer's `Cargo.lock` resolves its tree of about thirty packages, as the README says
   and milestone 1109 (`test_and_set_lock`: what an outside maintainer would fix before it leaves)
   item 15 accepts. `spin` builds on Rust 1.71 and supports targets without native atomics through
   `portable-atomic`; this crate does neither. `spin` defaults to `lock_api` and several features;
   `spinning_top` needs `lock_api` 0.5; `lock_api` is `no_std`; `std::sync::Mutex` needs the
   standard library. `spin-lock` was measured and not read.
4. Borrowing against owning: the lock owns its `T`, and the guard borrows the lock for its
   lifetime. `into_inner` moves the data out, `get_mut` borrows it uniquely, and nothing allocates
   or copies the data. `spin`, `spinning_top`, `lock_api` and `std` also own their data. A caller
   cannot project a guard to one field here without locking the whole `T` (P2-1).
5. Iteration: not applicable. The crate holds one value and exposes no collection or iterator.
   The comparators expose no iterator over a mutex either.
6. Ecosystem traits: `SpinLock` implements `Debug`, `Default` and `From<T>`, and the guard
   implements `Debug`, `Display`, `Deref`, `DerefMut` and `Drop`. The lock is `Sync` when `T: Send`; the guard is `Send` when `T: Send` and `Sync` when
   `T: Send + Sync`. `Debug` prints through `try_lock` so it never spins. `spin` and `spinning_top` match the
   standard traits; `lock_api` adds the `RawMutex` trait and mapped guards. This crate implements
   no `lock_api` trait, as milestone 1109 item 16 refused. P2-1 adds mapped and leaked guards after
   0.1.0.
7. The API Guidelines checklist: [the table](api-guidelines.md) marks all 54 items, with 28 met,
   5 not met and 21 not applicable.
8. Documentation shape: the README gives prerequisites, build, test, loom, MSRV and falsification
   commands, an example, BUGS and the license. The 2026-12-22 stranger run verified it, and
   partsfoundry/test_and_set_lock#21 and partsfoundry/test_and_set_lock#22 fixed its findings. The README's dependency
   example still pins the move commit `a70da7a`, 28 commits behind `main` (P2-2). The crate page in
   `src/lib.md` states what the lock is and is not, what loom checks and BUGS, and has no example.
   Only `SpinLock` has an `# Examples` section, and that example calls `unwrap` (P1-2).
   `cargo package --list` ships repository files (P1-1). `spinning_top` puts examples on its lock,
   guard, backoff lock and raw lock; `spin` puts them on its mutex and methods.
9. Measured performance: the scratch benchmark measured one lock, 2 threads and 4 threads on
   x86_64 Linux with rustc 1.101.0 and the release profile. The crate takes 9.95 ns per
   uncontended lock, increment and unlock pair. `spin` takes 9.80 ns, `spinning_top` 10.27 ns,
   `spinning_top`'s `BackoffSpinlock` 10.72 ns and `std::sync::Mutex` 18.51 ns. Under two
   contending threads the crate takes 47.57 ns per operation, against 57.03 ns for `spin` and
   63.84 ns for `spinning_top`; `BackoffSpinlock` takes 16.14 ns. Under four contending threads
   the crate takes 138.27 ns, against 195.07 ns for `spin`, 166.58 ns for `spinning_top` and
   16.13 ns for `BackoffSpinlock`. The command, machine and what each row includes are under
   *Measured performance* in the block. The gap under contention is P2-3.
