# What the review read and ran

An appendix to [the milestone](../1332-jh7110-watchdog-release-review.md).

## The crate

`partsfoundry/jh7110_watchdog` at commit `0157be7094634a2c0abcb4702fdca8ae3c91e5a3`, version
0.2.0-pre.1, edition 2024, `rust-version` 1.88, no features. It depends on `device_tree_blob`
0.2.0 and `jh7110_clock_and_reset` 0.1.0, both from crates.io. Read in full: `Cargo.toml`,
`README.md`, `CHANGELOG.md`, `src/lib.rs`, `src/tests.rs` and `src/verification.rs`. Read in part:
`docs/compared-crates.toml`, `docs/stranger-test.md` and
`falsifications/verification.the_exact_rate_always_agrees.patch`. Listed and not read: `fuzz/`,
`docs/stranger-test-runs/` and the workflow files. The review did not read the published
0.1.0 archive; the crate's changelog and [partsfoundry/jh7110_watchdog#18](https://github.com/partsfoundry/jh7110_watchdog/pull/18)
record that it predates the six renames and `device_tree_blob` 0.2.0.

## The commands

The commands ran in a scratch clone, so the review wrote nothing to the crate repository, on a
Linux x86_64 host with rustc 1.100.1 and cargo 1.100.1.

- `cargo test --quiet`: 30 unit tests and 2 doctests pass.
- `cargo clippy --all-targets --quiet`: exit 0.
- `RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --quiet`: exit 0.
- `cargo package --list --allow-dirty`: 60 files, including `.github/`, `.githooks/`,
  `CONTRIBUTING.md`, `SECURITY.md`, `deny.toml`, `_typos.toml` and `docs/` (P1-1).
- `git rev-parse HEAD` printed the commit above.

Not run: Kani, mutation testing, fuzzing, the three bare-metal builds and anything on a board.

## The comparators read

The crate figures came from the crates.io API on 2026-12-23 (UTC) under the User-Agent
`nifeos-record-review`, from `/api/v1/crates/<name>` and
`/api/v1/crates/<name>/reverse_dependencies`. The searches were `watchdog`, `sp805`, `jh7110`,
`starfive` and `embedded-watchdog`.

- `arm-sp805` 0.3.0, read in full from its crates.io archive: `src/lib.rs` and `README.md`. Its
  public items are `SP805Registers`, `Watchdog`, `UniqueMmioPointer` (re-exported from
  `safe_mmio`) and the methods `Watchdog::new`, `enable`, `disable` and `update`. It depends on
  `bitflags`, `safe-mmio` and `zerocopy`, has no features and no errors.
- `jh71xx-pac` 0.11.1, read for shape: `src/wdt.rs` is an svd2rust `RegisterBlock` with accessors
  `load`, `value`, `control`, `int_clear`, `ris`, `ims`, `lock`, `itcr` and `itop`, typed by
  register. GPL-3.0-only.
- `jh71xx-hal` 0.7.2, read for shape: its modules are `clocks`, `ddr`, `delay`, `gpio`, `i2c`,
  `mmc`, `pll`, `pwm`, `register`, `spi` and `uart`, and, behind the feature `rt`,
  `critical_section` and `interrupt`, with no watchdog module. GPL-3.0-only.
- `watchdog-device` 0.2.0 and `sdwd` 1.0.0: measured and not read, because they serve the Linux
  `/dev/watchdog` API and the systemd watchdog protocol, not a hardware register block.
- `fugit` 0.6.0 and `embedded-hal` 1.0.0: measured and not read. `fugit` offers `HertzU32` and
  `HertzU64`; `embedded-hal` 1.0.0 has no watchdog trait.

| action | `arm-sp805` 0.3.0 | `jh7110_watchdog` at `0157be70` |
|---|---|---|
| arm | writes LOAD, then INTCLR, then the whole CONTROL word | clears enable, sets reset-enable, writes INTCLR, writes LOAD, sets enable |
| pet | `update` writes LOAD and never INTCLR | `pet_sequence` writes INTCLR and never LOAD |
| disarm | writes CONTROL as zero | clears the enable bit alone |

Both unlock first and lock last. The crate's three sequences match NetBSD's `jh7110_wdt_start`,
`jh7110_wdt_tickle` and `jh7110_wdt_stop`. `update` leaves a first expiry pending, and
`pet_sequence` drops it.

## The systems outside Rust

- NetBSD `sys/arch/riscv/starfive/jh7110_wdt.c`, revision 1.2, at commit
  `e1ebb11135686f6847fad4ebdc79138734919dea`, read in full: the same offsets and `0x1ACCE551`
  unlock key, `jh7110_wdt_start`, `jh7110_wdt_stop`, `jh7110_wdt_tickle`, `jh7110_wdt_setmode` and
  the clock and reset deassertion in `jh7110_wdt_attach`.
- Linux v6.12 `drivers/watchdog/starfive-wdt.c`, read: the same JH7110 offsets and the
  `double_timeout` flag, `starfive_wdt_start`, `starfive_wdt_keepalive`,
  `starfive_wdt_set_timeout` and `starfive_wdt_get_timeleft`. The review read it for behavior
  only.
- OpenBSD `sys/arch/riscv64/dev/` has no watchdog file, by a directory listing on 2026-12-23
  (UTC).

## The comparison on the axes

1. Misuse made unrepresentable: `Access` gives each access kind named fields and `LoadError` and
   `DiscoverErrorKind` are distinct types. Offsets have a pointer width and the decoded structs expose public
   fields (P0-1, P0-3). `arm-sp805` types its control and interrupt words with `bitflags` and owns
   an MMIO pointer, but takes a raw load count; `jh71xx-pac` types each register.
2. Errors: `LoadError` and `DiscoverError` implement `Display` and `core::error::Error`, and
   `DiscoverError` gives a `kind` and a `source`. `arm-sp805` and the two `jh71xx` crates have no
   error type. Linux returns an error number and NetBSD returns an `int`. A node with too many
   steps, or a specifier that is not a SYS-domain step, stays a flag (P0-2).
3. `no_std` and `alloc`: the crate is `no_std` with no allocator, no features and no `unsafe`.
   `arm-sp805` is also `no_std` with no features, and adds three dependencies and `unsafe` pointer
   creation in its example. `jh71xx-hal` has features.
4. Borrowing against owning: `discover` borrows the tree and returns owned values with
   `&'static [u8]` bindings and copied steps. `arm-sp805` holds the mapped pointer for its
   lifetime. Neither forces an allocation.
5. Iteration: the three sequences return fixed `[Access; N]` arrays with the standard iterator
   adapters and a compile-time length. `arm-sp805` executes each action itself and yields no
   sequence.
6. Ecosystem traits: both error types implement `core::error::Error`, and `DiscoverError::kind`
   follows the standard `ErrorKind` split. `Hash` is missing on five value types and
   `DiscoverError` is not `Copy` (P1-3). The public interface names types of two 0.x dependencies
   (P2-1), and rates are bare `u64`s rather than `fugit` types (P2-2).
7. The API Guidelines checklist: [the table](api-guidelines.md) marks all 54 items, with 20 met,
   8 not met and 26 not applicable.
8. Documentation shape: the README gives the build, test and proof commands and an example, and
   both fallible functions have `# Errors` sections. The crate page has no example and ten of
   eleven public functions have none (P1-2). The package ships the repository's own files
   (P1-1). The README's comparison section says no crate peer exists (P1-5).
9. Measured performance: not run. The interface does not shape performance, since each function
   is constant arithmetic or returns a fixed array and `discover` walks a few nodes at boot.
