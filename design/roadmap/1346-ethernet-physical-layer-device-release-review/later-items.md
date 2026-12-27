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
