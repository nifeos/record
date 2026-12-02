# Evidence for the shared decisions

An appendix to [the release review of
`pci_configuration_space`](../1211-pci-configuration-space-release-review.md): what
`pci_configuration_space` shows for each shared decision of [milestone
1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against
the best in its space).

## Errors

§329 (one error convention for the library crates) decides errors, and P0-4, P0-6, P0-8, P0-9 and
P0-13 follow it. The crate's one refusal type is `BarRefusal`. `virtio-drivers`' `PciError` has one
variant and derives its `Error`; `pci_types`' `bar` returns `Option` for every cause.

## DMA regions, doorbells and tails

Not applicable: the crate names the bus master bit and touches no ring.

## Register access

The closures are this crate's register access. Both ranked comparators declare a trait with a read
and a write of one dword. Configuration space is not always memory-mapped, so a volatile-access
crate does not fit. The register ruling of 2026-12-01 (UTC) gives each crate its own trait at 0.1.0,
at a `u32` offset (D1, D2).

## Byte sinks and sources

Not applicable.

## Feature names

The crate declares none.

## Simulators

The fake configuration space lives in `src/tests.rs` and in the fuzz target. Once the access is a
trait, an exported fake under the ruled name `simulator` is P2-3.

## Contract layout

Not applicable: the crate exports no interface identity or magic.
