# Evidence for the shared decisions

An appendix to [the release review of `sha256_digest`](../1339-sha256-digest-release-review.md):
what the crate shows for each shared decision of [milestone 1129 (the combine review: each crate's
interface against the best in its space)](../1129-crate-interfaces-best-in-class.md).

## Errors

Decision 0329 (one error convention for the library crates) governs `DigestTextError`. The enum
implements `Debug`, `Display` and `core::error::Error`, is `#[non_exhaustive]`, derives `Clone`,
`Copy`, `PartialEq` and `Eq`, and its messages are lower case without a closing period. Rule 5 is
not met: `NotHex` reports a wrong length and a non-hex byte, so P0-2 splits it. Rule 6 adds no
`offset`: the parser reads one fixed-shape text token, not a variable-length structure. Rule 7
does not apply because `parse_digest` borrows its input. Rule 8 keeps one error enum for the one
fallible entry point, and rule 10 names it `DigestTextError`. `sha2`'s `digest` traits return the
unit structs `InvalidOutputSize` and `InvalidBufferSize`, which implement `Display` and
`core::error::Error`; `ring`'s public `finish` panics
on an input that is too long; `sha256` returns `std::io::Error` only from its file helper. None
implements the library error convention more fully.

## DMA regions, doorbells and tails

Not applicable: the crate touches no direct memory access path, ring, doorbell or tail.

## Register access

Not applicable: the crate reads no register and declares no register trait.

## Byte sinks and sources

Not applicable: the crate moves no bytes through a sink or source trait and has no `embedded-io`
adapter. It implements no RustCrypto `digest` trait either: adding `digest` 0.11 would put a 0.x
dependency in the public interface, the same reason the shared decision on byte sinks keeps
`embedded-io` optional.

## Feature names

None declared. The crate has no features today. A later adapter feature would wait under the
shared ruling of 2026-11-29 (UTC), which waits for a second adapter feature.

## Simulators

None. The crate exports no simulator.

## Contract layout

Not applicable: the crate exports no interface identity, magic or wire format. Its digest text
is a value format, not a contract message.
