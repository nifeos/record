# Evidence for the shared decisions

An appendix to [the release review of
`ethernet_link_state`](../1344-ethernet-link-state-release-review.md): what the crate shows for
each shared decision of [milestone 1129 (the combine review: each crate's interface against the
best in its space)](../1129-crate-interfaces-best-in-class.md).

## Errors

[§329 (one error convention for the library crates)](../../decisions/0329-one-error-convention-for-the-library-crates.md)
does not apply: the crate has no error type and no public function can fail. `Option` in `Up` marks
an unknown speed or duplex, and `Link::Down` marks no carrier; neither is a refusal a caller
handles. `ieee802_3_miim`'s `LinkStateError` and `eth-mdio-phy`'s `PhyError` belong to their
register reads. `embassy-net-driver` has no transmit error; `xarxa-driver`'s `transmit` hands the
`DriverBuf` back, and its `NotSupported` belongs to its async waker.

## DMA regions, doorbells and tails

Not applicable: the crate touches no direct memory access path, ring, doorbell or tail.

## Register access

Not applicable: the crate reads no register and declares no register trait. Its documentation maps
a driver's register decode onto these types in prose, and the decode stays in the driver.

## Byte sinks and sources

Not applicable: the crate moves no bytes, declares no sink or source trait and has no
`embedded-io` adapter.

## Feature names

None declared. P2-4 would add an optional `defmt` feature. Its name is provisional. It waits for
the shared ruling of 2026-11-29 (UTC), which defers the rule for feature names until a second
adapter feature exists.

## Simulators

None. The crate exports no simulator.

## Contract layout

Not applicable: the crate exports no interface identity, magic or wire format.
