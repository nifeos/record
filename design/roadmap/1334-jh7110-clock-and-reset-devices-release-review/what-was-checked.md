# What the review read and ran

An appendix to [the milestone](../1334-jh7110-clock-and-reset-devices-release-review.md).

## The crate

`partsfoundry/jh7110_clock_and_reset_devices` at commit
`bab9ea65e496d6f8713de15735be37a4f1534dfb`, version 0.1.0-pre.1, edition 2024, `rust-version`
1.88, no features, and `jh7110_clock_and_reset = "0.1.0"` from crates.io. The lock file pins 0.1.0
(P2-3). Read in full: `Cargo.toml`, `README.md`, `CHANGELOG.md`, `src/lib.rs`, `src/tests.rs`,
`src/verification.rs`, `docs/stranger-test.md`, `docs/stranger-test-run-2026-12-12.md` and
`docs/compared-crates.toml`. Listed and not read: `falsifications/`, `fuzz/`, `.github/` (except
`.github/kani-harness-seconds`, `.github/mutants-exempts` and the workflow callers), `LICENSE-*`,
`CONTRIBUTING.md` and `SECURITY.md`.

## The commands

The commands ran in a scratch clone at `bab9ea6`, so the review wrote nothing to the crate
repository, on a Linux x86_64 host with rustc 1.100.1 and cargo 1.100.1.

- `cargo test --quiet`: 28 unit tests and 7 doctests pass. The doctests are the README's two
  examples and five `compile_fail` examples.
- `cargo test --quiet --doc`: 2 README tests and 5 `compile_fail` tests pass.
- `cargo clippy --all-targets --quiet`: exit 0.
- `RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --quiet`: exit 0.
- `cargo package --list --allow-dirty`: 80 files, including `.githooks/`, `.github/`, `CODEOWNERS`,
  `CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `docs/` and `rustfmt.toml` (P1-3).
- `cargo tree`: the crate resolves `jh7110_clock_and_reset` 0.1.0 from the lock file (P2-3).
- `cargo update -p jh7110_clock_and_reset --precise 0.1.1` in a copy of the clone, then `cargo
  test --quiet`: 28 unit tests and 7 doctests pass. The manifest's `"0.1.0"` requirement accepts
  0.1.1; the lock file does not use it.
- `grep -c '#\[kani::proof\]' src/verification.rs`: 35; `ls falsifications | wc -l`: 35.
- `git rev-parse HEAD` printed the commit above.

Not run: Kani, mutation testing, fuzzing, the three bare-metal builds and anything on a board.

## The comparators read

The crate figures came from the crates.io API on 2026-12-24 (UTC) under the User-Agent
`nifeos-record-review`, from `/api/v1/crates/<name>` and `/api/v1/crates/<name>/reverse_dependencies`.
The searches were `jh7110`, `starfive`, `jh71xx`, `visionfive` and `clock-gen`.
`jh7110_clock_and_reset_devices` is not on crates.io.

- `jh7110_clock_and_reset` 0.1.1, read from its crates.io archive: `src/lib.rs`, `src/walk.rs`,
  `src/rate.rs` and `src/error.rs`. It has no dependency and no feature, 265 clock and 181 reset
  constants, plans for five of the eight devices this crate lists, `Plan<D>`, `Domain<D>`,
  `RegisterAccess<D>`, `bring_up`, `tear_down`, `clock_hertz` and 28 Kani harnesses. Its 0.1.0,
  the lock file's version, has the same plans and walks this crate calls and lacks the 0.1.1
  image signal processor and video output domains.
- `jh71xx-pac` 0.11.1, read for shape: `src/lib.rs` and the `syscrg`, `stgcrg` and `aoncrg`
  register blocks, with an accessor for each clock register and each reset word. GPL-3.0-only.
- `jh71xx-hal` 0.7.2, read for shape: `src/lib.rs`, `src/clocks.rs`, `src/clocks/{aoncrg,stgcrg,syscrg}.rs`
  and `src/pll.rs`. `Clocks` owns one struct for each of five domains and has nine methods, among
  them `select_bus_root`, `set_ddr_axi`, `set_noc_stg_axi` and `reset_apb0`; `Pll` has
  `set_pll0`, `set_pll1` and `set_pll2`. GPL-3.0-only.
- `starfive-jh7110-dwmmc` 0.1.8, `axplat-riscv64-visionfive2` 0.1.4, `fugit` 0.6.0 and
  `embedded-hal` 1.0.0: measured and not read. `fugit`'s rate aliases are as the release review of
  1212 read them; `embedded-hal` 1.0.0 has no clock or reset trait.

## The systems outside Rust

- Linux v7.4, fetched from the tagged raw addresses: `drivers/clk/starfive/clk-starfive-jh7110-sys.c`,
  `drivers/clk/starfive/clk-starfive-jh71x0.c` and `drivers/reset/starfive/reset-starfive-jh71x0.c`.
  The clock driver registers a table of muxes, dividers and gates, and `jh71x0_clk_enable`,
  `jh71x0_clk_disable`, `jh71x0_clk_set_parent` and `jh71x0_clk_set_rate` serve them.
  `jh71x0_reset_update` reads the assert word, changes one bit, writes it, then polls the status
  word with `readl_poll_timeout_atomic(reg_status, value, (value & mask) == done, 0, 1000)`, a 1
  ms timeout. Its comment says a deassert against a gated clock might otherwise hang forever.
  Linux leaves the order to each consumer driver and has no table by register base.
- NetBSD `sys/arch/riscv/starfive/jh7110_clkc.c` at commit
  `9a62250b4c30ec850d171e8ebbdd8e605c902e13`, read in part: one table-driven driver for the sys,
  stg, aon and vout domains, and `jh7110_clkc_reset_set` changes the assert bit and polls the
  status word up to `JH7110_RESET_RETRIES` (1000) times, then returns `ETIMEDOUT`. It has no
  per-device table.
- OpenBSD `sys/arch/riscv64/dev/stfclock.c` at commit
  `67bfa48e18f3f4f81c6fac4fde6b56b5a5ffc2c1`, read in part: switch-based
  `stfclock_enable_jh7110_{aon,stg,sys}` and `stfclock_reset_jh7110_*` functions, the reset
  functions clear or set a bit and return without a wait, and `stfclock_set_frequency_jh7110_sys`
  selects a parent and divider. It has no per-device table.
- FreeBSD's four drivers at `f5f924e` were not re-read; the review reuses the reading of milestone
  1330.

## The comparison on the axes

1. Misuse made unrepresentable: `WindowName`, `Part`, `Device`, `Counts`, `Error` and
   `BringUpError` are `#[non_exhaustive]`, `Rate`'s fields are private, `Registers` takes a window
   and a `u32` offset, and `Part` carries the plan's domain. `Device::clock` and `Device::reset`
   answer a `(WindowName, u32)` pair with an index past the device's own refused as `Option`.
   `jh7110_clock_and_reset` types each identifier by its domain with `ClockId<D>` and
   `ResetId<D>`, `jh71xx-pac` types each register accessor, and `jh71xx-hal` owns the registers.
   The two register traits and the two walks are why the crate folds into `jh7110_clock_and_reset`
   (ruled 2026-12-24 UTC).
2. Errors: `Error` and `BringUpError` implement `Display` and `core::error::Error`, carry
   `#[non_exhaustive]` and a variant for each cause, and derive `Clone`, `Copy`, `PartialEq` and
   `Eq`. `Device::bring_up` runs to its end and answers `Ok(Counts)` or `BringUpError` carrying
   the counts; `read_clock` and `read_reset` return `Result`. `jh7110_clock_and_reset` has its
   own `Error<E>` and `BringUpError`; the two `jh71xx` crates and the `starfive` neighbor have no
   error type, Linux returns an error number, and NetBSD returns `ETIMEDOUT`. `Hash` is missing
   on the seven value types (P1-1).
3. `no_std` and `alloc`: the crate is `no_std` with no allocator, no feature and no `unsafe`
   (`unsafe_code = "forbid"`). `jh7110_clock_and_reset` is also `no_std` with no dependency;
   `jh71xx-pac` and `jh71xx-hal` are GPL-3.0-only and featureful, and the kernel drivers are not
   libraries.
4. Borrowing against owning: `Device::at` returns a `&'static Device`; every operation borrows
   the caller's `Registers` and returns copied values (`Counts`, `Rate`, a word, a bit). The
   crate allocates nothing and accepts no owned input. `jh7110_clock_and_reset` borrows its step
   slices; the two crates force no copy or allocation on a caller.
5. Iteration: `DEVICES` and `Device::parts` are slices, `Part` holds a `Plan` whose `steps()`
   returns a slice, and `Device::clock` and `Device::reset` are index lookups with `u8` bounds.
   The crate has no public iterator type. `jh7110_clock_and_reset` returns slices and
   `Gmac0BringUp::steps()`; `jh71xx-hal` has no per-device iterator.
6. Ecosystem traits: both error types implement `core::error::Error`, `Display` and `Debug`,
   `Counts` derives `Default`, and `Hash` is missing on the seven types (P1-1). The public
   interface names types of the 0.x dependency (P2-1), rates are bare `u64`s rather than `fugit`
   types (P2-2), and no `embedded-hal` trait applies.
7. The API Guidelines checklist: [the table](api-guidelines.md) marks all 54 items, with 25 met,
   6 not met and 23 not applicable.
8. Documentation shape: the README gives worked examples, build, test, proof and fuzz commands,
   limitations and the comparison with Linux and `jh7110_clock_and_reset`; all four fallible
   methods have an `# Errors` section. The crate page and the public items have no example
   (P1-2), and the package names the repository's own files (P1-3).
9. Measured performance: not run. The interface does not shape performance, since each operation
   touches at most eight words and walks at most nine steps once at boot.
