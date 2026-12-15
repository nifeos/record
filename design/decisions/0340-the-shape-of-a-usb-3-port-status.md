---
status: PROPOSED
raised: 2026-12-15
---

# 340. The shape of a USB 3 port's status and plan

*(The section number is provisional until the merge queue lands it.)*

Raised 2026-12-15 (UTC) by the session that ran the names round of
partsfoundry/universal_serial_bus_host (#95), from the review of #86 and the one question that
round left open.

## Background

A hub reports a port's status in two 16-bit words, and USB 2.0 and USB 3.2 fill them differently.
Bit 8 carries power in USB 2.0 and the low bit of the four-bit link state in USB 3.2. Bit 2 carries
suspend in USB 2.0 and nothing in USB 3.2. Power sits at bit 9 in USB 3.2, where USB 2.0 holds the
low-speed bit. The speed bits at 10:9 of USB 2.0 overlap the USB 3.2 power bit and its reserved
bits. The crate reads both layouts, and one accessor cannot be right for both.

Version 0.1.0, published 2026-12-11, carries `PortStatus::parse(bytes)`, its accessors,
`PortConnection::new(port)` and `PortConnection::after_status_change(port)`. Pull request #86 built
USB 3 support, merged 2026-12-15 in the 0.1.1 release and not yet published. It adds
`SuperSpeedHubDescriptor`, `SuperSpeedPortStatus`, `SuperSpeedPortChange`, `LinkState`, four
request builders, and the plan's `new_super_speed` and `after_status_change_super_speed`. The names
round settled every name except the shape, which is this question.

## The question

Should a USB 3 port keep sibling types with `_super_speed` constructors, take one constructor that
names the layout, or fold both layouts into one `PortStatus`?

## The options

### A. Sibling types and `_super_speed` constructors

`PortStatus` and `SuperSpeedPortStatus` are separate types, each with the accessors its layout
defines: suspend and `PortChange` on the first, link state and `SuperSpeedPortChange` on the
second. A host calls `PortConnection::new` for a USB 2.0 port or `PortConnection::new_super_speed`
for a USB 3 port, and `PortProgress` reports `OtherChange(PortStatus)` or
`SuperSpeedOtherChange(SuperSpeedPortStatus)`.

Cost: about twenty new public names, four constructors where B has two, and two status types and
two change types. It breaks no call that 0.1.0 published.

### B. One constructor that names the layout

Both status types stay. The host calls `PortConnection::new(port, PortKind::SuperSpeed)`, and
`PortKind` becomes public.

Cost: 0.1.0 publishes `PortConnection::new` and `after_status_change`, and Rust has no overloading,
so the new parameter replaces the old call rather than joining it. Every 0.1.0 caller of the plan
breaks. Built as `new_with_kind` beside the old constructor instead, it is A with a redundant call.

### C. One `PortStatus` that carries its layout

`SuperSpeedPortStatus` goes. `PortStatus::parse` takes the layout, `is_powered` and `is_suspended`
read different bits by layout, `link_state` returns `Option<LinkState>`, and one change enum covers
both layouts.

Cost: 0.1.0 publishes `PortStatus::parse`, so its new parameter breaks every caller. The shared
accessors keep their names and change meaning, so a wrong layout returns a wrong answer instead of
failing to build. `PortChange` grows the USB 3.2 changes, which `has_changed` then accepts on a USB
2.0 port and answers `false`. Built as `parse_with_layout` beside `parse`, it keeps the signature
and the two-meanings accessors.

## Recommendation

A. It is the only option that breaks nothing that 0.1.0 published, and each status type exposes
only the fields its layout defines. B and C each trade a break for fewer names, which is the
smaller currency here. The tree's own pattern is A: `descriptor::DeviceCapability` joins
`Usb20ExtensionCapability` and `SuperSpeedCapability`, one decoded type per layout, and
`PortProgress` already joins the two status types the same way.

## Is the premise true

Checked 2026-12-15 against 0.1.0 and `main`. Yes. `PortStatus::speed` reads bit 9 as low speed
while `SuperSpeedPortStatus::is_powered` reads the same bit as power, so the two layouts cannot
share one accessor set. USB 2.0 Table 11-21 and USB 3.2 Table 10-13 fix the bits.

## Prior art, read from source

FreeBSD holds one `struct usb_port_status` in `sys/dev/usb/usb.h`, with `UPS_PORT_POWER` 0x0100,
`UPS_PORT_POWER_SS` 0x0200 beside `UPS_LOW_SPEED` 0x0200, and `UPS_PORT_LINK_STATE_GET` at bits
8:5. Linux holds one `struct usb_port_status` in `include/uapi/linux/usb/ch11.h`, with
`USB_PORT_STAT_POWER` 0x0100, `USB_PORT_STAT_LOW_SPEED` 0x0200 beside `USB_SS_PORT_STAT_POWER`
0x0200, and `USB_PORT_STAT_LINK_STATE` 0x01e0. Each reads the word by the layout the device's speed
gives, which is C's shape in C, where one bit may carry two meanings without a compiler's help.

## What the tree does in the analogous case

`descriptor::DeviceCapability` gives each layout its own decoded type and joins them in one enum.
`hub::PortProgress` carries `OtherChange(PortStatus)` and
`SuperSpeedOtherChange(SuperSpeedPortStatus)`. For the other choice, `audio` passes an
`AudioVersion` where one type serves both versions and the fields do not overlap, and
`vendor_serial` takes a `Family` for its three chips.

## The seven questions

1. What else did this weigh? B and C above, each with the call it replaces, and B's and C's
   non-breaking variants, which stop buying the fewer names.
2. What does the tree do? A, in `DeviceCapability` and `PortProgress`; a version parameter, in
   `audio` and `vendor_serial`, where the layouts do not collide as these do.
3. Prior art: FreeBSD and Linux, read above. Both keep one struct and read it per layout.
4. Is the premise true: yes, measured against the published 0.1.0 and the specification tables.
5. Cost: A adds names and breaks nothing; B replaces two published calls; C replaces one and gives
   two accessors two meanings.
6. How reversible: 0.1.0 sits on crates.io, and the 0.1.1 work sits on `main`, unpublished. A
   ruling before 0.1.1 publishes costs no release. B and C break 0.1.0 callers whenever they land.
7. Would we choose A if all cost the same? Yes. A alone keeps every accessor honest without a
   break; B and C save names at the price of a break.

## What waits on this

The 0.1.1 release run of partsfoundry/universal_serial_bus_host, and the names round #95, which
closes on the ruling. The live USB 3 run (#116) does not wait.
