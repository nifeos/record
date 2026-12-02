# The built scope, checked against the review's bar

An appendix to [the milestone](../1148-universal-serial-bus-release-review.md).

The review found the keyboard-only scope short of its comparators, and
[1111's scope ruling](../1111-usb-outside-review.md#scope) set the host side of chapter 9 for any
device. This appendix checks the code that meets that scope against the bar the review set. It
reads only what the crate gained after `09baf33c`, the commit the review's last door landed at. It
reopens neither the scope nor a ratified name, and a name a finding proposes is provisional.

## What the check read and ran

`partsfoundry/universal_serial_bus_host` at `2d89f9ec9d3f2c8667861d38b70679d0340d67fc`, the head of
`main` on 2026-12-01 (UTC), version 0.1.0, `publish = false`. A fresh-context lane read it and
wrote nothing to the repository. It read no report of the lanes that built the crate.

- Read: every module under `src/` above its `#[cfg(test)]` line, and `Cargo.toml`.
- Ran, in an exported copy on a Linux x86_64 host: `cargo test` and
  `cargo build --lib --target x86_64-unknown-none` pass.
- Ran a scratch binary that depends on the crate by path, for each finding marked "by running".

## Prior art

Measured from the crates.io API on 2026-12-01 (UTC), for the wider scope.

| crate or system | role | version read | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `embassy-usb-host` | ranked 1: an async no_std host stack with hub, mass storage, HID and serial classes | 0.1.0 | 7,893 | 4,092 | 5 | 2026-05-03 |
| `cotton-usb-host` | ranked 2: an async no_std host stack with hub support | 0.3.0 | 3,470 | 288 | 2 | 2026-06-02 |
| `usbh` | ranked 3: a no_std host stack with a boot keyboard driver | 0.1.0 | 1,545 | 13 | 0 | 2023-08-06 |
| `hidreport` | neighbor: a report descriptor parser for `std` | 0.6.0 | 80,261 | 43,460 | 6 | 2026-01-22 |
| `usb-device` | neighbor: the device side; it has no host side | 0.3.2 | 5,639,422 | 979,507 | 133 | 2024-03-06 |
| `embassy-usb` | neighbor: the device side of the stack above | 0.6.0 | 1,424,333 | 305,870 | 51 | 2026-03-20 |
| Linux `drivers/usb/core/hub.c`, `drivers/usb/storage/transport.c`, `drivers/usb/class/cdc-acm.c` | outside Rust | v6.18 | | | | |
| TinyUSB `src/host/usbh.c`, `src/host/hub.c`, `src/class/msc/msc_host.c`, `src/class/hid/hid_host.c` | outside Rust | 0.18.0 | | | | |
| FreeBSD `sys/dev/usb/storage/umass.c` | outside Rust | release 14.3.0 | | | | |
| OpenBSD `sys/dev/usb/umass.c`, `uhub.c`, `umodem.c`, `usb.h`, `sys/dev/hid/hid.c` | outside Rust | revisions 1.82, 1.99, 1.70, 1.65, 1.10 | | | | |

No Rust host stack draws 10,000 downloads in 90 days, so the systems outside Rust carry the
comparison.

### What the new code does better

- Than `embassy-usb-host` and `cotton-usb-host`: a caller takes it without an executor or a host
  controller trait. Both drive the transfers through async pipes, which a driver that owns its
  rings cannot use.
- Than `embassy-usb-host`: its `find_cdc_acm` and `find_msc` answer `Option`, so a caller cannot
  tell a device with no such interface from one whose interface lacks an endpoint. Each match here
  names the interface and what it lacked. Its hub driver fails on any change bit it does not
  handle; `PortStatus::changes` here yields each one.
- Than every comparator: each parser states what it refuses, and 24 Kani harnesses, each with the
  patch that breaks it, prove the parsers total.

## The items

Effort is S (half a day), M (a day or two) or L (longer), as in the block.

### P0: the 0.1.0 interface

#### P0-5. `PortChange` is exhaustive, and a published change bit is missing from it

Verified in source and by running.
`hub::PortChange` has five variants and no `#[non_exhaustive]`, and `PortChange::ALL` is a public
`[PortChange; 5]`, so its length is part of its type. `PortStatus::parse` refuses a reply that sets
bit 5 of either word with `HubError::ReservedStatusBits`. OpenBSD's `usb.h` names that bit,
`UPS_PORT_L1` and `UPS_C_PORT_L1`, from the link power management addendum to USB 2.0, with the
clear selector `UHF_C_PORT_L1` (23), and three more change bits for a USB 3 hub. A sixth change
breaks every `match` on the enum and every use of the array's type, as the review's P0-1 found of
`Speed`.
Change: `#[non_exhaustive]` on `PortChange`, and a function or an iterator in place of the array.
`hub::StatusChange`, one bit for the hub and one for each port, is the bitmap's full definition
and stays exhaustive.
Door: one-way (D8). Effort: S.

#### P0-6. A report field holds one usage range, so a field with two reads wrong

Verified in source and by running.
`human_interface_device::ReportField` has the public fields `usage_minimum` and `usage_maximum`,
each an `Option<Usage>`, and a copy of at most `MAXIMUM_USAGES` (32) explicit usages. A second
`Usage Minimum` before the same main item overwrites the first. The probe gave one `Input` item of
eleven values the ranges 0xe0 to 0xe7 and 0x04 to 0x06. The field came back with minimum 4,
maximum 6 and no usages, so eight of its values lost their meaning with no refusal. OpenBSD's
`hid.c` keeps one list of ranges in item order, a `Usage` being a range of one, and so keeps the
order that decides the usage each value takes. It holds 64 (`MAXUSAGE`) and drops any past them;
a 33rd explicit usage here refuses the whole descriptor (`ReportDescriptorError::TooManyUsages`).
Verified in source, holding the range apart from the list also loses the order between an
explicit usage and a range. It leaves a range of 0 to 0xffff for a caller to walk 65,536 usages,
and accepts a maximum below its minimum with no refusal.
Change: `ReportField::usages` yields every usage in item order with each range expanded, read from
the descriptor's bytes, and the two range fields, the inline array and `MAXIMUM_USAGES` go.
Borrowing the descriptor makes the types `ReportField<'a>` and `MainItem<'a>`.
Door: one-way (D9). Effort: M.

#### P0-7. Two functions answer `Option` for several causes

Verified in source and by running.
`mass_storage::CommandBlockWrapper::new` answers `None` for an empty command block, one longer
than 16 bytes, and a logical unit above 15. `mass_storage::maximum_logical_unit` answers `None`
for a reply of the wrong length and for a value above 15. Rule 1 of
[decision 0329](../../decisions/0329-one-error-convention-for-the-library-crates.md) keeps `Option`
for an absence with one cause and makes what the input decides a `Result` with a type of the
crate, and the return type freezes at 0.1.0.
Change: each returns `Result` with an error enum that names the cause. `BusAddress::new`, `MouseReport::parse` and `Item::unsigned` each have one cause and
stay.
Door: one-way (D10). Effort: S.

#### P0-8. `human_interface_device::Item` is exhaustive

Verified in source, after the check.
`Item<'a>` is a public struct with public fields that only `items` builds, and it had no
`#[non_exhaustive]`, so a caller could build one or match it without `..`, and a field added later
would break either. The review's D2 ruled that every struct a parser builds is
`#[non_exhaustive]`, and the check's first pass counted this one among them in error.
Change: `#[non_exhaustive]` on `Item`. Door: one-way at publish, settled by D2. Effort: S.

### P1: before the first release

#### P1-6. The standard requests of chapter 9 stop at two

Verified in source.
`request` builds `GET_DESCRIPTOR` and `SET_CONFIGURATION` and names no other request of USB 2.0
Table 9-4. The class modules need three of the missing ones and say so. `mass_storage` leaves
"clearing the halts" of reset recovery to the caller, which is `CLEAR_FEATURE` of an endpoint's
halt. `hub` names a protocol "offered at alternate setting 1", which only `SET_INTERFACE` selects.
`device_state` models `SET_ADDRESS`, and no function built it. Each comparator has them, such as
`embassy-usb-host`'s `clear_halt_in`.
Change: builders for `CLEAR_FEATURE` and `SET_FEATURE` (endpoint halt, remote wakeup),
`GET_STATUS` with a reader of its two bytes, `SET_INTERFACE`, `GET_INTERFACE` and
`GET_CONFIGURATION`. #24 adds `SET_ADDRESS` and the string descriptor.
As built, provisionally: one function for each defined pair of feature and recipient, as OpenBSD's
`usbd_clear_endpoint_stall` and `usbd_get_device_status`, where its `usbd_clear_endpoint_feature`
takes any selector. The status reader refuses reserved bits, which OpenBSD ignores. Nothing builds
`GET_STATUS` of an interface, whose reply USB 2.0 leaves with no defined bit.
Door: two-way; it adds. Effort: M.

#### P1-7. Six error enums print the error they wrap and return no `source`

Verified in source.
`BootKeyboardError`, `BootMouseError`, `HubError`, `MassStorageError`,
`HumanInterfaceDeviceError` and `CommunicationsDeviceError` each hold a `Descriptor(DescriptorError)`
variant. Each formats it with the inner error's own `Display` and leaves `source` at `None`. Rule 3
of decision 0329 has an error that wraps another return it from `source` and leave it out of
`Display`, so a chain printer shows each level once.
Change: `source` returns the `DescriptorError`, and the variant prints its own level, such as "the
configuration was refused". Door: two-way. Effort: S.

#### P1-8. `HubError` serves four entry points that share no variant

Verified in source.
`find_hub` and `HubDescriptor::parse` share no variant with the status parsers, nor either with
`status_changes`, and rule 8 of decision 0329 splits such an enum.
Change: one enum for the match and the descriptor, one for a status reply and one for the bitmap.
Door: one-way at publish (D11). Effort: S.

#### P1-9. `set_control_line_state` takes two bare `bool`s

Verified in source (C-CUSTOM-TYPE).
`communications_device::set_control_line_state(interface, data_terminal_ready, request_to_send)`
reads `set_control_line_state(0, true, false)` at the call site, with nothing to say which line is
which. `embassy-usb-host` 0.1.0 has the same two `bool`s, so no comparator shows a better shape; the
guideline does.
Change: one argument of a small type that names each line.
Door: one-way at publish (D12). Effort: S.

#### P1-10. Each match answers the first interface only

Verified in source.
`find_boot_keyboard`, `find_boot_mouse`, `find_hub`, `find_mass_storage`,
`find_human_interface_device` and `find_abstract_control_model` each return at the first interface
that matches. A keyboard with media keys is two HID interfaces, a wireless receiver is two or
three, and a debug probe is often two serial ports. The caller cannot ask for the second, and
the readers a match needs to walk the configuration itself are private. Linux binds a driver to each interface, and
TinyUSB's `hidh_open` runs once for each.
Change: beside each `find_`, an iterator over every match in the configuration.
Door: two-way; it adds. Effort: M.

#### P1-11. Four refusals drop a device every comparator drives

Verified by running, and in the comparators' source.
Four refusals have no recorded reason and cost a working device:

- `CommandBlockWrapper::check_status` answers `ResidueTooLarge` for a residue above the transfer
  length, and its documentation sends the host to reset recovery. The error drops the status byte,
  so the caller cannot tell a passed command from a failed one. Linux clamps the residue
  (`min(residue, transfer_length)` in `usb_stor_Bulk_transport`) and FreeBSD truncates it
  ("truncating residue" in `umass.c`); each keeps a quirk for devices that miscount.
- `PortStatus::parse` refuses bit 5 (P0-5).
- `main_items` refuses an item of the reserved type and an unknown main or local tag. In
  OpenBSD's `hid.c`, the default arms of `hid_get_item` for each item type and each tag log and
  read on.
- `SerialState::from_notification` refuses a state with a bit above 6 set. Linux reads the bits
  it knows.

Change: the residue error carries the status, or the check clamps as Linux does. Each of the other
three either reads past what it does not know or gains a sentence in the README's BUGS that says
which devices it refuses and why. Door: two-way; loosening a refusal breaks no caller. Effort: S.

#### P1-12. A report descriptor parses, and nothing reads a report

Verified in source.
`ReportField` gives a size and a count, and the caller must add up the bit offset of each field for each report
and kind, extract the bits, and extend the sign. `embassy-usb-host`'s `ReportField` carries
`bit_offset` and has `extract_u32`, `extract_i32` and `extract_bool`; OpenBSD's `hid.c` keeps
each report's bit position by report ID and gives each item its `loc.pos`. `report_size_bits` and
`report_count` are each a `u32` the device chose, with no bound, so the caller's product can
overflow. `hid.c` cuts a count above 2,048 (`MAXLOCCNT`) and reads at most 32 bits of a value.
Change: the bit offset of each field within its report, a checked length in bits, and a function
that reads value `index` of a field from a report's bytes. Door: two-way; it adds. Effort: M.

#### P1-13. A `SERIAL_STATE` split across packets has no reader

Verified in source and by running.
`find_abstract_control_model` accepts a notification endpoint whose packets hold one byte or more,
and `SerialState::from_notification` takes exactly ten bytes. An endpoint of 8 bytes delivers the
notification as 8 and then 2, and the probe got `WrongLength { received_bytes: 8 }` for the first
piece. `boot_mouse` refuses an endpoint too small for its report for this reason; this module
accepts one and gives no way to put the pieces together. Linux's `acm_ctrl_irq` reassembles.
Change: a reassembler the caller feeds each packet, or the match refuses an endpoint under ten
bytes and says so. Door: two-way. Effort: S.

### P2: may follow

- **P2-5.** `EndpointDescriptor` drops bits 12:11 of `wMaxPacketSize`, the additional transactions
  of a high-speed periodic endpoint, and the walk hands back the SuperSpeed endpoint companion and
  the interface association as raw bytes. A host controller driver needs the burst and the
  multiplier to fill an endpoint context. Change: an accessor and two typed readers. Verified in
  source. Two-way. S.
- **P2-6.** `hub::PortFeature` serves `set_port_feature` and `clear_port_feature` alike, so the
  crate builds `SetPortFeature(PORT_ENABLE)` and `ClearPortFeature(PORT_RESET)`, which USB 2.0
  section 11.24.2 does not define. Verified by running. `PortStatus` and `HubStatus` give no raw
  word for a log line. Change: a function for each defined pair, and raw accessors. Two-way while
  the enum stays `#[non_exhaustive]`. S. As built, provisionally: `set_port_power`,
  `set_port_reset`, `set_port_suspend`, `clear_port_power`, `clear_port_enable` and
  `clear_port_suspend`, each a pair the specification defines. OpenBSD's `usbd_set_port_feature`
  takes any selector and leaves the pairing to its caller.
- **P2-7.** `human_interface_device` builds no `GET_REPORT`, `SET_REPORT` or `SET_PROTOCOL` for
  the report protocol, names three of the nine field flags, and finds no interrupt `OUT`
  endpoint. A keyboard's lights need the first two, as `usbh`'s `set_led` shows. Verified in source. Two-way. S.
- **P2-8.** `find_abstract_control_model` needs the union functional descriptor and a data
  interface after the communications interface. Linux falls back to the call management
  descriptor, then to one combined interface, and accepts the two interfaces swapped.
  Change: the fallbacks, or a BUGS line. Verified in Linux's source. Two-way. M.
- **P2-9.** `mass_storage` leaves the order of the stages to the caller, with what a stall means
  at each: the thirteen cases of Bulk-Only Transport 1.0 section 6.7. `enumeration`'s plan shape
  would hold it, and `embassy-usb-host` runs the stages itself. Inferred from the comparator.
  Two-way. L.
- **P2-10.** `DeviceState::bus_address` answers `Option<u8>` beside the `BusAddress` type, and no
  request builder takes either. Verified in source. Two-way. S.

## One-way doors

D8 to D12 are ruled 2026-12-02. #33 and #37 are pull
requests of partsfoundry/universal_serial_bus_host. Each gives the rule in force first, then the prior art.

- D8, the hub's port change enum (P0-5; ruled 2026-12-02, as recommended). `PortChange` is
  `#[non_exhaustive]` and loses `ALL`; each change names its clear selector, 16 to 20.
  `StatusChange`, the bitmap's full definition, stays exhaustive. Prior art: OpenBSD's `usb.h`
  names each selector on its own and gives `UHF_C_PORT_L1` 23, past `PORT_TEST` and
  `PORT_INDICATOR`; the review's D1 ruled the same way for `Speed`.
- D9, how a report field carries its usages (P0-6; ruled 2026-12-02, as recommended).
  `ReportField::usages` yields every usage in item order, each range expanded lazily, from the
  descriptor that `ReportField<'a>` and `MainItem<'a>` borrow. The parser refuses a maximum below
  its minimum, a maximum with no minimum, a minimum with no maximum at the main item, and a range
  across usage pages, each with a named variant. Prior art: OpenBSD's `hid.c` keeps one
  list of 64 ranges in item order and drops an inverted range or one past the list;
  `embassy-usb-host` keeps one range for each field and shares the defect.
- D10, `Option` for several causes (P0-7; ruled 2026-12-02, as recommended, and built in #33). A
  function that refuses for more than one cause answers `Result` with a named error, as rule 1 of
  decision 0329 has it. Prior art: `LineCoding::new` already answers `Result`.
- D11, one `HubError` or three (P1-8; ruled 2026-12-02, as recommended, and built in #37). Three:
  `HubError` takes the match and the descriptor, `StatusReplyError` the status reply and
  `StatusChangeBitmapError` the bitmap, as rule 8 has it. The names are provisional. Prior art:
  `mass_storage` holds its two errors apart. OpenBSD's `uhub.c` reads the descriptor, the bitmap
  and a port's status in separate functions, and refuses neither a short bitmap nor a reserved bit.
- D12, the control lines (P1-9; ruled 2026-12-02, as recommended, and built in #33).
  `ControlLines` stays an exhaustive struct of two named `bool` fields. Section 6.3.12 of PSTN 1.2
  defines bits 0 and 1 and reserves bits 2 to 15, so the field set is closed and the struct cannot
  express a reserved bit; named bits were declined. Prior art: OpenBSD's `umodem.c` ORs `UCDC_LINE_DTR`
  and `UCDC_LINE_RTS` into the request's value; this crate names fields, since the set is closed.

## The open pull request

partsfoundry/universal_serial_bus_host#24 adds `enumeration`, the plan from a reset device to a
parsed device and configuration, with `SET_ADDRESS` and the string descriptor. It merged at
`partsfoundry/universal_serial_bus_host@4281f32bd2eeb592ceedfa5cae32c14de0f97312`, after this
check, which did not review it in depth. Two things it leaves open:

- It declares `enumeration::MAXIMUM_BUS_ADDRESS` and carries `bus_address: u8`, beside
  `device_state::MAXIMUM_BUS_ADDRESS` and the `BusAddress` type. One of each should remain.
- `Progress` is exhaustive. A plan that learns to read a second configuration or a device
  qualifier may want a third answer.

The plan is the shape P2-9 asks of mass storage, and it closes the `SET_ADDRESS` and string parts
of P1-6.

## Checked, with no finding

- `descriptor::Descriptors` and `ConfigurationWalk` build the review's P2-1 as it asked.
- Every new error type has `Display` and `core::error::Error` and follows rule 4 of decision
  0329.
- Every new struct a parser builds is `#[non_exhaustive]`, as the review's D2 ruled, except
  `human_interface_device::Item` (P0-8), and every new fallible function has an `# Errors`
  section.
- The other new enums that stay exhaustive each name every value of a field in a specification
  that no longer changes: `TransferType`, `PowerSwitching`, `CommandStatus`, `Parity` and their
  like.

## BUGS

- The check ran no Kani harness; the count of 24 is from source.
- It ran no benchmark; the new modules parse once for each device.
- It read each comparator, at the version in the table, for the facts a finding cites.
- It did not mark the 54 guideline items again. P1-9 is the one item it found newly unmet.
