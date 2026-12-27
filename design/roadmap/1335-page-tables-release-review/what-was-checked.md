# What the review read and ran

An appendix to [the milestone](../1335-page-tables-release-review.md).

## The crate

`partsfoundry/page_tables` at commit `9c733951b5dc18e9ad0a7b04d9ad69d299ea7f53`, version
`0.1.0-pre.1`, untagged, edition 2024, `rust-version` 1.88, no features, `publish = false`, with
`memory_address_kinds` 0.1.0-pre.1 pinned by its `v0.1.0-pre.1` tag and the development dependency
`moho_abi` 0.1.0-pre.4 pinned by its tag. Read in full: `Cargo.toml`, `README.md`, `CHANGELOG.md`,
`src/lib.rs`, `src/flags.rs`, `src/page_format.rs`, `src/page_size.rs`, `src/page_table.rs`,
`src/translation_lookaside_buffer_flush.rs`, `src/virtual_address_kind.rs`, `src/share_no_bit.rs`,
`src/mapper.rs`, `src/next_mapped.rs`, `src/next_mapped/next_mapped.md`,
`src/mapper/which_virtual_address.md`, `src/domain.rs`, `src/aarch64.rs`, `src/sv39.rs`,
`src/x86_64.rs`, `src/verification.rs`, `docs/design.md`, `docs/blocks.md`,
`docs/stranger-test.md` and `docs/stranger-test-runs/2026-12-22.md`. Listed and not read:
`falsifications/`, `host-test-falsifications/`, `tests/`, the test modules inside the format files, `.github/`, `.githooks/`,
`LICENSE-*`, `CONTRIBUTING.md`, `SECURITY.md`, `deny.toml` and `_typos.toml`.

The crate's own tests number 67 unit tests in `src/`, 49 integration tests in `tests/` and seven
documentation tests. The format modules carry 40 Kani harnesses, `falsifications/` carries 40 patches and
`host-test-falsifications/` five.

## The commands

The commands ran in a scratch clone at `9c73395`, so the review wrote nothing to the crate
repository, on a Linux x86_64 host with rustc 1.100.1 and cargo 1.100.1.

- `cargo test --quiet`: 67 unit tests, 12 in `tests/blocks.rs`, 33 in `tests/mapping.rs`, 4 in `tests/nth_allocation.rs` and 7 documentation tests pass.
- `cargo clippy --all-targets --quiet`: exit 0.
- `RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --quiet`: exit 0.
- `cargo package --list --allow-dirty`: 112 files, including `.githooks/`, `.github/`, `CODEOWNERS`, `CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `rustfmt.toml` and `docs/` (P1-4).
- `grep -c '#\[kani::proof\]'` over `src/`: 40; `ls falsifications | wc -l`: 40; `ls host-test-falsifications | wc -l`: 5.
- `git rev-parse HEAD` printed the commit above.
- In the final review of the block, a test gave `Mapper` a format with no `unsafe` whose `entry_physical_address` returns `0x1000`. `Mapper::new` was called within its contract, and the safe `map` ended in SIGSEGV (P0-8).

Not run: Kani, mutation testing, fuzzing, the three bare-metal builds, the falsification replay
and a benchmark.

## The comparators ranked

| crate or system | role | version read | total | 90 days | reverse dependencies | version read released |
|---|---|---|---|---|---|---|
| `x86_64` | ranked 1: IA-32e paging, addresses and registers | 0.15.5 | 6,634,763 | 1,269,472 | 86 | 2026-07-11 |
| `aarch64-paging` | ranked 2: the AArch64 VMSA, stage 1 and stage 2 | 0.12.3 | 253,943 | 18,772 | 3 | 2026-10-22 |
| `page_table_entry` | ranked 3: entry encodings and a generic entry trait for five architectures | 0.6.2 | 144,800 | 8,695 | 13 | 2026-10-19 |
| `page_table_multiarch` | neighbor: the generic walk over those entry types, with a cursor | 0.6.2 | 121,673 | 6,955 | 3 | 2026-10-19 |
| `memory_address_kinds` | integration: the three address types every signature names, not on crates.io | 0.1.0-pre.1 | | | | 2026-12-09 |
| `moho_abi` | integration: the cross-check development dependency, not on crates.io | 0.1.0-pre.4 | | | | 2026-12-26 |
| `embedded-hal` | integration: measured, no page-table trait | 1.0.0 | 45,181,922 | 12,180,886 | 1,939 | 2024-01-09 |
| Linux `arch/*/include/asm/pgtable*.h`, `mm/memory.c` | outside Rust: read in milestone 1104 | v6.12 | | | | |
| OpenBSD and FreeBSD `pmap(9)` | outside Rust: read in milestone 1104 | as 1104 names | | | | |

## What `page_tables` does better

- Than `x86_64`: one walk serves six formats, two of them IOMMU formats. `x86_64` covers IA-32e
  alone. Its mapping call is `unsafe`, its flags are arbitrary bitflags, and its `MapperFlush` has
  a safe `ignore()`. This crate's `map` is sound with its own six formats once P0-6 refuses a
  table frame above the field (P0-8), its constructors cannot form a writable and
  executable mapping, and its flush token panics if dropped.
- Than `aarch64-paging`: it covers six formats and two IOMMU formats with no `alloc` feature and no
  dependency beyond `memory_address_kinds`. Kani proves the aarch64, Sv39, IA-32e and VT-d leaf
  encodings; P2-2 names the encodings without a harness. A removed mapping returns a token the caller
  must discharge.
- Than `page_table_entry`: it includes the walk, the allocator seam and the TLB obligation, not the
  entry words alone. It types addresses, refuses writable and executable constructors, and encodes
  the two IOMMU formats.
- Than `page_table_multiarch`: it encodes VT-d and AMD-Vi as well as four CPU formats, types the
  three address kinds, and proves the address arithmetic and the encodings P2-2 does not list.
  `page_table_multiarch`'s cursor flushes the TLB on drop, so a caller cannot forget the flush
  either, and this crate's token panics on drop. The comparator has a frame callback and range
  remapping; this crate's `BUGS` records no range walk or iterator.
- Than Linux v6.12 and the BSD `pmap(9)`: it is a reusable `no_std` library with one interface for
  six formats and machine-checked proofs. Those kernels implement one interface per architecture
  inside the kernel itself.

## The comparators read

The review read each crate figure from the crates.io API on 2026-12-26 (UTC), with the User-Agent
`nifeos-record-review`, at `/api/v1/crates/<name>` and
`/api/v1/crates/<name>/reverse_dependencies`. The searches were `page table`, `paging`, `page_table`,
`x86_64`, `aarch64`, `vt-d`, `amd-vi` and `mmu`. `page_tables`, `memory_address_kinds` and
`moho_abi` are not on crates.io. `x86_64` 0.16.0-rc.0 exists; the review read the newest stable
version, 0.15.5.

- `x86_64` 0.15.5, read from its crates.io archive: `src/lib.rs`, `src/addr.rs` and
  `src/structures/paging/mapper/mod.rs`. It wraps `VirtAddr` and `PhysAddr` over `u64`, checks
  canonicality and the 52-bit physical field at construction, has `PhysAddrNotValid` and
  `VirtAddrNotValid` error structs, and has a `Mapper` trait for `OffsetPageTable`,
  `RecursivePageTable` and `MappedPageTable`. It has an `unsafe` `map_to`, `unsafe` `PageTableFrameMapping` and `FrameAllocator` traits, `MapToError` with data,
  and `MapperFlush` with `flush`, `ignore` and `page`. Its page-table flags are bitflags. It
  defaults to nightly features `nightly` and `instructions`.
- `aarch64-paging` 0.12.3, read from its crates.io archive: `src/lib.rs`, `src/paging.rs` and
  `src/mair.rs`. It covers AArch64 stage 1 and stage 2 and EL1, EL2 and EL3 regimes, with
  `Mapping`, `RootTable`, `MemoryRegion`, `Translation`, `MapError` whose variants carry data,
  `modify_range`, `walk_range`, `compact_subtables`, and an `alloc` feature for `IdMap` and
  `LinearMap`. MIT or Apache-2.0.
- `page_table_entry` 0.6.2, read from its crates.io archive: `Cargo.toml`, `src/lib.rs`,
  `src/arch/aarch64.rs` and `src/arch/riscv.rs`. It defines `GenericPTE` and `MappingFlags` bitflags
  and entry types for x86, aarch64, arm32, riscv and LoongArch64. It has no walk and no error type,
  and it is `no_std` with the features `arm-el2` and `xuantie-c9xx`. The first changes the AArch64
  entry flags for EL2; the second changes the RISC-V entry flags for the T-Head cores.
- `page_table_multiarch` 0.6.2, read from its crates.io archive: `src/lib.rs`, `src/bits64.rs` and
  `src/bits32.rs`. It defines `PageTable64<M, PTE, H>`, `PageTable32`, `PageTable64Cursor`,
  `PagingMetaData` with level and size constants and a TLB flush, `PagingHandler` with frame
  allocation and deallocation, and `PagingError`, five unit variants with no `Display` or
  `core::error::Error`. It depends on `memory_addr`, `page_table_entry`, `arrayvec` and `log`, and
  has the features `axerrno` and `copy-from`. Its `PageTable64Cursor` records each changed address
  and flushes the TLB when dropped.
- `memory_address_kinds` 0.1.0-pre.1, read from its `v0.1.0-pre.1` tag: `src/lib.rs` defines
  `PhysicalMemoryAddress`, `VirtualCpuAddress` and `VirtualDeviceAddress` as three `u64` newtypes
  with checked arithmetic, no `Default`, no conversion and no `unsafe`. It has no crates.io
  release.
- `moho_abi` 0.1.0-pre.4: measured, not read; it is the development dependency for one cross-check
  test and appears in no public signature.
- `embedded-hal` 1.0.0: measured and not read. It has no page-table trait.

## The systems outside Rust

The review reuses the reading in milestone 1104 (`paging`: what an outside maintainer would fix
before the move) of Linux v6.12 and the OpenBSD and FreeBSD `pmap(9)` interfaces, as its
prior-art appendix gives it. None is a library another kernel can link. The
comparison below cites that reading and was not re-read.

## The comparison on the axes

1. Misuse made unrepresentable: the address types cannot take one another's place, and `Flags`
   keeps its word private behind eleven named constructors with no writable-and-executable
   combination. `TranslationLookasideBufferFlush` panics if dropped, the crate seals
   `VirtualAddressKind`, and `Mapper`, `Walk` and `PageSize` keep their state private. `PageFormat`
   is open and safe, so an outside format can break memory safety (P0-8). `MapError`
   is exhaustive (P0-1), the three structs have public fields (P0-4), and seven compile-time check
   constants are public (P0-3). `x86_64` and `page_table_entry` use arbitrary flag bitflags;
   `x86_64`'s `MapperFlush` is only `#[must_use]`, so a dropped one is a compiler warning.
   `page_table_multiarch`'s `PageTable64Cursor` flushes the TLB on drop, and this crate's token
   panics on drop, so neither side lets a caller forget the flush.
2. Errors: `MapError` is one enum that implements `Display` and `core::error::Error` and derives
   `Clone`, `Copy`, `PartialEq` and `Eq`; it is exhaustive (P0-1), named against rule 10 (P0-2) and
   folds three causes in `WrongHalf` (P0-5). No fallible function has an `# Errors` section (P1-3). `x86_64` has two small value-error structs and `MapToError` with data;
   `aarch64-paging` has a `MapError` enum whose variants carry data; `page_table_multiarch` has
   five unit variants and no `Display` or `Error`; `page_table_entry` has no error.
3. `no_std` and `alloc`: the crate is `no_std` with no allocator, no feature and confined `unsafe`.
   `x86_64` is `no_std` and defaults to nightly and instruction features; `aarch64-paging` is
   `no_std` with an `alloc` feature; `page_table_multiarch` is `no_std` with `axerrno` and
   `copy-from` features and a caller allocator; `page_table_entry` is `no_std` with the features
   `arm-el2` and `xuantie-c9xx`. No
   feature in this crate changes a signature because it has none.
4. Borrowing against owning: `Mapper` borrows no table object, stores the caller's allocator
   closure and pointer transform, and reaches frames through that transform. Every value it returns
   is a copy. `PageSize`, `Flags`, `WalkStep`, `Walk` and `NextMapped` are fixed arrays or scalar
   data. The crate forces no allocation or copy on a caller. `page_table_multiarch` allocates
   frames through its handler and `aarch64-paging`'s `alloc` feature owns a root table; neither
   offers a cheaper borrowed path.
5. Iteration: `Walk::steps` returns a slice, `PageSize::ALL` and `Flags::ALL` are arrays, and
   `Mapper::next_mapped` is a resumable bounded cursor, not an iterator. The crate has no public
   iterator type and no range iterator, a limit its README `BUGS` records. `page_table_multiarch`
   has a cursor type and a walk callback; `aarch64-paging` walks a region with callbacks. No side
   lacks a range adaptor that matters to the first release.
6. Ecosystem traits: `MapError` implements `core::error::Error`; `Flags`, `Half`, `PageSize`,
   `MapError`, `WalkStep`, `WalkEnd`, `NextMapped`, `DirectMemoryAccessRegion` and
   `TranslationLookasideBufferFlush` lack `Hash`; the six format marker types derive no trait,
   and `PageTable` derives only `Clone` (P1-1). `DirectMemoryAccessRegion` has no constructor
   (P0-4). The interface names `memory_address_kinds` 0.1.0-pre.1 types (P2-1). No
   `embedded-hal`, `embedded-io` or `core::fmt::Write` trait applies.
7. The API Guidelines checklist: [the table](api-guidelines.md) marks all 54 items, with 20 met,
   15 not met and 19 not applicable.
8. Documentation shape: the README gives a worked example, the build, test, proof and patch
   commands, the minimum Rust version, the license and a `BUGS` section. The crate page and most
   public items have no example (P1-2), and no fallible function has an `# Errors` section (P1-3).
   The manifest has no `include` list or `documentation` key (P1-4). `aarch64-paging` gives
   `# Errors` sections to its fallible mapping methods and examples to four pages;
   `page_table_multiarch` has an example in its README and no `# Errors` section. `x86_64`
   documents its address types with panics and errors.
9. Measured performance: not run. The interface takes the pointer transform as a generic parameter
   and the allocator as a closure, and forces no allocation, lock or trait object. A benchmark
   would measure the shared walk and the host transform. The review marks no measurement and
   estimates none.
