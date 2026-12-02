# What the review read and ran

An appendix to [the milestone](../1212-jh7110-clock-and-reset-release-review.md).

## The crate

`partsfoundry/jh7110_clock_and_reset` at `1606151b1eafc3713750240ba8c1bd6fd6259230`, version
0.1.0-pre.1, edition 2024, `rust-version` 1.88, no dependencies and no features. The tag
`v0.1.0-pre.1` is an earlier commit. Read in full: `Cargo.toml`, `README.md`, `CHANGELOG.md` and
`src/lib.rs`. Listed and not read: `src/tests.rs`, the ten Kani harnesses of
`src/verification.rs`, `falsifications/` and `docs/`. The crate has no `examples/`, `tests/` or
`fuzz/` directory.

## The commands

A `git archive` export of `1606151b` served every command. The host is Linux on x86_64 with
rustc 1.100.1, and the build directory lay outside the export.

- `cargo build` passes.
- `cargo test`: 51 unit tests and 2 doctests pass.
- `cargo +1.88 test`, the declared minimum: the same 51 and 2 pass.
- `RUSTDOCFLAGS="-D warnings" cargo doc --no-deps` passes.
- `cargo clippy --all-targets` passes with no warning.
- `cargo build --lib` passes for the three bare-metal targets CI builds
  (`riscv64imac-unknown-none-elf`, `aarch64-unknown-none-softfloat`, `x86_64-unknown-none`) and
  for `i686-unknown-linux-gnu`.
- `cargo package --list --allow-dirty` lists ten files (P1-3).
- `grep -c must_use src/lib.rs` prints 20, and `grep -c non_exhaustive src/lib.rs` prints 6
  (P0-9).
- `grep -rn unsafe src` finds no `unsafe` block (P2-3).
- The crate has no features, so there is no feature combination to build.

## The probe

A scratch program depending on the export by path. Its lookup closure answers for one phandle as
mainline's `syscrg` does: one clock cell, one reset cell, and the `compatible`
`starfive,jh7110-syscrg`.

- `DevicePlan::from_specifiers` with I2C5's `clocks` (identifier 143) and `resets` (identifier 81)
  gives `[EnableClock(143), DeassertReset(81)]`. With the two arguments swapped it gives
  `[EnableClock(81)]`, `skipped` 1 and `truncated` false (P0-3).
- `SYSTEM_TOP_GROUP.clock_offset(15)` and `SYSTEM.clock_offset(15)` both answer `Some(60)`, and
  `ALWAYS_ON.clock_offset(15)` answers `None`. Clock 16 answers `Some(64)` in the first two
  (P0-2).
- `with_parent(0, 17)` and `with_parent(0, 1)` both give `0x100_0000`, and `with_divider(0,
  0x0100_0002)` gives `2` (P0-7).
- `BringUpReport::default()` answers `true` to `all_resets_are_released` and `false` to the other
  two questions (P0-6).

## The comparators read

The five crates of the prior-art table came from crates.io as `.crate` files, each unpacked on
its own. Their figures are what the crates.io API returned on 2026-12-01 (UTC) under the
User-Agent `release-review-lane`. The searches were `jh7110`, `starfive` and `clock reset`,
sorted by recent downloads.

- `jh71xx-hal` 0.7.2, for its shape: `clocks::Clocks` (`src/clocks.rs`) owns one struct for each
  of five domains and has nine methods, among them `select_cpu_root`, `select_bus_root`,
  `set_ddr_axi`, `set_noc_stg_axi` and `reset_apb0`, each taking a typed selection. `pll::Pll`
  (`src/pll.rs`) has `set_pll0`, `set_pll1` and `set_pll2`, and the enums `Dacpd` and `Dsmpd`.
  The crate has `i2c`, `mmc`, `gpio`, `pwm`, `spi` and `uart` modules beside `clocks`.
  GPL-3.0-only.
- `jh71xx-pac` 0.11.1, for its shape: a register block for each domain (`src/stgcrg.rs`,
  `src/syscrg.rs`, `src/aoncrg.rs`) with an accessor for each clock register, such as
  `clk_sec_ahb`, and `rst(n)` for the reset words. GPL-3.0-only.
- `fugit` 0.6.0: the aliases `HertzU32` and `HertzU64` over `Rate` (`src/aliases.rs`).
- `starfive-jh7110-dwmmc` 0.1.8 and `axplat-riscv64-visionfive2` 0.1.4: measured and unpacked,
  not read.

## The systems outside Rust

- Linux v6.12, fetched from the tagged raw addresses. `drivers/clk/starfive/clk-starfive-jh71x0.c`
  (327 lines; SHA-256 `29869c3c5def77fda8bd9103014255919f7dc75d68fd3d54534d97ac191702d1`) has
  `jh71x0_clk_enable`, `jh71x0_clk_disable`, `jh71x0_clk_recalc_rate`, `jh71x0_clk_set_rate`,
  `jh71x0_clk_get_parent` and `jh71x0_clk_set_parent`.
  `drivers/reset/starfive/reset-starfive-jh71x0.c` (134 lines; SHA-256
  `ed9a8d03dc434c124a7a500f6b0ff292efb2c4a4924ffc674c9c34f4d272f744`) has `jh71x0_reset_update`,
  which ends in `readl_poll_timeout_atomic(reg_status, value, (value & mask) == done, 0, 1000)`,
  and `jh71x0_reset_assert`, `jh71x0_reset_deassert` and `jh71x0_reset_status`.
  `include/dt-bindings/clock/starfive,jh7110-crg.h` (301 lines; SHA-256
  `55df963e7dae2e2490f03a31984b84155ebbab75d1bef5942bc877f1d28647f4`) defines 236 names that
  begin `JH7110_SYSCLK_`, `JH7110_AONCLK_` or `JH7110_STGCLK_`, the three `_END` counts among
  them. GPL; read for its interface shape only.
- OpenBSD `sys/arch/riscv64/dev/stfclock.c`, revision 1.15 (1,132 lines, fetched from the `master`
  raw address; SHA-256 `2cb8adc64e7a2f243d1b07d1ba80fb4317cf43ad8d606219b0064304b8980624`). For
  each of the always-on, STG and SYS domains it has a `get_frequency`, a `set_frequency`, an
  `enable` and a `reset` function, such as `stfclock_enable_jh7110_sys(void *, uint32_t *, int)`.

## What was not run

- No benchmark: the block says why the interface does not shape performance.
- No command ran on a board, so the review did not check that any plan's order suits the silicon.
- Kani, mutation testing and the falsification patches were not run.
- The mainline and vendor device trees and the vendor U-Boot the crate cites were not read; the
  review took the crate's transcription of them as given.
- The review did not read `docs/` or the crate's pull requests.
