# Evidence for the shared decisions

An appendix to [the release review of
`master_boot_record`](../1342-master-boot-record-release-review.md): what `master_boot_record` shows
for each shared decision of [milestone 1129 (the combine review: each crate's interface against the
best in its space)](../1129-crate-interfaces-best-in-class.md).

## Errors

§329 (one error convention for the library crates) decides P0-2, P0-3 and P0-5. The crate has
`protective::ValidateError`, which implements `Display` and `core::error::Error` and follows rules
2, 3, 4, 5 and 9 after P0-5. `MasterBootRecord::parse` returns `Option` for the missing signature and
`MasterBootRecord::scratch_logical_block_range` returns `Option` for four causes; P0-2 gives the
first a `SignatureError` and P0-3 gives the second a `ScratchRangeError`, each following rules 1, 2,
4, 5, 8, 9 and 10. `mbrman`, `hadris-part` and `mbr-partition-core` implement
`core::error::Error`; `mbr-nostd` does not implement `Display`; `mbr` returns `std::io::Error`.

## DMA regions, doorbells and tails

Not applicable: the crate touches no direct memory access path, ring, doorbell or tail.

## Register access

Not applicable: the crate reads no register and declares no register trait.

## Byte sinks and sources

Not applicable: the crate moves bytes through fixed sector arrays, not through a sink or source
trait, and no `embedded-io` adapter applies.

## Feature names

None declared. The crate has no features today and needs none.

## Simulators

None. The crate exports no simulator.

## Contract layout

Not applicable: the crate exports no interface identity, magic or wire format.
