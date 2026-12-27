# Evidence for the shared decisions

An appendix to [the release review of
`globally_unique_id_partition_table`](../1340-globally-unique-id-partition-table-release-review.md):
what the crate shows for each shared decision of [milestone 1129 (the combine review: each crate's
interface against the best in its space)](../1129-crate-interfaces-best-in-class.md).

## Errors

§329 (one error convention for the library crates) decides P0-3, P0-4, P0-5 and P1-4. The crate has
one `Error` enum with 25 variants, `Display`, `core::error::Error`, `Clone`, `Copy`, `PartialEq`,
`Eq` and `Debug`, and `Error` is `#[non_exhaustive]`. Its named-field variants are exhaustive, and
several variants answer for more than one cause. `Span::covering`, `Span::buffer_size_bytes` and
`Entry::blocks` answer `Option` for refusals. `BackupMismatch` implements no `core::error::Error`,
and `Error::source` returns `None` for `MasterBootRecordError`. The findings give each cause its
own variant, mark named-field variants `#[non_exhaustive]`, turn the `Option` refusals into
`Result` with error types that carry each cause, and chain the wrapped errors through `source`.
Comparators: `gptman` has one `#[non_exhaustive]` `Error` with `Display` and `std::error::Error`.
`gpt` has `GptError` and `HeaderError`. `gpt_disk_types` has several error enums with `Display` and
`core::error::Error`; `hadris-part` has a public `TableError` with private fields and a public
`Detail` enum. `uguid` gives its parse error the failing byte index. One `Error` covers the crate's
shared table entry points under rule 8. `Span` (whose two functions share `ZeroTransferSize`),
`Entry::blocks`, each of the two name functions (`EntryNameError`, `EntryNameBufferError`), and
`PartitionTable::check_disk_size` (`DiskSizeError`) get separate error types, because their causes
share no variant with a table entry point.

## DMA regions

Not applicable: the crate moves no direct memory access path and declares no region trait.

## Doorbells and tails

Not applicable: the crate declares no ring, doorbell or tail.

## Register access

Not applicable: the crate reads no register and declares no register trait.

## Byte sinks and sources

Not applicable: the crate moves the caller's byte slices to and from a GPT and accepts no
`embedded-io` trait. The shared ruling of 2026-12-20 (UTC) adds no adapter for 0.1.0 and no
`core::fmt::Write` implementation.

## Feature names

None declared. The crate has no features today. A later `bytemuck`, `serde` or other adapter would
need a feature name under the shared ruling of 2026-11-29 (UTC), which waits for a second adapter
feature.

## Simulators

None. The crate exports no simulator; `testing::sample_disk` is a fixed sample table for doc
examples and tests.

## Contract layout

Not applicable: the crate exports no interface identity, magic or version of its own; UEFI 2.10
section 5.3 owns the on-disk format and the crate carries the revision the specification gives.
