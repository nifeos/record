# Evidence for the shared decisions

An appendix to [the release review of `jh7110_clock_and_reset_devices`](../1334-jh7110-clock-and-reset-devices-release-review.md):
what the crate shows for each shared decision of milestone 1129 (the combine review: each crate's
interface against the best in its space), [its block](../1129-crate-interfaces-best-in-class.md).

## Errors

§329 (one error convention for the library crates) decides the error shapes. `Error` and
`BringUpError` implement `Debug`, `Display` and `core::error::Error`, are `#[non_exhaustive]`,
give each cause a variant with named fields, and derive `Clone`, `Copy`, `PartialEq` and `Eq`.
`Error` carries `clock`, `reset`, `index` or `word`; `BringUpError` carries the `Counts` of a
finished walk. The two types stay apart because `Device::bring_up` and the other three methods
share no variant (rule 8). P1-1 adds `Hash` to both. The dependency has its own `Error<E>` and
`BringUpError` for its walks; the fold puts both error families in one crate and settles their
relation.

## DMA regions, doorbells and tails

Not applicable: the crate touches no direct memory access path, ring, doorbell or tail.

## Register access

The crate declares `Registers`, with `is_held`, `read` and `write` over `WindowName` and `u32`
offsets; the dependency declares `RegisterAccess<D>` for one domain. The ruling of 2026-12-20
(UTC) keeps each driver's own register trait for 0.1.0, with `u32` offsets and no shared crate.
Decision 2 of 1330 renamed `Windows` to `Registers` and made every offset `u32`, matching
`RegisterAccess<D>` and the ruling of 2026-12-01 (UTC). The crate folds into
`jh7110_clock_and_reset` (ruled 2026-12-24 UTC): the fold puts the two traits in one crate. The
ruling of 2026-12-24 21:18 UTC keeps both, `RegisterAccess<D>` and `Registers`, joined by blanket
implementations. Comparators:
`jh71xx-pac` types each register accessor, `jh71xx-hal` owns the registers, and Linux, NetBSD and
OpenBSD read and write by a base plus offset.

## Byte sinks and sources

Not applicable: the trait moves 32-bit register words, not bytes, and the crate accepts no
`embedded-io` trait.

## Feature names

The crate declares no features. A `fugit` adapter (P2-2) would be the first feature, with a name
that carries the dependency and its version. The dependency also has no features.

## Simulators

The crate exports no simulator. Its host tests use an array-backed `Fake` under `#[cfg(test)]`,
and the fuzz target uses a local fake. The ruling of 2026-12-20 (UTC) keeps fakes behind
`#[cfg(test)]` and names `simulator` for a later export.

## Contract layout

Not applicable: the crate exports no interface identity or magic and carries no wire format.
