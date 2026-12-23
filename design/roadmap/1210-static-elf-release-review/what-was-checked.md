# What the review read and ran

An appendix to [the milestone](../1210-static-elf-release-review.md).

## The crate

`partsfoundry/static_elf` at `22e5eb79393a9ebaedbd1765f9527e9dbbc1da57`, version 0.1.0, edition
2024, `rust-version` 1.88, no dependencies and no features. The review read these in full:
`Cargo.toml`, `README.md`, `CHANGELOG.md`, `examples/parse_static_executable.rs`, and
`src/lib.rs`, `src/error.rs`, `src/machine.rs`, `src/segment.rs`, `src/parse.rs` and `src/note.rs`
up to its test module. It read the four Kani harnesses of `src/note.rs` for their shape. It
listed `src/tests.rs`, `src/forge.rs`, `src/verification.rs`, `tests/`, `fuzz/`,
`falsifications/` and `docs/` and read none of them.

## The commands

Every command ran in a `git archive` export of the commit, on a Linux x86_64 host with rustc
1.100.1, and built into a directory outside that export.

- `cargo build` passes.
- `cargo test`: 55 unit tests, 2 integration tests and 3 doctests pass.
- `cargo +1.88 test`, the declared minimum: the same 55, 2 and 3 pass.
- `RUSTDOCFLAGS="-D warnings" cargo doc --no-deps` passes.
- `cargo clippy --all-targets` passes with no warning.
- `cargo build --lib` passes for each bare-metal target the README names:
  `riscv64imac-unknown-none-elf`, `aarch64-unknown-none-softfloat` and `x86_64-unknown-none`.
- `cargo build --lib --target i686-unknown-linux-gnu` passes. On that target the third arm of
  `EXPECTED_MACHINE` applies, so `NATIVE_MACHINE` is `MACHINE_AARCH64` (P0-6). The review read
  the arm and did not run a test on the target.
- `cargo package --list --allow-dirty` lists 38 files (P1-5).
- `grep -c must_use`, `grep -c '# Errors'` and `grep -c non_exhaustive` over the library sources
  each print 0 (P1-3, P1-2, P0-1).
- `grep -rn unsafe src` finds no `unsafe` block (P2-3).
- A scratch example that parses `tests/fixtures/minimal_rx_x86_64.elf`, 120 bytes, and formats the
  result: `{elf:?}` is 462 characters and begins `Elf { bytes: [127, 69, 76, 70`. A segment's
  `Debug` is 483 characters. `size_of::<Elf>()` is 56 (P1-1).
- The crate has no features, so there is no feature combination to build.

## The comparators read

The seven crates came from crates.io as `.crate` files at the versions of the prior-art table,
one directory each. The review asked the crates.io API for the download figures on 2026-12-01
(UTC), as the User-Agent `release-review-lane`. The searches were `elf
loader` and `elf parser`, sorted by recent downloads.

- `object` 0.41.0: `read::Error` (`src/read/mod.rs`) is `pub struct Error(pub(crate) &'static
  str)` and implements `core::error::Error`. `read::elf::ElfFile::parse` takes a `ReadRef`.
  `ProgramHeader` (`src/read/elf/segment.rs`) is a trait with `p_flags`, `file_range`, `data`,
  `data_range` and `notes`. `NoteIterator` (`src/read/elf/note.rs`) yields notes with `name`,
  `n_type` and `desc`.
- `goblin` 0.10.7: `error::Error` (`src/error.rs`) is `#[non_exhaustive]` with `Malformed(String)`,
  `BadMagic(u64)`, `Scroll`, `IO` under `std`, and `BufferTooShort(usize, &'static str)`.
  `ProgramHeader` (`src/elf/program_header.rs`) has eight public fields under the specification's
  names, `file_range()` and `vm_range()` returning `Range<usize>`, and `is_read`, `is_write` and
  `is_executable`.
- `elf` 0.8.0: `ParseError` (`src/parse.rs`) is an exhaustive enum of 15 variants and a sixteenth,
  `IOError`, under the `std` feature. Fourteen of the 15 carry data in a tuple. It implements
  `core::error::Error`. `ElfBytes::minimal_parse`, `segments() -> Option<SegmentTable>` and
  `segment_data(&ProgramHeader)` (`src/elf_bytes.rs`). `ProgramHeader` (`src/segment.rs`) has
  eight public fields. `NoteIterator` (`src/note.rs`). The crate carries
  `#![forbid(unsafe_code)]`, and its features are `alloc`, `std` and `to_str`, all default.
- A search of `object`'s `src/read/elf/file.rs` and `elf`'s `src/elf_bytes.rs` for `PF_W` and
  `PF_X` finds no refusal of a flag pair. That neither they nor `goblin` checks the entry or a
  shared page is inferred from their role as general readers.
- `xmas-elf` 0.10.0, signatures only: `ElfFile::new`, `program_header` and `program_iter`
  (`src/lib.rs`), each fallible one returning `Result<_, &'static str>`.
- `elfloader` 0.16.0, signatures only: `ElfBinary::new`, `is_pie`, `interpreter`, `entry_point`,
  `program_headers` and `load(&self, loader: &mut dyn ElfLoader)` (`src/binary.rs`), and the enum
  `ElfLoaderErr` (`src/lib.rs`).
- `linux-loader` 0.14.0, signatures only: the `Error` enum of `src/loader/elf/mod.rs`, 17 unit
  variants and no `#[non_exhaustive]`.
- `elf_loader` 0.19.1: the review measured and unpacked it and read none of it.

## The systems outside Rust

- Linux v6.12, `fs/binfmt_elf.c` (2,159 lines, fetched from the tagged raw address; SHA-256
  `b2607af6ac1522fd28a34902ba8c8bd101a1ce59a2beb4c4aad3ee97753d5bad`). `load_elf_binary` refuses
  a type other than `ET_EXEC` and `ET_DYN` and a machine `elf_check_arch` refuses, reads
  `PT_INTERP` in its first loop over the headers, and refuses a `PT_LOAD` with `p_filesz >
  p_memsz`. `make_prot` turns `PF_W` and `PF_X` into protections and refuses no pair. The entry is
  checked with `BAD_ADDR` alone. GPL; read for its interface shape only.
- OpenBSD `sys/kern/exec_elf.c`, revision 1.208 of 2026-10-13 (1,630 lines, fetched from the
  `master` raw address; SHA-256
  `562145f8775404bb05af5e6322a1717f2f7009aa363ea5d57460a8d2331c8f41`). `elf_check_header` refuses
  more than `ELF_MAX_VALID_PHDR` (32) headers. The exec path reads `PT_INTERP`, refuses a
  `PT_LOAD` with `p_filesz > p_memsz` or a zero `p_memsz`, and notes `PT_OPENBSD_WXNEEDED`.

## The benchmark

A scratch crate depending on the export by path, on `elf = "=0.8.0"` with no default features, on
`object = "=0.41.0"` with the features `read_core` and `elf` alone, and on `goblin = "=0.10.7"`
with its defaults. The review built it with `cargo build --release` and ran it three times, then
three times more with the 64-header row added. The host is an Intel Xeon Platinum 8160 at 2.10 GHz.

The input is a forged x86_64 `ET_EXEC`: a 64-byte header, `n` program headers of 56 bytes, and `n`
segments of 4,096 bytes on consecutive pages, the first readable and executable and the rest
readable or readable and writable. `n` is 1, 8 or 64. Each row starts at 64 repeats and doubles
until a pass lasts 50 ms. It then runs seven passes and reports the lowest divided by the
repeats, with `black_box` on the input and on each result.

- `static_elf`: `Elf::parse_for_machine(bytes, MACHINE_X86_64)`, then `segments()`, summing each
  `virtual_address` and `data.len()`. The figure includes every check of the parse.
- `object`: `ElfFile64::<LittleEndian>::parse`, then `elf_program_headers()`, calling `data` on
  each `PT_LOAD`.
- `elf`: `ElfBytes::<LittleEndian>::minimal_parse`, then `segments().unwrap().iter()`, calling
  `segment_data` on each `PT_LOAD`.
- `goblin`: `Elf::parse`, which allocates a vector of headers, then a slice of the file by each
  `PT_LOAD`'s `file_range()`.

## Measured performance

At `22e5eb79`, each reader parsed one forged x86_64 file and visited every `PT_LOAD`'s address and
bytes, on a Linux x86_64 host. Each range covers the runs of the program, six for the first two rows
and three for the last. [The benchmark](#the-benchmark) gives the loop.

| file | `static_elf` | `object` | `elf` | `goblin` |
|---|---|---|---|---|
| 1 `PT_LOAD` | 22 to 27 ns | 27 to 32 ns | 34 to 41 ns | 236 to 312 ns |
| 8 `PT_LOAD` | 409 to 458 ns | 41 to 46 ns | 87 to 117 ns | 423 to 504 ns |
| 64 `PT_LOAD` | 23,134 to 24,482 ns | 152 to 156 ns | 525 to 573 ns | 1,938 to 1,978 ns |

The `static_elf` column includes every check, and the other three check bounds alone. At that commit
its growth was the overlap check, which is quadratic and decodes each earlier header again (P2-2,
Done, partsfoundry/static_elf#44).

The same loop ran on 2026-12-22 (UTC) at `0b8fd0b`, the merge of partsfoundry/static_elf#42, which
holds partsfoundry/static_elf#44, on a Linux x86_64 host that was busy with other work: its
1-minute load average was about 27 to 36 on 80 logical processors. Each range covers nine runs of
the program.

| file | `static_elf` | `object` | `elf` | `goblin` |
|---|---|---|---|---|
| 1 `PT_LOAD` | 87 to 118 ns | 22 to 33 ns | 42 to 58 ns | 281 to 385 ns |
| 2 `PT_LOAD` | 113 to 181 ns | 20 to 36 ns | 49 to 76 ns | 302 to 522 ns |
| 8 `PT_LOAD` | 334 to 475 ns | 28 to 51 ns | 117 to 187 ns | 468 to 779 ns |
| 64 `PT_LOAD` | 3,896 to 4,680 ns | 124 to 140 ns | 660 to 875 ns | 2,148 to 3,339 ns |

The first table comes from another session, so this session's measurement of `22e5eb79` is the one
that compares like with like. On the same host, that commit's `static_elf` column read 26 to 45 ns,
49 to 97 ns, 463 to 667 ns and 26,600 to 31,772 ns for 1, 2, 8 and 64 `PT_LOAD`. The parse at
`0b8fd0b` is slower at one and two segments. Part of that is the array of page ranges the overlap
check now fills (P2-2, partsfoundry/static_elf#44). The rest came earlier, with the changes up to
partsfoundry/static_elf#16.

A further session of seven runs on the same host, at a load average of about 14 to 22, timed
`static_elf` alone at five commits:

| commit | 1 `PT_LOAD` | 2 `PT_LOAD` |
|---|---|---|
| `22e5eb79` | 30 to 31 ns | 50 to 68 ns |
| `f71cf34`, partsfoundry/static_elf#16 | 51 to 56 ns | 90 to 104 ns |
| `5686654`, before partsfoundry/static_elf#44 | 51 to 55 ns | 92 to 101 ns |
| the merge of partsfoundry/static_elf#44 | 71 to 87 ns | 100 to 120 ns |
| `0b8fd0b` | 77 to 89 ns | 108 to 124 ns |

## What was not run

- No benchmark on a linked program: the host has no static executable that meets the crate's
  policy, so the benchmark forges its input.
- The review ran neither Kani, mutation testing, the fuzz target nor a falsification patch.
- No test ran on a target outside the three architectures; P0-6 rests on the source and on the
  `i686` build passing.
- The review read nothing of `elf_loader`, and only the signatures of `xmas-elf`, `elfloader`
  and `linux-loader`.
- The review did not read `docs/` or the crate's pull requests.
