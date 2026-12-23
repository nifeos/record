# Evidence for the shared decisions

An appendix to [the release review of `jh7110_watchdog`](../1332-jh7110-watchdog-release-review.md):
what `jh7110_watchdog` shows for each shared decision of milestone 1129 (the combine review: each crate's interface against the best in
its space), [its block](../1129-crate-interfaces-best-in-class.md).

## Errors

§329 (one error convention for the library crates) decides errors. P0-2 follows rule 1 and the
catch-all refusal of [1212 D4](../1212-jh7110-clock-and-reset-release-review.md#one-way-doors), and
P1-3 follows rule 9. `LoadError` and `DiscoverError` implement `Debug`, `Display` and
`core::error::Error`; `DiscoverError` carries a `kind` and a `source`, and both types are
`#[non_exhaustive]`. The crate adds the `DiscoverError` split from
[partsfoundry/jh7110_watchdog#8](https://github.com/partsfoundry/jh7110_watchdog/pull/8).

## DMA regions, doorbells and tails

Not applicable.

## Register access

The crate declares constants and `Access` values and no trait, so the caller maps the window and
performs each volatile access. P0-1 applies the ruling of 2026-12-01 (UTC) that every register
offset in partsfoundry is `u32`. The register ruling of 2026-12-20 (UTC) keeps each driver's
register trait its own for 0.1.0 and leaves a shared base trait until something is generic over
drivers.

## Byte sinks and sources

The crate declares no byte trait. It reads device-tree bytes through `device_tree_blob` and the
`clocks` and `resets` properties through `jh7110_clock_and_reset`.

## Feature names

The crate declares none. A `fugit` adapter (P2-2) would be its first feature, with a name that
carries the dependency and its version.

## Simulators

The crate touches no register and exports no simulator. Its host tests use an array window. A
later fake belongs behind the ruled name `simulator`.

## Contract layout

Not applicable: the crate exports no interface identity or magic.
