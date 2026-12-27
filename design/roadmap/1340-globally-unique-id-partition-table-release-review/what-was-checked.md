# What the review read and ran

An appendix to [the milestone](../1340-globally-unique-id-partition-table-release-review.md).

## The crate

`partsfoundry/globally_unique_id_partition_table` at `dcf6916`, version `0.1.0-pre.1`, edition
2024, `rust-version` 1.89, with `uuid` 1.28 default features off and `master_boot_record`
0.1.0-pre.1 at revision `9ba4855`. Read in full: `src/lib.rs`, `src/header.rs`, `src/entry.rs`,
`src/error.rs`, `src/table.rs`, `src/guid.rs`, `src/crc.rs`, `src/span.rs`,
`src/master_boot_record.rs`, `src/testing.rs`, `src/verification.rs`, `tests/table.rs`,
`tests/real_disks.rs`, `README.md`, `CHANGELOG.md`, `Cargo.toml`, `docs/design.md`,
`docs/stranger-test.md` and `docs/stranger-test-runs/2026-12-23.md`. The review read the
dependency's `protective::ValidateError` in the cargo checkout at `9ba4855`.

## The commands

The commands ran in a scratch clone at `dcf6916`; the review wrote nothing to the crate repository.

- `cargo test --release` passed 12 unit tests, 17 tests in `tests/real_disks.rs` with the
  163-second single-byte entry-array sweep ignored, 38 tests in `tests/table.rs`, and 4
  documentation tests including the README example.
- `cargo clippy --all-targets -- -D warnings` passed.
- `cargo doc --no-deps` passed.
- `cargo package --list` named 78 files: `.githooks/` 5, `.github/` 21, `docs/` 3, `falsifications/`
  17, `src/` 11, `tests/` 6, and the root files `CHANGELOG.md`, `CODEOWNERS`, `CONTRIBUTING.md`,
  `Cargo.lock`, `Cargo.toml`, `Cargo.toml.orig`, `LICENSE-APACHE`, `LICENSE-MIT`, `README.md`,
  `SECURITY.md`, `_typos.toml`, `deny.toml`, `rustfmt.toml`, `.cargo_vcs_info.json` and
  `.gitignore`.

Not run: Kani, mutation, fuzzing, `cargo-semver-checks`, a benchmark, and the bare-metal builds.
The crate's 2026-12-23 stranger run in `docs/stranger-test-runs/2026-12-23.md` records 17 passing
Kani harnesses and all 17 falsification patches; the crate's first-publish appendix records the
mutation run and the weekly run.

## The comparators read

- `gpt` 4.1.0, for its shape: `src/lib.rs`, `src/header/mod.rs`, `src/partition.rs` and
  `src/disk.rs`. It is `std`-only, owns a `BTreeMap` of partitions and opens files through
  `std::io`; its header and partition fields are public.
- `gptman` 3.1.1, for its shape: `src/lib.rs`. It is `std`-only, owns a `Vec` of partition entries
  and returns `Result` from `GPTPartitionEntry::size`; its error enum derives `thiserror::Error`
  and is `#[non_exhaustive]`.
- `hadris-part` 3.0.0-rc.5, for its shape: `src/lib.rs`, `src/gpt_table.rs`, `src/partition.rs`,
  `src/raw.rs` and `src/error.rs`. Its `Gpt` and write paths need `alloc`, its `GptEntry` fields
  are private behind accessors, its `RawGptHeader` fields are public byte arrays, and its public
  `TableError` has private fields and a public `Detail` enum.
- `gpt_disk_types` 0.16.1, for its shape: `src/lib.rs`, `src/header.rs`, `src/partition_entry.rs`,
  `src/partition_array.rs`, `src/block.rs` and `src/mbr.rs`. It is `no_std` with `bytemuck` and
  `std` features, re-exports `uguid`, `ucs2` and `crc`, types `Lba`, `LbaLe` and `BlockSize`, keeps
  `GptPartitionEntryArray` private behind methods and gives `GptHeader` and `GptPartitionEntry`
  public fields. Its error types implement `core::error::Error`; it has no Kani proofs.
- `gpt_disk_io` 0.17.0, for its shape: `src/lib.rs`, `src/disk.rs` and `src/block_io.rs`. It is
  `no_std` with `alloc` and `std` features, binds a `BlockIo` trait to `Disk<Io>`, clips buffers to
  the device's block size and returns `BufferTooSmall`.
- `uguid` 2.2.1, for its shape: `src/lib.rs`, `src/guid.rs` and `src/error.rs`. It stores a GUID
  in on-disk order, is `no_std` with `bytemuck` and `serde` features, and its parse error
  implements `Display` and `core::error::Error`.
- `mbrman` 0.7.0, for its shape: `src/lib.rs`. It is `no_std` with `alloc` and `std` features,
  covers MBR tables and their extended partitions, and gives `MBRPartitionEntry` public fields.
- `uuid` 1.30.0 and `master_boot_record` 0.1.0-pre.1: measured and read only for the integration;
  `uuid` is the re-exported identifier type, and `master_boot_record` provides `ValidateError`,
  `protective::write` and `protective::validate`.
- The systems outside Rust: the reading in milestone 1093 (`globally_unique_id_partition_table`:
  what an outside maintainer would fix before 0.1.0), in its prior-art appendix, not re-read.

## The comparison on the axes

1. Misuse made unrepresentable: `gpt_disk_types` is strongest, with `Lba`, `LbaLe`, `BlockSize`
   and `GptPartitionEntrySize` values that keep byte offsets and block counts apart.
   `hadris-part` keeps `GptEntry` and `Gpt` fields private behind accessors and a validated
   `PartitionName`. `gptman` and `gpt` expose public header and partition fields, and `gpt`
   stores the signature as a `String`. This crate keeps `PartitionTable` private and validates it
   at parse and create, but `Header`, `Entry` and `Span` expose public fields (P0-1, P0-2) and
   the LBA and block-size arguments are bare `u64` and `usize` (P2-2).
2. Errors: this crate has one `Error` enum with `Display` and `core::error::Error`, and
   `BackupMismatch` carries the mismatch field. `Error` folds causes, its named-field variants are
   exhaustive, `BackupMismatch` is not an `Error`, and `source` returns nothing (P0-4, P0-5, P1-4).
   `gptman` derives `Display` and `std::error::Error` on a `#[non_exhaustive]` enum with distinct
   variants. `gpt` has `GptError` and `HeaderError`, both `Display` and `std::error::Error`.
   `gpt_disk_types` has several small error enums with `Display` and `core::error::Error`, some
   without `#[non_exhaustive]`. `hadris-part` returns a public `TableError` with private fields and
   a public `Detail` enum. `uguid` returns a three-variant `GuidFromStrError` with the
   failing byte index. `gptman` and `hadris-part` return `Result` where this crate's `Span` and
   `Entry::blocks` return `Option` (P0-3).
3. `no_std` and `alloc`: this crate is `#![no_std]`, sets `#![forbid(unsafe_code)]`, uses no
   allocator and declares no feature; its two dependencies work without `std`. `gpt` and `gptman`
   require `std` and own heap collections. `hadris-part` is `no_std`, but `Gpt`, `Disk` and the
   write paths need its `alloc` feature and its default `std` feature enables `alloc`.
   `gpt_disk_types` is `no_std` with no allocation and its `bytemuck` and `std` features add
   traits or no signature. `gpt_disk_io` is `no_std` with `alloc` and `std` features around a
   `BlockIo` trait. `uguid` and `mbrman` are `no_std` with optional features. No feature of this
   crate changes a signature.
4. Borrowing against owning: `PartitionTable<'a>` borrows the entry array for its lifetime, and
   `Header`, `Entry`, `Span` and `Error` are `Copy` values. The crate allocates nothing and moves
   no bytes beyond fixed-size copies. `gpt` owns a `BTreeMap<u32, Partition>` with `String`
   names. `gptman` owns `Vec<GPTPartitionEntry>` and serializes through `wincode`. `hadris-part`
   owns a `Vec` of entries. `gpt_disk_types` borrows the caller's storage in
   `GptPartitionEntryArray`. `gpt_disk_io` borrows a `BlockIo` implementation and caller buffers;
   `mbrman` may own a growing partition list under `alloc`. The caller keeps the buffers and
   chooses the read ranges here.
5. Iteration: `PartitionTable::partitions` returns `impl Iterator<Item = (usize, Entry)> + '_`
   over used entries, with the array index that tools print as the partition number, and a
   caller gets the standard adapters. `gptman::GPT::iter` yields `(u32, &GPTPartitionEntry)`;
   `gpt` exposes its `BTreeMap`; `gpt_disk_io` iterates partition entries through a method on
   `Disk`; `mbrman::MBR::iter` yields `(usize, &MBRPartitionEntry)`. This crate decodes each
   yielded entry from the borrowed bytes rather than borrowing a stored entry.
6. Ecosystem traits: the crate re-exports `Uuid` from `uuid`, so a caller needs no second
   dependency to name a GUID. `Header`, `Entry` and `Span` derive `Debug`, `Clone`, `Copy`,
   `PartialEq` and `Eq`, and no `Hash` (P1-1); `gpt_disk_types` derives `Hash`, `Ord` and
   `PartialOrd` on its value types. `Error` and `BackupMismatch` derive the common comparison
   traits, and P1-4 adds the missing `Error` impl and `source`. `uuid` 1.30.0 is a 1.x type and
   `master_boot_record` 0.1.0-pre.1 is a 0.x crate whose error type is re-exported (P2-4). No
   `embedded-io`, `rand_core`, `smoltcp` or `core::fmt::Write` integration applies; this crate
   does no I/O and formats no text.
7. The API Guidelines checklist: [the table](api-guidelines.md) marks all 54 items, with 18 met,
   12 not met and 24 not applicable.
8. Documentation shape: the README covers the contract, what is proven, the disk layout, build,
   test and proof commands, the fixture recipe, BUGS, the minimum Rust version and the license. The
   2026-12-23 stranger run verified all 17 proofs and patches. The crate page in `src/lib.rs` has
   no example. The crate includes the README only for doctests, two public items carry examples,
   only the two `master_boot_record` functions carry `# Errors` sections, and the `is_block_size_ok`
   doc denies a parameter that `create` takes (P1-2). `gptman` gives examples and `# Errors`
   sections on its entry methods, `gpt_disk_types` gives crate and type examples, and `hadris-part`
   documents its table edits and errors.
9. Measured performance: not run, as the block's section says. The interface forces no allocation
   and no I/O, and parsing reads caller-owned slices. The comparators carry I/O, allocation or
   trait dispatch that a benchmark would measure instead of the interface shape.
