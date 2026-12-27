# P2: may follow

An appendix to [the milestone](../1344-ethernet-link-state-release-review.md).

## P2-1. `MegabitsPerSecond` has no conversion to or from `u32`

Verified in source (C-CONV-TRAITS).
`MegabitsPerSecond` is a newtype over `u32` with a private field, a `const fn new` and a `const fn
get`. Every `u32` is a valid rate, so the conversion both ways is lossless, yet a caller who holds
a `u32` must call `new` and a caller who needs a number must call `get`. A `From<u32>` and a
`From<MegabitsPerSecond> for u32` keep the `const` methods and add the standard conversion shape.
Change: implement `From<u32> for MegabitsPerSecond` and `From<MegabitsPerSecond> for u32`; the
`new` and `get` methods stay. Door: two-way (an addition after 0.1.0). Effort: XS.

## P2-2. `MegabitsPerSecond` has no `Display`

Verified in source.
`MegabitsPerSecond` derives `Debug`, which prints `MegabitsPerSecond(1000)`, and implements no
`Display`, so a driver that logs a rate calls `get` first. Change: implement `Display` to print
the bare number, and document that. Door: two-way (an addition after 0.1.0). Effort: XS.

## P2-3. The README comparison omits two comparators

Verified in source and by measurement.
`README.md`'s `## How it differs from other crates` section names `ieee802_3_miim` 0.10.0,
`embassy-net-driver` 0.2.0 and `smoltcp` 0.14.0, and `docs/compared-crates.toml` records those
three. It omits `xarxa-driver` 0.2.0 and `eth-mdio-phy` 0.3.0, the second ranked comparator and the
closest PHY shape with up, speed and duplex. A stranger reading the README does not learn how the
crate differs from either, and the weekly compared-crates check does not watch them. Change: add a
bullet for `xarxa-driver` 0.2.0 and one for `eth-mdio-phy` 0.3.0 to the comparison, with the facts
above, and add both to `docs/compared-crates.toml` with `read = 2026-12-27`. Door: two-way
(documentation). Effort: XS.

## P2-4. The crate has no optional `defmt` formatting

Verified in source and in the comparators.
`Cargo.toml` declares no feature and no dependency, so a bare-metal target cannot log `Link`,
`Up`, `MegabitsPerSecond` or `Duplex` through `defmt`. `embassy-net-driver` 0.2.0,
`xarxa-driver` 0.2.0, `ieee802_3_miim` 0.10.0 and `eth-mdio-phy` 0.3.0 each derive
`defmt::Format` behind an optional `defmt` feature. Change: add an optional `defmt` 1 dependency
and a `defmt` feature, derive `defmt::Format` for the four types under it, and state in the README
that the default build still takes no dependency. The name needs the shared ruling of 2026-11-29
(UTC) before the build. That ruling defers the rule for feature names until a second adapter
feature exists. Door: two-way (an optional addition after 0.1.0). Effort: XS.
