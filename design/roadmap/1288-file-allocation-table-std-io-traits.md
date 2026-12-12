---
status: NOT-STARTED
raised: 2026-11-29
promoted_from: file-allocation-table-std-io-traits
milestone_dependencies: 813
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1288. `file_allocation_table`: the `std::io` traits behind an optional `std` feature

Raised by a lane that compared `partsfoundry/file_allocation_table` at `7dd0ffb` with `fatfs`
0.3.6, the published version, read from its crates.io package. It is one of six proposals that
close the gaps a `fatfs` user meets on switching. The other five are
[entry times](1286-file-allocation-table-sets-entry-times.md),
[an access date on read](1283-file-allocation-table-access-date-on-read.md),
[a code page for short names](1287-file-allocation-table-short-name-code-page.md),
[directories by path](1285-file-allocation-table-directories-by-path.md) and
[clocks from chrono and jiff](1284-file-allocation-table-clocks-from-chrono-and-jiff.md).

Reuse: `src/embedded_io_07.rs`, whose shape this copies, and `examples/image.rs`, whose
`ImageFile` the new device replaces. The feature adds no dependency: `std` ships with Rust.

## What and why

Every `fatfs` 0.3.6 caller writes against `std::io`. `FileSystem::new` takes any type that is
`Read + Write + Seek`, so a `std::fs::File` holding an image or a `Cursor<Vec<u8>>` mounts as it
is. Its `File` implements `Read`, `Write` and `Seek`, and a caller passes it to `std::io::copy`
or wraps it in a `BufReader`. This crate offers the `embedded-io` 0.7 traits behind a feature and
nothing for `std::io`. A host tool that builds or inspects images, the largest group of `fatfs`
users, therefore writes its own sector device and its own adapters before it can switch. Each
one is a dozen lines, and each repeats the error mapping this crate already decided once.

## Design sketch

One feature, `std`, off by default. The library keeps `#![no_std]` and links `std` only under the
feature, so a build without it stays byte for byte what it is now.

- `FileReader` implements `std::io::Read` and `std::io::Seek`; `FileWriter` implements
  `std::io::Write` and `std::io::Seek`. Each trait method calls the inherent method of the same
  purpose, as `src/embedded_io_07.rs` does. A seek past the end stops at the end. A seek before
  the start fails with `InvalidInput` and moves nothing. `flush` returns `Ok`, since every write
  already rewrites the directory entry.
- `From<FileReadError<E>>` and `From<WriteError<E>>` for `std::io::Error`. A full volume maps to
  `StorageFull` (stable since Rust 1.83, inside the crate's 1.88 floor), a damaged chain to
  `InvalidData`, a read-only file to `PermissionDenied`, and the device's own error to `Other`
  with the error as its source. The kinds differ from the `embedded-io` ones only where `std`
  has a nearer kind.
- A sector device over any `Read + Seek`, and a writable one over `Read + Write + Seek`. The
  provisional name is `StreamDevice<T>`, with `new(inner, SectorSize)`, `get_ref`, `get_mut` and
  `into_inner`, named as `std::io::BufReader`'s are. A read seeks to the sector's byte offset and
  calls `read_exact`; a write seeks and calls `write_all`. An offset past `u64` fails with
  `InvalidInput`. Its error is `std::io::Error`, which implements `core::error::Error`, so the
  `embedded-io-07` traits work over it too.

`std::io::Error` must be `Send + Sync`, so the conversions need a device error that is
`core::error::Error + Send + Sync + 'static`. A device whose error is not keeps the inherent
methods and the `embedded-io` traits.

### Prior art

`fatfs` 0.3.6 is the model for what a caller gets, and it differs in two ways. It needs
`std::io` itself: without its `std` feature it reaches for the `core_io` crate, which its README
says builds on nightly Rust only. Here `std` is an
addition over a core that needs nothing. And `fatfs` reads and writes the disk at byte offsets,
seeking for every call, so its README advises a `fscommon::BufStream` in front. This crate moves
whole sectors through its own buffer, so `StreamDevice` needs no buffer of its own.

`embedded-sdmmc` 0.10.0 depends on `embedded-io` 0.7 always and has no `std` feature. `lamfat` 0.4.3
turns `std` on by default and defines its own traits.

## Acceptance

- Tests: format a volume through `StreamDevice` over a `Cursor<Vec<u8>>` and over a
  `std::fs::File` in the system's temporary directory. Write a file with `std::io::copy`, read it
  back through `BufReader`, and check every seek case and every error kind above.
  `lamfat` reads the image the `File` holds, name for name and byte for byte.
- `examples/image.rs` uses `StreamDevice` in place of its own `ImageFile`.
- CI builds and tests with `--features std`, with both features, and with none.
  A `no_std` target build without `std` stays green.
- Kani and fuzzing: none new. The adapters parse no byte from a disk, and the parsers they call
  keep their harnesses.
- README: "How it compares" no longer lists `std::io` traits as something only `fatfs` has. "What
  this crate lacks" drops them. A section beside "The embedded-io traits" shows the `File` case.
  `src/lib.rs`'s `# Features` lists `std`.

## Not included

- `BufRead`, which item P2-3 of milestone 1143 (the release review's findings) holds for both
  trait families.
- An `alloc` feature or any owned path or name type.
- A `flush` or `sync_all` on the device. The caller reaches the `File` through `get_mut`.
- A device over a partition. `Partition::restrict_device` already wraps any `SectorDevice`.

## Dependencies

It follows the first publish of milestone 813 (a proven FAT crate, released on its own) and blocks
none of it: the feature is an addition, and 0.1.0 ships without it. The feature's name waits on
the feature-name decision of milestone 1129 (the combine review), which no section records yet.
`std` is the name every crate in the ecosystem uses, so the lane expects that decision to keep it.

## Index row

`file_allocation_table` takes a `std::fs::File` holding an image and gives back files that
`std::io::copy` reads and writes, behind a `std` feature off by default.
