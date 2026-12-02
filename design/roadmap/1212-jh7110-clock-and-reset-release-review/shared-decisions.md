# Evidence for the shared decisions

An appendix to [the release review of
`jh7110_clock_and_reset`](../1212-jh7110-clock-and-reset-release-review.md): what
`jh7110_clock_and_reset` shows for each shared decision of [milestone
1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against
the best in its space).

## Errors

§329 (one error convention for the library crates) decides errors, and P0-4, P0-5, P0-7 and P0-12
follow it. The crate has no error type. Its three fallible functions return the caller's lookup
error and have an `# Errors` section each. Linux returns an error number from `jh71x0_reset_update`
when the poll times out.

## DMA regions, doorbells and tails

Not applicable.

## Register access

The crate declares offsets and masks and no trait, and leaves the walk to prose (P0-6). `jh71xx-pac`
places each register in a typed block, and Linux and OpenBSD add an offset to a mapped base. If a
walk comes later (D6), the register ruling of 2026-12-01 (UTC) gives it this crate's own trait of
one read and one write, at the offset width of D1.

## Byte sinks and sources

The crate declares no byte trait. It takes a device-tree property as `&[u8]` and looks a phandle up
through `impl FnMut(u32, &[u8]) -> Result<Option<&[u8]>, E>`. Three functions share that closure's
shape, which is a candidate for one named trait a device-tree reader implements.

## Feature names

The crate declares none. A `fugit` adapter (P2-4) would be the first, under a name that carries the
dependency and its version.

## Simulators

The crate has none and needs none while it touches no register. If a walk comes later as an addition
(D6), a fake register file belongs behind the ruled name `simulator`.

## Contract layout

Not applicable: the crate exports no interface identity or magic.
