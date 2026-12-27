# Evidence for the shared decisions

An appendix to [the release review of `network_time_protocol`](../1345-network-time-protocol-release-review.md): what the crate shows for each shared decision of [milestone 1129 (the combine review: each crate's interface against the best in its space)](../1129-crate-interfaces-best-in-class.md).

## Errors

§329 (one error convention for the library crates) decides P0-2, P0-3 and the `# Errors` half of P1-1. The crate has one error enum, `Reject`, shared by `Packet::parse` and `Query::accept`, and its variant sets overlap. It implements neither `Display` nor `core::error::Error`, and it is not `#[non_exhaustive]`. `Timestamp::from_unix` returns `Option` for two input decisions. The P0-2 and P0-3 changes write the `core::error::Error` implementations by hand, as §329 asks. `rsntp` implements `std::error::Error` and `Display` on its error types and leaves them exhaustive. `sntpc`'s `Error` is `#[non_exhaustive]` and implements neither trait in the archived source. `ntp-proto`'s `ParsingError<T>` implements both and carries tuple variants. `ntp-parser` returns `nom`'s `IResult` and defines no error type of its own.

## DMA regions, doorbells and tails

Not applicable: the crate touches no direct memory access region, ring, doorbell or tail.

## Register access

Not applicable: the crate reads no hardware register and declares no register trait.

## Byte sinks and sources

None. The crate accepts `&[u8]` and returns arrays, owns no socket or stream, and declares no byte trait. The 2026-12-20 (UTC) ruling keeps `embedded-io` out of every public interface for 0.1.0.

## Feature names

None declared. The crate has no features today. A later adapter, such as serde support, would need a feature name under the 2026-11-29 (UTC) ruling, which waits for a second adapter feature in partsfoundry.

## Simulators

None. The crate exports no simulator.

## Contract layout

Not applicable: the crate exports no `INTERFACE_ID`, `MAGIC`, request builder or decoder pair, so it is not a contract crate.
