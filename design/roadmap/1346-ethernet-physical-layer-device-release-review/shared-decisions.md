# Evidence for the shared decisions

An appendix to [the release review of `ethernet_physical_layer_device`](../1346-ethernet-physical-layer-device-release-review.md): what the crate shows for each shared decision of [milestone 1129 (the combine review: each crate's interface against the best in its space)](../1129-crate-interfaces-best-in-class.md).

## Errors

The crate exports no error type. Every fallible function returns the bus's `B::Error`, bounded `core::fmt::Debug` by door G5b group 1 (amendment A, 2026-12-09 UTC) of milestone 1201 (the shared network-driver pieces). The bound is there from the start, because adding one after release breaks implementors. Each `# Errors` section states the failing call. `read_link` answers `Link::Down` or an unknown speed instead of a refusal. The link vocabulary of doors E and G2 carries no reason, where `ieee802_3_miim`'s `get_link_state` returns a `LinkStateError`. `ieee802_3_miim`'s bus cannot fail, and its `LinkStateError` has no `Display` or `core::error::Error`. `mdio` leaves `type Error` unbounded. `eth-mdio-phy`'s `PhyError<E>` implements `Debug` only. The evidence supports decision 0329 for crates that own errors and does not reopen door G5b group 1.

## DMA regions, doorbells and tails

Not applicable: the crate has no direct memory access path, ring, doorbell or tail.

## Register access

The crate declares `ManagementDataIo`, the bus trait a driver implements, with typed register arguments and `Result` errors. It makes no volatile access. It has no dependency on `tock-registers` or `safe-mmio`. The register-access ruling of 2026-12-20 (UTC) leaves each driver its own register trait; this bus trait does not change that.

## Byte sinks and sources

Not applicable: the crate moves 16-bit register words through `ManagementDataIo`, not bytes, and no `embedded-io` adapter applies.

## Feature names

None declared. P2-5 would add an optional `defmt` feature. Its name is provisional. It waits for the shared ruling of 2026-11-29 (UTC), which defers feature-name rules until a second adapter feature exists.

## Simulators

None; the crate exports no simulator, and its tests keep an in-memory test bus under `#[cfg(test)]`.

## Contract layout

Not applicable; the crate exports no interface identity, magic or wire format.
