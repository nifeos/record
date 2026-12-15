---
status: DECIDED
raised: 2026-12-15
decided: 2026-12-15
ratified_by: calef
---

# 340. The shape of a USB 3 port's status and plan

*(The section number is provisional until the merge queue lands it.)*

Raised 2026-12-15 (UTC) by the session that ran the names round,
partsfoundry/universal_serial_bus_host#95. Decided the same day: the architect ruled that the
choice is the correct long-term interface, made on Rust's terms and not on the cost of changing an
API version.

## Background

A hub reports a port's status in two 16-bit words, and USB 2.0 and USB 3.2 fill them differently.
Bit 8 carries power in USB 2.0 and the low bit of the four-bit link state in USB 3.2. Bit 2 carries
suspend in USB 2.0 and nothing in USB 3.2. Power sits at bit 9 in USB 3.2, where USB 2.0 holds the
low-speed bit. The speed bits at 10:9 of USB 2.0 overlap the USB 3.2 power bit and its reserved
bits. The crate reads both layouts, and one accessor cannot be right for both.

The crate already splits the decoded values by layout: `PortStatus` and `SuperSpeedPortStatus`,
with `PortChange` and `SuperSpeedPortChange`. Pull request
partsfoundry/universal_serial_bus_host#86 added the USB 3 types and a port plan that carries the
layout as a runtime value and names its USB 3 constructors with a `_super_speed` suffix. The names
round (partsfoundry/universal_serial_bus_host#95) settled every name but this shape.

The layout comes before the plan: the host learns it from which hub descriptor the device
sent (`HubDescriptor` for USB 2.0, `SuperSpeedHubDescriptor` for USB 3.2), and a plan never changes
layout.

## The rule in force

The long-term interface has three parts.

1. Each layout keeps its own decoded status and change types. `PortStatus` and `PortChange` stay
   USB 2.0's; `SuperSpeedPortStatus`, `SuperSpeedPortChange` and `LinkState` stay USB 3.2's. Every
   accessor reads a field its layout defines, and nothing else.

2. One public enum joins the two layouts, with one variant carrying each layout's status type. It
   is the crate's existing private join (`ObservedStatus`) made public. Queries both layouts share
   (connection, enable, over-current, reset, power, speed) are methods on it, each a match over the
   variants. Queries only one layout has stay on that layout's type, reached through its variant.
   The enum name is provisional until the names round settles it.

3. The port plan is generic over the layout. A sealed trait (provisional name `PortLayout`) ties a
   zero-sized marker type for each layout to that layout's status and change types. `PortConnection`
   takes the marker as a type parameter: `new` and `after_status_change` are one constructor each,
   not two suffixed pairs, and the connection carries no runtime kind and no `is_super_speed`.
   `PortProgress` takes the same type parameter; one `OtherChange` variant carries the layout's own
   status type. Layout-specific steps (how a reply parses, which change selector clears a bit, the
   warm reset a USB 3 link may need) belong to that layout's implementation of the sealed trait.
   The sequence of steps appears once. The trait stays sealed so callers cannot add a layout, while
   still writing generic code over the two the crate defines.

Names for the new items are provisional and wait on the naming round; the shape does not.

## Why this is the Rust shape

Rust's type system carries the layout so no value can be on the wrong side of it. A sum type with
payloads describes "one of two decoded statuses" without a tag beside raw words, and an exhaustive
match makes a third layout a compile-time obligation at every site. A type parameter on the plan
puts the layout where the hub descriptor already knows it. A USB 3 plan and a USB 2.0 plan are
different types, and passing the wrong layout is a type error, not a runtime branch. The sealed trait
keeps the set of layouts closed and lets a host write generic code once and monomorphize it per
layout, with no runtime tag and no dispatch cost. The value-consuming transitions the plan already
has stay, so nothing can drive a finished plan.

## The alternatives, and why they lose

- Sibling types with `_super_speed` constructors, as `main` has: honest types but a runtime kind on
  every plan and every operation duplicated under a layout-suffixed name. The type system knows the
  layout and the interface throws it away.
- One runtime layout argument, keeping both status types: removes the suffix but keeps the runtime
  tag and lets a caller pair a plan with a layout its hub is not. The progress variant that carries
  either status needs a second representation.
- One `PortStatus` struct with a layout field: illegal combinations become representable, and
  shared accessors either return impossible values or read the same bits differently by layout. A
  wrong layout gives a wrong answer at runtime where the compiler should refuse the call.
- One `PortStatus` enum with variants carrying the two decoded types is not the third option. It is
  part of the rule above: the Rust sum type replaces the tagged struct; it does not merge the
  decoded values.

## Is the premise true

Checked 2026-12-15 against 0.1.0 and `main`. Yes. `PortStatus::speed` reads bit 9 as low speed
while `SuperSpeedPortStatus::is_powered` reads the same bit as power, so the two layouts cannot
share one accessor set. USB 2.0 Table 11-21 and USB 3.2 Table 10-13 fix the bits. The hub descriptor
type settles the layout before any port plan exists.

## Prior art, read from source

FreeBSD holds one `struct usb_port_status` in `sys/dev/usb/usb.h`, with `UPS_PORT_POWER` 0x0100,
`UPS_PORT_POWER_SS` 0x0200 beside `UPS_LOW_SPEED` 0x0200, and `UPS_PORT_LINK_STATE_GET` at bits
8:5. Linux holds one `struct usb_port_status` in `include/uapi/linux/usb/ch11.h`, with
`USB_PORT_STAT_POWER` 0x0100, `USB_PORT_STAT_LOW_SPEED` 0x0200 beside `USB_SS_PORT_STAT_POWER`
0x0200, and `USB_PORT_STAT_LINK_STATE` 0x01e0. Each reads the word by the layout the device's speed
gives. One struct is what C has; it does not make the tagged struct the right shape in a language
with sum types and generic types.

## What the tree does in the analogous case

`descriptor::DeviceCapability` gives each layout its own decoded type and joins them in one enum.
`hub::PortProgress` already has one variant per layout and the crate joins the two statuses in a
private enum. Milestone 1129 (the combine review) asks each crate to make misuse unrepresentable
with newtypes, typestate, private fields and sealed traits. This shape uses all four.

## The seven questions

1. What else did this weigh? Sibling suffix names, a runtime layout argument, and one tagged
   struct; each loses on a Rust ground above, not on transition cost.
2. What does the tree do? `DeviceCapability` joins per-layout decoded types in an enum; the plan's
   private status join is the same pattern. The release review's misuse axis names typestate and
   sealed traits.
3. Prior art: FreeBSD and Linux, read above. Both keep one C struct, which is C's only option.
4. Is the premise true: yes, measured against the specifications and the hub descriptor types.
5. Cost: one public enum and two zero-sized layout markers, a sealed trait, and a type parameter
   on two types. Generic host code gets shorter; layout-specific code names its layout once.
6. How reversible: 0.1.1 has merged and stays unpublished; the change lands before the release
   publishes it. After that the names and shapes are public API.
7. Would we choose this if all cost the same? Yes. It is the only shape that puts the layout in the
   type system and keeps each layout's accessors honest.

## What waits on this

The crate change to the shape above before the 0.1.1 release run of
partsfoundry/universal_serial_bus_host, and the close of the names round
(partsfoundry/universal_serial_bus_host#95). The live USB 3 run
(partsfoundry/universal_serial_bus_host#116) does not wait.
