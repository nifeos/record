# P2: may follow

An appendix to [the milestone](../1148-universal-serial-bus-release-review.md).

## P2-1. A general descriptor iterator

Verified in source (C-INTERMEDIATE).
`find_boot_keyboard` is the only walk, so a caller that wants a mouse, a hub or a second interface
writes its own, with the length checks this crate already proves. `nusb` 0.2.9's `DescriptorIter`
and its `interfaces()` and `endpoints()` views are the model. Change: a no_std `Descriptors`
iterator over a configuration that yields each descriptor's bytes or a `Refusal`, with
`find_boot_keyboard` rewritten above it and the walk's proofs moved to it. Door: two-way; it adds.
Effort: M.

## P2-2. The setup packet as bytes, and its parse

Verified in source (C-CONV-TRAITS).
`SetupPacket::to_u64` packs the packet as the little-endian quadword an xHCI setup stage carries.
A DWC2 or EHCI driver writes eight bytes instead, and a test or a device-side reader wants to parse
them. Change: `to_le_bytes() -> [u8; 8]`
and `from_le_bytes`, with `From` both ways. Door: two-way. Effort: S.

## P2-3. The fields `DeviceDescriptor` and `ConfigurationHeader` leave out

Verified in source.
`DeviceDescriptor` has no subclass, protocol, device release or string indices, which a device
with class 0xef (interface association) or a log line needs; `ConfigurationHeader` has no
attributes or maximum power. `nusb` exposes all of them. Change: add them once P0-2 has made the
structs non-exhaustive. Door: two-way after P0-2. Effort: S.

## P2-4. The manifest has no `documentation` key

Verified in `Cargo.toml` (C-METADATA).
Change: add it. Door: two-way. Effort: S.
