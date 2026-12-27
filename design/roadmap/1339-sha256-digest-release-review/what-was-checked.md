# What the review read and ran

An appendix to [the milestone](../1339-sha256-digest-release-review.md).

## The crate

`partsfoundry/sha256_digest` at `bde4a89efeea643bfad8c3d51f5bb2500867a49a`, version
`0.1.0-pre.1`, edition 2024, `rust-version` 1.88, with no dependency, no feature and
`publish = false`. Read in full: `src/lib.rs`, `README.md`, `CHANGELOG.md`, `Cargo.toml`,
`CONTRIBUTING.md`, `SECURITY.md`, `docs/digest-text.md`, `docs/compared-crates.toml`,
`docs/stranger-test.md`, both falsification patches under `falsifications/` and
`.github/mutants-exempts`. The review also read `docs/stranger-test-runs/2026-12-23.md`.

## The commands

The commands ran in a scratch clone at `bde4a89efeea643bfad8c3d51f5bb2500867a49a`, and the
review wrote nothing to the crate repository.

- `cargo test` passed 8 unit tests and 3 doctests.
- `cargo clippy --all-targets -- -D warnings` passed.
- `cargo package --list --allow-dirty` listed 46 files, including `.github/`, `.githooks/`,
  `CODEOWNERS`, `CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `docs/`,
  `falsifications/`, `rustfmt.toml` and `Cargo.toml.orig` (P1-3).

The benchmark ran in a scratch crate with a path dependency on the clone and `sha2 = "=0.11.3"`.
The command was `cargo run --release --quiet`, on this Linux x86_64 host with an Intel Xeon
Platinum 8160 CPU and rustc 1.101.0. The host has no `sha_ni` CPU flag, so `sha2` used its portable `soft`
backend. The block gives the numbers, the medians and what each row includes.

Not run: Kani, the falsification replays, mutation, fuzzing, the semver check, the three
bare-metal builds and a docs.rs build.

## The comparators read

- `sha2` 0.11.3: `src/lib.rs`, `src/sha256.rs`, `src/block_api.rs`, `README.md` and `Cargo.toml`.
  It exposes `Sha256` and five more SHA-2 types through the `digest` 0.11 traits, returns
  `Output<Sha256>`, implements `Debug` as `Sha256 { ... }`, and dispatches to hardware backends
  on x86, x86_64, aarch64, loongarch64 and wasm32 when available.
- `bitcoin_hashes` 1.2.0: `src/sha256/mod.rs`, `src/internal_macros.rs`, `src/macros.rs` and
  `Cargo.toml`. `sha256::Hash` is a struct over `[u8; 32]`, `HashEngine` hashes a stream and
  exports a `Midstate`, and the `hex` feature adds `Display` and `FromStr` for bare hex.
- `ring` 0.17.14: `src/digest.rs` and `src/lib.rs`. `digest::Digest` is an opaque struct over the
  output and its algorithm, `AsRef<[u8]>` gives the bytes, `Context` has `new`, `update` and
  `finish`, and `SHA256` is a static `Algorithm`. It is `no_std`, built from C and assembly.
- `hmac-sha256` 1.1.17: `src/lib.rs`, `README.md` and `Cargo.toml`. `Hash` has `new`, `update`,
  `finalize` and a constant-time `finalize_verify`, and returns `[u8; 32]`.
- `sha256` 1.6.0: `src/lib.rs` and `Cargo.toml`. It wraps `sha2` 0.10 in `std` functions and
  traits that return a lowercase hex `String`, taking strings, vectors, byte slices and paths; it
  has no public streaming hasher.
- `digest` 0.11.3: `src/digest.rs`, `src/lib.rs` and `src/buffer_macros/fixed.rs`. It defines the
  `Digest`, `Update`, `FixedOutput`, `Reset` and related traits and the `Output` type; it does
  not implement a hash.

The systems outside Rust were not read anew; 1328's reading of OpenBSD's
`lib/libc/hash/sha256.c`, NetBSD's `common/lib/libc/hash/sha2/sha2.c` and Linux's
`lib/crypto/sha256.c` stands, and the ranked comparators each draw more than 10,000 downloads in 90 days.

## What was not run

- No `bitcoin_hashes`, `ring`, `hmac-sha256` or `sha256` benchmark; the measured comparison is against the ranked first
  comparator `sha2` 0.11.3.
- No hardware-accelerated path, because the host CPU lacks SHA extensions.
- Kani, mutation, fuzzing, semver and the bare-metal targets.
