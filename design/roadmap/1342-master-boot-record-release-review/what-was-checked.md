# What the review read and ran

An appendix to [the milestone](../1342-master-boot-record-release-review.md).

## The crate

`partsfoundry/master_boot_record` at commit `1ceaeebffb3b06fe2b4c1f17dabc001e71e55864`, version
`0.1.0-pre.1`, edition 2024, `rust-version` 1.88, no features, no dependencies and `publish = false`.
Read in full: `Cargo.toml`, `README.md`, `CHANGELOG.md`, `src/lib.rs`, `src/record.rs`,
`src/protective.rs`, `src/verification.rs`, `docs/stranger-test.md`, `.github/mutants-exempts` and
`fuzz/fuzz_targets/master_boot_record_parse.rs`. Read in part: `docs/stranger-test-runs/2026-12-23.md`.
Listed and not read: the three falsification patches, `.github/workflows/` and `Cargo.lock`. The review read `main` at the commit above,
and `main` was still at that commit on 2026-12-27 (UTC).

## The commands

The commands ran in a scratch copy, so the review wrote nothing to the crate repository. The host is
x86_64 Linux with an Intel Xeon Platinum 8160 CPU and rustc 1.101.0.

- `cargo test --quiet`: 11 host tests and 4 doctests pass.
- `cargo clippy --all-targets --quiet -- -D warnings`: exit 0.
- `RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --quiet`: exit 0.
- `cargo package --list --allow-dirty`: 13 files, and `CHANGELOG.md` is absent (P1-5).
- `grep -c '#\[kani::proof\]' src/verification.rs`: 3. `ls falsifications | wc -l`: 3.
- `git rev-parse HEAD` printed the commit above.

Not run: Kani, mutation testing, fuzzing, the three bare-metal builds and anything on a board.

## The comparators read

The crate figures came from the crates.io API on 2026-12-27 (UTC) under the User-Agent
`nifeos-record-review`, from `/api/v1/crates/<name>` and
`/api/v1/crates/<name>/reverse_dependencies`. The searches were `mbr`, `master boot record`,
`partition table`, `mbr partition` and `gpt`.

- `mbrman` 0.7.0, read in full: `src/lib.rs`, `Cargo.toml` and `README.md`. It is `#![no_std]` with
  an `alloc` feature and a default `std` feature; `MBR` needs `alloc` and holds a
  `Vec<LogicalPartition>`. Its public items are `MBR`, `MBRHeader`, `MBRPartitionEntry`,
  `LogicalPartition`, `MBRReader`, `EBRWalk`, `Chunk`, `Chunks`, `CHS`, `Error`, `Result`,
  `BOOT_ACTIVE` and `BOOT_INACTIVE`. `Error` is `#[non_exhaustive]`, implements `Display` and
  `core::error::Error`, and has `InvalidSignature`; it derives `Debug` only. The structs have public
  fields and the entry types have `from_bytes` and `to_bytes`. It reads and writes through `std` I/O
  and iterates partitions with `iter` and finds free ranges with `find_free_sectors`.
- `mbr-nostd` 0.1.0, read in full: `src/lib.rs`, `src/error.rs`, `src/partitions.rs` and
  `Cargo.toml`. It is `#![no_std]` and depends on `byteorder` 1.2.7 with default features off. Its
  types are `MasterBootRecord`, `PartitionTableEntry`, `PartitionType`, `PartitionTable`, `MbrError`
  and `ErrorCause`. `from_bytes` returns `Result<_, MbrError>` and rejects an unknown type byte;
  `serialize` writes a table into a caller's buffer. `MbrError` holds an `ErrorCause` and implements
  `Copy`, `Clone`, `Debug`, `Eq`, `PartialEq` and `Hash`, and no `Display`.
- `hadris-part` 3.0.0-rc.5, read in part: `src/lib.rs`, `src/mbr.rs`, `src/raw.rs`, `src/error.rs`,
  `src/hybrid.rs`, `src/partition.rs`, `src/disk.rs`, `src/mbr_type.rs`, `src/codec.rs`, `src/io.rs`,
  `Cargo.toml` and `README.md`. It is `#![no_std]` with optional `alloc` and default `std` and
  `sync`; it depends on `bytemuck`, `crc`, `hadris-fs`, `hadris-io`, `hadris-macros` and
  `hadris-storage`. `RawMbr` and `RawMbrEntry` hold the 512-byte layout and `Mbr`, `Disk`, `Gpt`,
  `Hybrid`, `Partition`, `Partitions` and `Runs` sit over them, `Mbr` and `Disk` behind `alloc`.
  `MbrEntry` keeps private fields with `const` accessors; `Mbr` adds, removes, resizes and edits
  partitions, and `io::write` writes a table through a block device. `TableError` and `Detail` are its errors, and
  `PartitionFlags` is a bit flag type.
- `mbrs` 0.3.1, read in part: `src/lib.rs` and `README.md`. It enables `std` by default and has a
  `no-std` feature with `thiserror-no-std`; it depends on `arbitrary-int` and `arrayref`. Its types
  are `Mbr`, `MbrPartTable`, `PartInfo`, `IncompletePartInfo`, `PartType`, `ChsEntry`, `AddrScheme`,
  `MbrError` and `PartInfoErr`. `PartInfo` keeps private fields behind accessors, and `TryFrom`
  conversions read and write the 16-byte entry and 512-byte record.
- `mbr-partition-core` 0.6.3, read in part: `src/lib.rs`, `src/mbr.rs` and `src/partition.rs`. It
  uses `std`, `thiserror` and `forensicnomicon`, with optional `serde`, `trace` and `vfs` features.
  `parse_mbr_sector` returns `Result<MbrSector, Error>` with `TooShort(usize)` and
  `BadSignature(u16)`, and `PartitionEntry` holds public fields and reads one entry from its bytes.
- `mbr` 0.2.2, read in full: `src/lib.rs` and `src/partition.rs`. It uses `std`, opens a file by
  path in `read_partitions`, returns `std::io::Error`, and exposes `Partition` with public fields.
- `gptman` 3.1.1, read in part: `src/lib.rs` and `Cargo.toml`. It uses `std` and depends on `crc`,
  `thiserror` and `wincode`, with an optional `nix` feature for Linux. It serves GPT only, writes a
  protective MBR through `std` I/O with `write_protective_mbr_into` and
  `write_bootable_protective_mbr_into`, and has no MBR parser.
- `gpt` 4.1.0, read in part: `src/mbr.rs`, `src/lib.rs` and `Cargo.toml`. It uses `std` and depends
  on `bitflags`, `crc`, `simple-bytes` and `uuid`, with optional `log` and `tracing` features. It
  serves GPT only and has a `ProtectiveMBR` type with `with_lb_size`, `from_bytes` and `to_bytes`.

No integration crate applies. The crate implements `core::error::Error` on its error types and
takes `[u8; 512]` slices, and it owns no I/O or stream.

## The comparison on the axes

1. Misuse made unrepresentable: `MasterBootRecord` and `PartitionEntry` expose public fields that a
   caller can set arbitrarily (P0-1). `ValidateError` is `#[non_exhaustive]`, but its
   named-field variant is not and its tuple variants carry values (P0-5). `hadris-part` keeps
   `MbrEntry`, `Partition` and `TableError` fields private with accessors and validates every edit;
   `mbrs` keeps `PartInfo` fields private; `mbrman`, `mbr-nostd`, `mbr-partition-core` and `mbr`
   expose fields, and `mbrman` panics on an index of 0.
2. Errors: `ValidateError` implements `Display` and `core::error::Error` and derives `Clone`, `Copy`,
   `PartialEq` and `Eq`; `parse` and `scratch_logical_block_range` answer `Option` for refusals
   (P0-2, P0-3), and `ValidateError` breaks rules 4 and 5 and drops the signature bytes (P0-5).
   Among the comparators, `mbrman`, `hadris-part` and `mbr-partition-core` implement
   `core::error::Error`, `mbr-nostd` lacks `Display`, and `mbr` returns `std::io::Error`.
   `mbr-nostd` and `mbr-partition-core` carry the signature bytes found, and `mbrman` does not.
3. `no_std` and `alloc`: the crate is `#![no_std]`, sets `#![forbid(unsafe_code)]`, uses no
   allocator, declares no feature and has no dependency. `mbrman` is `no_std` with optional `alloc`
   and default `std`, and `MBR` needs the allocator. `mbr-nostd` is `no_std` with `byteorder`.
   `hadris-part` is `no_std` with optional `alloc` and default `std` and `sync`, and several
   dependencies. `mbrs` enables `std` by default with a `no-std` feature. `mbr-partition-core` and
   `mbr` use `std`. No comparator has a feature that changes a signature.
4. Borrowing against owning: `parse` borrows the 512-byte sector, returns an owned `Copy` value and
   allocates nothing; `scratch_logical_block_range` returns a value; `write` fills the caller's
   sector buffer. `mbrman` owns a `Vec<LogicalPartition>`, and `hadris-part`'s `Mbr` and `Disk` own
   a `Vec<Logical>`; `mbr-nostd` owns a fixed array; `mbrs` owns fixed arrays; `mbr-partition-core`
   copies the 446 boot bytes into an array; `mbr` reads a file into a `Vec`.
5. Iteration: the crate exposes the four entries and no iterator over the used ones (P2-2).
   `hadris-part` has `Partitions` and `Runs` iterators, `mbrman` has `iter`, `iter_mut` and
   `Chunks`, and `mbrs` exposes an array of `Option<PartInfo>`.
6. Ecosystem traits: `PartitionEntry` derives `Default`, and `MasterBootRecord` and
   `PartitionEntry` lack `Hash` (P1-1). No conversion between the crate's own types exists, and no
   integration trait applies. `mbrs` implements `TryFrom` in both directions for an entry and
   derives `Hash`. `mbrman` implements `From<std::io::Error>`, `Index` and `IndexMut` and derives
   no `Hash`. `hadris-part` implements `From` conversions and `PartitionFlags` bit operations.
   `mbr-nostd` derives `Hash` on its error and entry types. `mbr-partition-core` and `mbr` derive
   no conversion.
7. The API Guidelines checklist: [the table](api-guidelines.md) marks all 54 items, with 18 met, 10
   not met and 26 not applicable.
8. Documentation shape: the README gives the contract, one example, the three harnesses with their
   bounds, the build, test, target, Kani, falsification and minimum-Rust commands, BUGS and the
   license. `cargo doc` runs clean with warnings denied. The crate page has no example, three of the
   public entry points carry one, the examples use `unwrap` and no example uses `?` (P1-2).
   `validate` has an `# Errors` section that lists no variants, and P0-2 and P0-3 add `Result` entry
   points (P1-3). `mbrman` includes its README on the crate page and gives examples; `hadris-part`
   has a crate-level example and a full README; `mbrs` has README examples; `mbr-partition-core`
   has a crate example; `mbr-nostd` has no README.
9. Measured performance: not run. The interface does not shape performance, because each function
   is constant arithmetic over a fixed sector or four entries, allocates nothing, does no I/O and
   holds no lock.
