# What the review read and ran

An appendix to [the milestone](../1333-jh7110-audio-output-release-review.md).

## The crate

`partsfoundry/jh7110_audio_output` at `b8f4e21`, version 0.1.0-pre.2, edition 2024,
`rust-version` 1.88, no dependencies and no features. Read in full: `src/lib.rs`,
`src/converter.rs`, `src/direct_memory_access.rs`, `src/ring.rs`, `src/verification.rs`,
`README.md`, `CHANGELOG.md`, `Cargo.toml` and `docs/stranger-test.md`.

## The commands

The commands ran in a scratch clone at `b8f4e21`, and the review wrote nothing to the crate
repository.

- `cargo test` passed 45 unit tests and 1 doctest.
- `cargo clippy --all-targets -- -D warnings` passed.
- `cargo package --list` named the repository files: `.github/`, `.githooks/`, `CODEOWNERS`,
  `CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `rustfmt.toml` and
  `docs/stranger-test-runs/`.
- A scratch test called `engine_at(0)` and `engine_at(99)` on a ring of 8 blocks; both gave a
  count of 0 (P0-12).

Not run: Kani, mutation, fuzzing, semver and any board.

## The comparators read

- `jh71xx-pac` 0.11.1, for its shape: `src/dma.rs` and `src/syscrg.rs`, with its `dma` register
  block and `clk_pwmdac` gate, and no PWMDAC block or chain. GPL-3.0-only.
- `jh71xx-hal` 0.7.2, for its shape: `src/pwm.rs`, `src/clocks.rs` and `src/gpio`. Its PWM is the
  OpenCores PTC PWM, and it has no audio or DMA chain. GPL-3.0-only.
- `jh7110_clock_and_reset` 0.1.1, for its clock and reset names.
- `dasp_ring_buffer` 0.11.0, `src/lib.rs`: generic `Fixed` and `Bounded` PCM ring buffers using
  `std` or `alloc`.
- `embedded-dma` 0.2.0, `src/lib.rs`: unsafe buffer traits and raw pointers.
- `fugit` 0.6.0, `src/aliases.rs` and `src/rate.rs`.

## The systems outside Rust

- Linux v6.12, `sound/soc/starfive/jh7110_pwmdac.c` (528 lines, SHA-256
  `320929b0707151094ddd0607a156f8f9a4b43cc773873a5f56e5d061f6945ccd`).
- Linux v6.12, `drivers/dma/dw-axi-dmac/dw-axi-dmac-platform.c` (1,690 lines, SHA-256
  `7cf548a43e7d34f305095aec72149eb55868515f53e7544163d7185f1dfd1349`) and `dw-axi-dmac.h` (405
  lines, SHA-256 `5ae1dd413d75594ff8794f1f5823024a7944c3354f08d7d35d4ecdd6f8ed778e`). The review
  read them for behavior and interface shape only.
- Zephyr `drivers/dma/dma_dw_axi.c` at `ea54424bc5f4` (991 lines, SHA-256
  `740bc8da0bb222bc0ef3e8a32c64528337d634232afc5dbc3773ffd7af6f4311`).

## What was not run

- No benchmark: the block says why the interface does not shape performance.
- No board run.
- Kani, mutation, fuzzing and the semver check did not run.
