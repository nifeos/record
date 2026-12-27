# Evidence for the shared decisions

An appendix to [the release review of `page_tables`](../1335-page-tables-release-review.md): what
the crate shows for each shared decision of [milestone 1129 (the combine review: each crate's
interface against the best in its space)](../1129-crate-interfaces-best-in-class.md).

## Errors

§329 (one error convention for the library crates) decides P0-1, P0-2, P0-5, P0-6, P0-7 and P1-3. The crate has
one error enum, `MapError`, for every operation. It implements `Debug`, `Display` and
`core::error::Error`, and derives `Clone`, `Copy`, `PartialEq` and `Eq`. It is exhaustive (P0-1),
its name departs from rule 10 (P0-2), `WrongHalf` folds three causes (P0-5), and its fallible
functions carry no `# Errors` section (P1-3). Two device-table constructors answer `Option` for a
refusal (P0-7). The single error enum matches rule 8. `x86_64` has
two bad-value error structs and `MapToError`; `aarch64-paging` has a data-carrying `MapError`;
`page_table_multiarch` has a five-variant `PagingError` with no `Display`.

## DMA regions, doorbells and tails

The crate declares `DirectMemoryAccessRegion` as a value and no trait. A caller builds a region,
and `build_identity_domain` maps its pages through a `Mapper` of `VirtualDeviceAddress`. It
declares no doorbell or tail trait and no ring. The ruling of 2026-12-01 (UTC) keeps each driver's
own direct-memory-access trait for 0.1.0 and milestone 1206 (one direct memory access region trait for the drivers) builds the shared region
trait in its own crate. The crate's value does not implement that future trait and has no bus address.

## Register access

Not applicable: the crate builds page table entries and reads no memory-mapped register. The
register-access ruling of 2026-12-20 (UTC) keeps each driver's own register trait for 0.1.0.

## Byte sinks and sources

Not applicable: the crate moves page table entries and accepts no `embedded-io` or `core::fmt::Write`
trait.

## Feature names

The crate declares no features. A later adapter that names a dependency version would be its
first feature, under the feature-name ruling that waits for a second adapter in partsfoundry.

## Simulators

The crate exports no simulator. Its host tests build real tables over a thread-local frame pool
under `#[cfg(test)]`. The ruling of 2026-12-20 (UTC) keeps host fakes behind `#[cfg(test)]` and
names a later export `simulator`.

## Contract layout

Not applicable: the crate exports no interface identity, magic or wire format.
