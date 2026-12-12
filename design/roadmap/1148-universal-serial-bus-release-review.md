---
status: PARTIAL
raised: 2026-11-26
milestone_dependencies: 1111, 1129
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1148. `universal_serial_bus`: the release review's findings

The release review of `partsfoundry/universal_serial_bus` at commit `4612f6b5`, version 0.1.0
(unpublished), under milestone 1129 (the combine review), whose
[block](1129-crate-interfaces-best-in-class.md) sets its form. The baseline is milestone 1111
(what an outside maintainer would fix before its first release), [its block](1111-usb-outside-review.md) and the cleared package
[`notes/crate-reviews/universal-serial-bus.md`](../../notes/crate-reviews/universal-serial-bus.md).
1111's three decisions stand and nothing here reopens them. The architect ratified every public
name on 2026-11-19, and the one naming rule added since, the right and permission rule, touches
none of them.

Reuse: the prior-art table weighs each host-side USB crate a caller could take instead, and the
device-side crates a caller may already know the vocabulary from.

## Finding status

- P0-1, `Refusal` and `Speed` are exhaustive: Done, partsfoundry/universal_serial_bus#6.
- P0-2, three public structs that will grow are exhaustive: Done,
  partsfoundry/universal_serial_bus#6.
- P0-3, `changes` reports through a callback of a bare `u8` and `bool`: Done,
  partsfoundry/universal_serial_bus#6.
- P0-4, `SetupPacket::request_type` is a bare `u8`: Done, partsfoundry/universal_serial_bus#6.
- P1-1, `Refusal` has no `Display` and no `core::error::Error`: Done,
  partsfoundry/universal_serial_bus#8.
- P1-2, no fallible function has an `# Errors` section: Done, partsfoundry/universal_serial_bus#6.
- P1-3, two items have an example, and neither uses `?`: Done, partsfoundry/universal_serial_bus#6.
- P1-4, the package ships the repository's machinery: Done, partsfoundry/universal_serial_bus#6.
- P1-5, `Refusal` and its field `at` break decision 0329's names: Done,
  partsfoundry/universal_serial_bus#10.
- P2-1, a general descriptor iterator: Done, partsfoundry/universal_serial_bus#6.
- P2-2, the setup packet as bytes, and its parse: Done, partsfoundry/universal_serial_bus#6.
- P2-3, the fields `DeviceDescriptor` and `ConfigurationHeader` leave out: Done,
  partsfoundry/universal_serial_bus#6.
- P2-4, the manifest has no `documentation` key: Done, partsfoundry/universal_serial_bus#6.
- P0-5, `PortChange` is exhaustive: Done, partsfoundry/universal_serial_bus_host@a0172c024b55c4b79e3b02891b6994cb62e6841a (partsfoundry/universal_serial_bus_host#34).
- P0-6, a report field holds one usage range: Done,
  partsfoundry/universal_serial_bus_host@fe487c5001360b3a92c7d433f8fe6605d92af974 (partsfoundry/universal_serial_bus_host#35).
- P0-7, `Option` for several causes: Done, partsfoundry/universal_serial_bus_host@d054f588bfd285e80c199b6d2e0a3f92da537a3e (partsfoundry/universal_serial_bus_host#33).
- P0-8, `Item` is exhaustive: Done, partsfoundry/universal_serial_bus_host@d054f588bfd285e80c199b6d2e0a3f92da537a3e (partsfoundry/universal_serial_bus_host#33).
- P1-6, the standard requests stop at two: Done, partsfoundry/universal_serial_bus_host@09831e764782cda210a74f136e1c7d7ea7db5915 (partsfoundry/universal_serial_bus_host#44).
- P1-7, six error enums return no `source`: Open.
- P1-8, one `HubError` for four entry points: Done, partsfoundry/universal_serial_bus_host@a9e6c20c3d8679fdf331b668a35af27bef9c11a1 (partsfoundry/universal_serial_bus_host#37).
- P1-9, two bare `bool`s: Done, partsfoundry/universal_serial_bus_host@d054f588bfd285e80c199b6d2e0a3f92da537a3e (partsfoundry/universal_serial_bus_host#33).
- P1-10, a match answers the first interface only: Open.
- P1-11, four refusals drop a working device: Done, partsfoundry/universal_serial_bus_host#54.
- P1-12, nothing reads a report: Open.
- P1-13, a split `SERIAL_STATE`: Done, partsfoundry/universal_serial_bus_host#54.
- P2-5, the endpoint's burst and companion: Open.
- P2-6, one port feature enum for set and clear: Done, partsfoundry/universal_serial_bus_host@09831e764782cda210a74f136e1c7d7ea7db5915 (partsfoundry/universal_serial_bus_host#45).
- P2-7, the report requests: Open. partsfoundry/universal_serial_bus_host#41 built `SET_REPORT` and the
  keyboard's lights.
- P2-8, a serial port without a union: Open.
- P2-9, the stages of a storage command: Open.
- P2-10, `BusAddress` meets no request builder: Done, partsfoundry/universal_serial_bus_host#54.

P0-5 to P2-10 and D14 are in
[the built-scope check](1148-universal-serial-bus-release-review/built-scope-check.md).

## Open decisions

None. D1 to D14 carry rulings.

## Goal

A stranger writing a host controller driver with no operating system picks this crate for the
part of a keyboard driver that is about USB. It finds the keyboard's endpoint in bytes a device
sent, builds the four requests that bring it up, and turns two boot reports into key events. It
needs no unsafe code, no allocator and no dependency. Its types can grow after 0.1.0 without breaking
that stranger's code, and its refusals print and compose with `?`.

## What the review read and ran

[The appendix](1148-universal-serial-bus-release-review/what-was-checked.md) names every source,
command and system outside Rust that the review used, and
[the guidelines table](1148-universal-serial-bus-release-review/api-guidelines.md) marks all 54 items.

## Prior art

Measured from the crates.io API on 2026-11-26 (UTC). A stranger brings this crate the problem of
finding a boot keyboard behind a host controller and reading its keys. No crate on crates.io does
that alone, so the review also reads OpenBSD and Linux, which do the same job in a kernel.

| crate or system | role | version read | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `crab-usb` | ranked 1: a no_std host stack with xHCI, EHCI and DWC2 | 0.12.1 | 35,428 | 19,601 | 2 | 2026-09-11 |
| `usb-if` | `crab-usb`'s descriptor types | 0.8.0, measured | 33,202 | 21,184 | 2 | 2026-08-20 |
| `nusb` | ranked 2: user-space host access, the descriptor parser benchmarked | 0.2.9 | 2,420,609 | 1,142,486 | 182 | 2026-10-24 |
| `rusb` | measured, not read: libusb bindings | 0.9.4 | 10,538,976 | 2,063,423 | 170 | 2024-04-27 |
| `usbh` | ranked 3: a no_std host stack with a boot keyboard driver | 0.1.0 | 1,542 | 10 | 0 | 2023-08-06 |
| `usb-host` | a no_std host trait set with descriptor structs | 0.1.3 | 8,009 | 87 | 2 | 2022-10-12 |
| `usb` | measured, not read | 0.3.0 | 21,489 | 307 | 0 | 2025-03-02 |
| `usb-device` | neighbor: the device side's descriptor writer | 0.3.2 | 5,591,503 | 967,462 | 132 | 2024-03-06 |
| `usbd-hid` | neighbor: the device side's keyboard report | 0.10.2 | 1,619,958 | 301,549 | 20 | 2026-09-02 |
| `usbd-human-interface-device` | measured, not read: device-side HID | 0.6.1 | 47,402 | 3,047 | 2 | 2026-08-23 |
| `keycode` | neighbor: usage and scan code tables | 1.0.0 | 250,047 | 83,579 | 17 | 2025-03-19 |
| `hidreport` | measured, not read: a HID report descriptor parser | 0.6.0 | 76,240 | 42,456 | 6 | 2026-01-22 |
| `hut` | measured, not read: the HID Usage Tables as types | 0.6.0 | 70,457 | 37,296 | 6 | 2026-10-13 |
| OpenBSD `sys/dev/usb/ukbd.c`, `sys/dev/hid/hidkbd.c`, `sys/dev/usb/usb_subr.c` | outside Rust | revisions 1.91, 1.15, 1.169 | | | | |
| Linux `drivers/hid/usbhid/usbkbd.c`, `drivers/usb/core/config.c` | outside Rust | v6.18 | | | | |

### What `universal_serial_bus` does better

- Than `crab-usb`: it is the part a caller can take without the rest. `crab-usb` 0.12.1 needs
  `alloc` and takes 17 dependencies, with an eighteenth optional (among them `dma-api`, `tock-registers`, `xhci`, `futures`,
  `crossbeam` and `usb-if`); its descriptors arrive through its own async device type, and it has
  no HID keyboard layer. This crate has no dependencies, allocates nothing, forbids unsafe code and
  proves its walk and its report diff with five Kani harnesses.
- Than `nusb`: `nusb`'s `descriptors` module is the best descriptor reader read, with a general
  `DescriptorIter` and typed views, but it comes with a whole std user-space stack. Its walk stops quietly (with a log line) at a descriptor whose length is below
  2 or past the buffer, where this crate answers `Refusal::Malformed { at }` naming the offset. On
  the same 94 bytes this crate's walk to the keyboard's endpoint took 41.6 ns and `nusb`'s
  took 75.5 ns (Measured performance).
- Than `usbh`: `usbh` 0.1.0's keyboard driver casts the report with `unsafe`, reports pressed keys
  with no release events and no phantom check, and parses descriptors with `nom`.
- Than `usb-host`: `usb-host` 0.1.3 is a trait set with `repr(C)` descriptor structs and no walk.
- Than `usbd-hid` and `keycode`: they build reports on the device side or map key names; neither
  reads a report from a device. Their `KeyboardReport` and `KeyMap` types are the vocabulary a
  caller may already know, and this crate's `BootReport` holds the same report in seven bytes,
  without the reserved one.
- Than OpenBSD and Linux: it answers a bad descriptor length with a refusal naming its offset.
  Linux's `usb_parse_configuration` logs one and skips the rest of the configuration, and
  OpenBSD's `usbd_find_idesc` stops only at a length of 0. It drops a phantom report whole, where
  Linux skips each slot holding 1 to 3. It reports a key listed twice in one report once, where
  OpenBSD's `hidkbd_decode` adds it twice.

## The items

Effort is S (half a day), M (a day or two) or L (longer). A P0 change is one that a caller
builds on from the day 0.1.0 appears, so it ships in 0.1.0 or never ships.

### P0: the 0.1.0 interface

#### P0-1. `Refusal` and `Speed` are exhaustive

Verified in source.
Neither enum has `#[non_exhaustive]`, and the README's BUGS list says so. A caller's `match` on
`Refusal` breaks when a parser learns a new refusal (a configuration with no interface, a device
descriptor that names zero configurations). `Speed::Super` already covers SuperSpeedPlus, but a
`match` on `Speed` breaks when the crate names a speed outside its four, such as the wireless
speed Linux's `usb_device_speed` carries. The struct-like variants `Malformed`, `NoInterruptIn`
and `PacketTooSmall` break each caller who names their fields when one gains a field.
Change: `#[non_exhaustive]` on both enums and on each struct-like variant, and the BUGS line goes.
Door: one-way (D1 and D7). Effort: S.

#### P0-2. Three public structs that will grow are exhaustive

Verified in source.
`DeviceDescriptor` (six public fields), `ConfigurationHeader` (three) and `BootKeyboard` (five)
have every field public and no `#[non_exhaustive]`. Each leaves out fields of the descriptor it
reads (P2-3), so adding one later breaks every caller that builds or destructures it, and a caller
can build a `BootKeyboard` that no device described. The specification fixes the bytes of
`SetupPacket` and `BootReport`, so neither grows. `BootReport`'s public fields still let a caller
build a report that `parse` refuses, such as one with usage 1 (error rollover) in a key slot.
Change: `#[non_exhaustive]` on the three, fields still readable; `BootReport` takes private fields,
getters and a constructor that refuses what `parse` refuses, which a caller's test uses to feed
`changes`; `SetupPacket` stays as it is. Door: one-way (D2). Effort: S.

#### P0-3. `changes` reports through a callback of a bare `u8` and `bool`

Verified in source (C-CUSTOM-TYPE, C-GENERIC).
`changes(before, after, event: &mut dyn FnMut(u8, bool))` calls back once per change, at most 20
times, in the order modifiers, releases, presses. The `bool` is press or release with nothing at
the call site to say which, and a caller who wants to stop early, count, or feed a queue must do it
inside a closure. 1111's decision 2 fixed what the events are (usages), not how they arrive. Every
comparator that reports keys hands back data: `usbh`'s `pressed_keys` is an iterator and
`take_event` returns a value, and `nusb`'s walk is an iterator. Change: `changes` returns an
iterator, a type holding the two reports and a cursor, of a `KeyChange` struct with `usage: u8` and
a two-variant `Press` and `Release` enum, both `#[non_exhaustive]`. A callback caller writes
`for_each`. The two Kani harnesses on events move to the iterator. The new type names need a
naming ruling. Door: one-way (D3). Effort: M.

#### P0-4. `SetupPacket::request_type` is a bare `u8`

Verified in source (`src/request.rs`) and in `usb-host`'s.
`bmRequestType` packs a direction, a type and a recipient, and type 3 and recipients 4 to 31 are
reserved (USB 2.0 Table 9-2). The public `request_type: u8` takes any byte. `usb-host` 0.1.3 types
the field as `RequestType`, built from the three parts.
Change: a `RequestType` newtype with a constructor from the three parts and a `get`, names
provisional. Door: one-way (D6). Effort: S.

### P1: before the first release

#### P1-1. `Refusal` has no `Display` and no `core::error::Error`

Verified in source (C-GOOD-ERR).
`Refusal` derives `Debug`, `Clone`, `Copy`, `PartialEq` and `Eq` only, so a caller cannot print it
or return it through a `Box<dyn Error>` or an `anyhow` chain. `crab-usb`'s `HostError` has both,
through `thiserror`. Change: a `Display` that names the offset or field each variant carries, and
`impl core::error::Error`, in the shape the errors decision of milestone 1129 picks. Adding them
later is additive. Door: two-way. Effort: S.

#### P1-2. No fallible function has an `# Errors` section

Verified in source (C-FAILURE).
`DeviceDescriptor::parse`, `ConfigurationHeader::parse` and `find_boot_keyboard` return `Result`,
and `BootReport::parse` and `control_maximum_packet_bytes` return `Option`. None has an `# Errors`
heading; some of them describe their refusals in prose. Change: an `# Errors` section on
each, naming the variants it can return or when it answers `None`. Door: two-way. Effort: S.

#### P1-3. Two items have an example, and neither uses `?`

Verified in source (C-CRATE-DOC, C-EXAMPLE, C-QUESTION-MARK).
Only `find_boot_keyboard` and `changes` carry a doctest; the crate page has none, and the README's
example is not included as one, so it is not compiled. Nothing in `request` has an example. Both
doctests `unwrap`. Change: include the README as the crate page with `#![doc =
include_str!("../README.md")]`, give each public function an example, and use `?` in a function
returning `Result<(), Refusal>`. Door: two-way. Effort: S.

#### P1-4. The package ships the repository's machinery

Verified with `cargo package --list` (C-METADATA).
The manifest has no `include`, so the package carries `CODEOWNERS`, `_typos.toml`, `deny.toml`,
`rustfmt.toml`, `docs/stranger-test.md` and the five falsification patches beside the source.
Change: an `include` list of `src/`, the licenses, the README and the changelog. Door: two-way.
Effort: S.

#### P1-5. `Refusal` and its field `at` break decision 0329's names

Verified in source (C-WORD-ORDER).
Decision 0329 names a position `offset` (rule 6) and ends an error type's name in `Error` (rule
10). Change: `Malformed { offset }`, and `DescriptorError` (provisional), since only the descriptor
parsers return it. Door: one-way at publish. Effort: S.

### P2: may follow

P2-1 to P2-4 are in [the appendix](1148-universal-serial-bus-release-review/may-follow.md).

### Measured performance

Run on a Linux x86_64 host, an Intel Xeon Platinum 8160 at 2.10 GHz, with rustc 1.100.0 in release
mode; the best of seven runs of ten million calls each. [The appendix](1148-universal-serial-bus-release-review/what-was-checked.md) holds the bench.

| what | ns per call | what it includes |
|---|---|---|
| `find_boot_keyboard` | 41.6 | the header parse and the walk of 94 bytes, three interfaces, the keyboard last |
| `nusb` 0.2.9 walk | 75.5 | `ConfigurationDescriptor::new`, then `interface_alt_settings` and `endpoints` to the same endpoint |
| two `BootReport::parse` and `changes` | 40.4 | two parses with the phantom check, then seven events into a closure |
| a port of Linux `usb_kbd_irq`'s loop | 19.0 | the same seven events, no parse, no phantom check, no duplicate check |

The walk runs once per device and a boot keyboard sends at most one report a millisecond, so
neither cost matters to a driver.

## One-way doors

D1 to D7 are ruled (2026-11-29 UTC), D8 to D12 (2026-12-02 UTC), and D13 and D14
(2026-12-08 UTC). Each states the rule, then the reason.

- D1, exhaustive enums (P0-1; ruled 2026-11-29). `Speed` stays `#[non_exhaustive]`, as built. The
  error enum and its variants with named fields follow rule 4 of
  [decision 0329](../decisions/0329-one-error-convention-for-the-library-crates.md).
- D2, structs that will grow (P0-2; ruled 2026-11-29). `DeviceDescriptor`, `ConfigurationHeader` and
  `BootKeyboard` are `#[non_exhaustive]`. `BootReport` has private fields and a validating `new`.
  `SetupPacket` stays exhaustive with public fields.
- D3, how `changes` delivers events (P0-3; ruled 2026-11-29). `changes` returns an iterator of
  `KeyChange`, as built.
- D4, one error type for the crate (ruled 2026-11-29). Rule 8 of decision 0329 settles it. The
  three descriptor parsers share variants, so they share one enum, now named `DescriptorError`.
- D5, the usage and the descriptor kind (ruled 2026-11-29). They stay a bare `u8`.
- D6, the request type (P0-4; ruled 2026-11-29). `RequestType` is a newtype, as built. The raw bit
  masks `DEVICE_TO_HOST`, `CLASS` and `TO_INTERFACE` leave the public surface. Built in
  partsfoundry/universal_serial_bus#11, merged at
  `partsfoundry/universal_serial_bus@09baf33c15448ffe2687bcd407804b9967ea0b7f`.
- D7, the variants of the error enum with named fields (P0-1; ruled 2026-11-29). Rule 4 of
  decision 0329 settles it.
- D8, the port change enum (P0-5; ruled 2026-12-02). `PortChange` is `#[non_exhaustive]`, as
  the built-scope check recommends and records.
- D9, a report field's usages (P0-6; ruled 2026-12-02). An iterator in item order with ranges
  expanded lazily, as the built-scope check recommends and records.
- D10 to D12 (P0-7, P1-8 and P1-9; ruled 2026-12-02) and D13 and D14 (ruled 2026-12-08), as
  [the built-scope check](1148-universal-serial-bus-release-review/built-scope-check.md#one-way-doors)
  records.

## Evidence for the shared decisions

- **Errors.** One enum, `Refusal`, with six variants: `Truncated`, `NotThatDescriptor`,
  `Malformed { at: u16 }`, `NoBootKeyboard`, `NoInterruptIn { interface: u8 }` and
  `PacketTooSmall { maximum_packet_bytes: u16 }` (`src/descriptor.rs`). The fields are already
  named. It implements neither `Display` nor `core::error::Error` (P1-1) and is exhaustive (P0-1).
  `BootReport::parse` and `control_maximum_packet_bytes` answer `Option` by 1111's decision 3, since
  a short or phantom report has one cause. The census row counts one error type and zero `Error`
  impls.
- **Direct memory access regions.** Not applicable. The crate reads and writes only slices the
  caller passes (`&[u8]` in, values out); it hands no buffer to a device and holds no address.
- **Doorbells and tails.** Not applicable. There is no ring. `SetupPacket::to_u64` builds the
  quadword an xHCI setup stage carries; the caller's driver owns the ring.
- **Register access.** Not applicable. The crate touches no hardware (`src/lib.rs` documents it as
  pure computation) and defines no register trait.
- **Byte sinks.** Not applicable: `changes` reports events, not bytes (P0-3).
- **Feature names and simulators.** Not applicable. The manifest declares no features and no
  dependencies, and the crate exports no simulator.
- **Memory regions.** Not applicable. The crate allocates nothing.

## Follow-on

- **Done.** The seven doors, ruled 2026-11-29 (UTC), and D6's removal of the raw bit masks, in
  partsfoundry/universal_serial_bus#11. No other shared decision applies.
- **Outstanding.** Each finding above that reads Open. Checked by running `script/review-status --open`.

## Done when

Each P0 and P1 reads Done or Will not fix; D1 to D14 carry rulings; and `script/review-status`
shows the block BUILT.

## BUGS

- The review did not run Kani; the harness count is from source.
- The review measured `rusb`, `usb`, `usb-if`, `usbd-human-interface-device`, `hidreport` and
  `hut` and did not read them.
- The report-diff comparison is against a port of Linux's loop written for the bench, since no
  crate on crates.io diffs two boot reports.
- The review read the OpenBSD files from the GitHub mirror's untagged main branch; the table gives
  each file's own revision.

## Index row

The release review of `universal_serial_bus` against `crab-usb`, `nusb`, `usbh`, `usb-host`, the
device-side crates, OpenBSD and Linux: four one-way changes before 0.1.0, four smaller fixes
before the release, and seven doors to rule. The built-scope check holds the modules of the wider scope to
the same bar: four more one-way changes, eight fixes, and six doors.
