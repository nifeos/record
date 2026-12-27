# P2: may follow

An appendix to [the milestone](../1346-ethernet-physical-layer-device-release-review.md).

## P2-1. The crate does not re-export `ethernet_link_state`

Verified in source.
`read_link` returns `ethernet_link_state::Link`, and the README tells a caller to depend on both crates at matching versions. `ieee802_3_miim` and `eth-mdio-phy` keep their link state in the crate itself, so a caller needs one dependency. Change: after 0.1.0, add `pub use ethernet_link_state;` or re-export `Link`, `Up`, `MegabitsPerSecond` and `Duplex`. Door: two-way (an addition). Effort: XS.

## P2-2. The decode cannot be called on registers a caller already read

Verified in source.
`link_from_registers` is `pub(crate)` in `src/link.rs`, so a driver that reads the registers its own way cannot decode the same `Link`. `ieee802_3_miim` exposes `GetLinkStateProcess::oneshot`, which decodes from register values, and the 1201 Follow-on lists this addition. Change: after 0.1.0, expose a pure decode over the typed register values with a provisional name such as `link_from_registers`, with an example. Door: two-way (an addition). Effort: S.

## P2-3. No soft reset, PHY probe or autonegotiation advertisement helper

Verified in source and in the README BUGS.
`ieee802_3_miim` offers `reset`, `blocking_reset` and `set_autonegotiation_advertisement`; `eth-mdio-phy` offers `soft_reset` and `enable_auto_negotiation`; the 1201 Follow-on lists a soft reset, a PHY probe that refuses an identifier of all zeros or all ones, and an advertisement helper. Change: after 0.1.0, add additive helpers with provisional names, or record in `BUGS` why one stays out. Door: two-way (additions). Effort: M.

## P2-4. A 0.x dependency appears in the public interface

Verified in source (C-STABLE).
`read_link` returns `ethernet_link_state::Link`, and `SpeedSelection::megabits_per_second` returns `MegabitsPerSecond`, both from `ethernet_link_state` 0.1.0-pre.1, which is a git tag and not on crates.io. A breaking release of that dependency changes this crate's public interface. Rule 3 of the 1.0.0 section of [the first-publish note](../../../notes/first-publish.md#from-0x-to-100) holds it for the 1.0 release. Change: none before 0.1.0; revisit when `ethernet_link_state` reaches 1.0. Door: two-way until the 1.0 rule applies. Effort: S.

## P2-5. The crate has no optional `defmt` formatting

Verified in source and in the comparators.
`Cargo.toml` declares no feature, so the public types cannot log through `defmt`. `ieee802_3_miim` 0.10.0 and `eth-mdio-phy` 0.3.0 each derive `defmt::Format` behind an optional `defmt` feature. Change: add an optional `defmt` 1 dependency and a `defmt` feature, derive `defmt::Format` for every public type under it, and state in the README that the default build keeps its one dependency. The name needs the shared ruling of 2026-11-29 (UTC) before the build. That ruling defers the rule for feature names until a second adapter feature exists. Door: two-way (an optional addition after 0.1.0). Effort: XS.

## P2-6. The register values and `PhysicalLayerDeviceId` have no integer conversion

Verified in source (C-CONV-TRAITS).
Each register value and `PhysicalLayerDeviceId` offers `from_bits` and `to_bits` as inherent `const` methods and implements no `From<u16>`, `From<u32>` or reverse conversion. `ieee802_3_miim` 0.10.0 implements `From<u16>` and its reverse for its registers. Change: implement `From<u16>` and its reverse for each register value, and `From<u32>` and its reverse for `PhysicalLayerDeviceId`, keeping `from_bits` and `to_bits`. Door: two-way (an addition after 0.1.0). Effort: XS.
