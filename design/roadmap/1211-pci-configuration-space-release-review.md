---
status: PARTIAL
raised: 2026-12-01
milestone_dependencies: 1105, 1129
decision_dependencies: 18, 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1211. `pci_configuration_space`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/pci_configuration_space` at commit `911ec372`, untagged
version 0.1.0, under milestone 1129 (the combine review), whose
[block](1129-crate-interfaces-best-in-class.md) sets its form. The baseline is milestone 1105
(what an outside maintainer would fix), [its block](1105-pci-outside-review.md) and the cleared
package
[`notes/crate-reviews/pci-configuration-space.md`](../../notes/crate-reviews/pci-configuration-space.md).
The package name, the pure-logic split that leaves every volatile access to the caller, and the
bounded walks stay closed. Three earlier choices meet comparator evidence and stand below as
doors. D2 reopens the closures over `(BusDeviceFunction, offset)` that §18 (the PCIe transport)
chose. D6 reopens 1105's choice to mask a wide device number. D8 and D12 reopen names the
architect ratified as built on 2026-11-20 (UTC).

Reuse: the prior-art table weighs each configuration-space crate a kernel's author could take.

## Finding status

- P0-1, configuration offsets are `u64`: Done, partsfoundry/pci_configuration_space#9.
- P0-2, access is two closures, not one trait: Done, #9.
- P0-3, sequences come back through callbacks, not iterators: Done,
  partsfoundry/pci_configuration_space#10.
- P0-4, `read_bars` reports a refusal through a callback and folds five causes into `None`: Done,
  #9 and #10.
- P0-5, eight public structs are exhaustive: Done, #9.
- P0-6, `BusDeviceFunction` holds values that name no function: Done, #9.
- P0-7, byte registers share a type with dword offsets, and only a dword read exists: Done, #9 and
  #16.
- P0-8, `intx_interrupt_number` hard-codes one board's mapping and computes pin 0 as pin A: Done, #9
  and #16.
- P0-9, `memory_window_32_bit` parses a device tree and returns a bare pair: Done, #9.
- P0-10, virtio identities sit at the crate root: Done, #9, #14,
  non_volatile_memory_express#58, extensible_host_controller_interface#45.
- P0-11, `MsiTarget` is a struct no function uses: Done, #9.
- P0-12, three ratified names read as something else: Done, #10.
- P0-13, a base address register index out of range passes through: Done, #9.
- P1-1, `read_bars` probes with memory decoding left on: Done, #14.
- P1-2, the capability walk is private: Done, #14.
- P1-3, no function is `#[must_use]`: Done, #14.
- P1-4, `BusDeviceFunction` has no `Display`, `Hash` or `Ord`: Done, #14.
- P1-5, `walk` starts at bus 0 of one segment, and the README does not say so: Done, #10.
- P1-6, the package ships the repository's own files: Done, #14.
- P1-7, seven public functions have no example: Done, #14.
- P2-1, no extended capability list: Done, partsfoundry/pci_configuration_space#19. The
  maintainer's provisional ruling of 2026-12-09 (UTC), a two-way door since it is an addition:
  `extended_capability_entries` yields every entry from `0x100`, the walk of OpenBSD's
  `pci_get_ext_capability` with a bound of 480 entries that OpenBSD's lacks.
- P2-2, no function enables MSI or MSI-X: Done, #9, #16 and
  partsfoundry/pci_configuration_space#21. Each capability reads and writes its Message Control
  word over the access trait, and `MsiCapability` names its upper address register, as FreeBSD's
  and OpenBSD's `pcireg.h` do. The maintainer's provisional ruling of 2026-12-09 (UTC), a two-way
  door since each is an addition: helpers that set the enable and mask bits, the multiple-message
  fields and per-vector masking wait past 0.1.0. The control word and the exported bits already
  set enable and mask, and the other registers are names a later release can add.
- P2-3, the fake configuration space is private: Done, #19. The maintainer's provisional ruling
  of 2026-12-09 (UTC), a two-way door since the feature is off by default:
  `SimulatedConfigurationSpace` behind the `simulator` feature that 1142's D5 named, linking `std`.

## Open decisions

None. [The door list](#one-way-doors) gives each door's status.

## Goal

A stranger who writes a kernel picks this crate over `pci_types`: its walks end on any device, a
model checker proves it, and it carries no `unsafe`. Its access is one trait a test implements on
an array, its sequences are iterators, and its types can grow without a breaking release.

## What the review read and ran

What the review read, the commands with their results, and the source of each comparator claim
are in [the appendix](1211-pci-configuration-space-release-review/what-was-checked.md). The 54
guideline verdicts are in
[their table](1211-pci-configuration-space-release-review/api-guidelines.md).

## Prior art

Measured from the crates.io API on 2026-12-01 (UTC). A stranger wants to find a machine's
functions, size their base address registers and read their capabilities without an allocator.
The leading comparator draws over 10,000 downloads in 90 days. The review still read OpenBSD and
Linux, for what a production kernel does around the probe.

| crate or system | role | version read | total | 90 days | reverse dependencies | version read released |
|---|---|---|---|---|---|---|
| `pci_types` | ranked 1: headers and capabilities over an access trait | 0.10.1 | 442,151 | 133,484 | 11 | 2026-02-03 |
| `virtio-drivers` | ranked 2: its `transport::pci::bus` module; the figures are the whole crate's | 0.13.0 | 450,485 | 103,468 | 91 | 2026-03-03 |
| `pcics` | ranked 3: decodes a captured configuration space | 0.3.2 | 53,452 | 11,956 | 1 | 2024-05-07 |
| `pci-driver` | measured, not ranked: user-space drivers on Linux | 0.1.4 | 46,138 | 1,897 | 2 | 2023-08-02 |
| `tinypci` | measured, not read | 0.1.0 | 2,076 | 8 | 0 | 2020-02-20 |
| `pci` | measured: holds the short name | 0.0.1 | 3,476 | 158 | 0 | 2015-12-28 |
| `pci-info` | neighbor: lists devices through a host operating system | 0.4.0 | 166,540 | 77,285 | 4 | 2026-07-26 |
| `pci-ids` | neighbor: the identifier database | 0.2.6 | 1,079,065 | 125,870 | 11 | 2025-10-03 |
| OpenBSD `sys/dev/pci/pci_map.c`, `pci.c` | outside Rust | revisions 1.33, 1.132 | | | | |
| Linux `drivers/pci/probe.c`, `pci.c`, `irq.c` (read for behavior only) | outside Rust | v6.12 | | | | |

### What `pci_configuration_space` does better

- Than `pci_types`: every walk ends. Its `CapabilityIterator` follows the next pointer in a
  `loop` with no bound, so a list that points at itself never ends. It has no bus walk; the caller
  writes one. Its access methods are `unsafe fn`, and it depends on `bit_field` and `bitflags`.
- Than `virtio-drivers`: the same bound on the capability list, a walk that follows bridges, and
  no `unsafe fn` in the access. `enumerate_bus` scans one bus and reads all 256 functions, 749 to
  807 ns where `walk` takes 244 to 340 ns.
- Than both: a base address register whose writable bits have a hole, or whose end overflows, is
  refused and not sized.
- Than `pcics`: it reads a live function through accessors, where `pcics` decodes bytes captured
  beforehand and sizes nothing.
- Than Linux and OpenBSD: ten model-checked proofs, each with a patch that makes it fail.

## The items

Effort is S (half a day), M (a day or two) or L (longer). The thirteen P0 items change a signature,
a type or a path that the first published version would fix in place.

### P0: the 0.1.0 interface

#### P0-1. Configuration offsets are `u64`

Verified in source.
The nine `_REGISTER` constants, the offset the closures take, `capability_offset` in two structs,
the two methods of `MsiCapability` and `ecam_offset() -> u64` are `u64`. A configuration offset is
12 bits, and an ECAM offset 28. `pci_types` takes `u16` and `virtio-drivers` `u8`.
Change: `u32` for each, `ecam_offset` among them. Door: one-way (D1). Effort: S.

#### P0-2. Access is two closures, not one trait

Verified in source.
Every function takes `read32: &mut dyn FnMut(BusDeviceFunction, u64) -> u32`, and `read_bars`
also takes `write32` and `refused`, each a separate `&mut dyn FnMut`. The two accessors reach one
device, and two closures cannot both borrow it mutably. The crate's own tests wrap their fake in
a `RefCell` in three places, and so does its fuzz target. `pci_types` has one trait,
`ConfigRegionAccess`, with `read` and `write`. `virtio-drivers` has `ConfigurationAccess` with
`read_word` and `write_word`. §18 chose closures so that the logic tests on a host against a fake.
A trait keeps that: a test implements it on its array.
Change: one access trait of the crate, with a provisional name, taken as a generic. Door: one-way
(D2). Effort: M.

#### P0-3. Sequences come back through callbacks, not iterators

Verified in source.
`walk`, `enumerate` and `virtual_io_capabilities` each call `f: &mut dyn FnMut(..)` once per
item. A caller cannot stop early, so a boot path that wants one controller scans every bus, and
no standard adapter applies. `enumerate` hands its callback `(BusDeviceFunction, u16, u16)`, a
vendor and a device a caller can swap. `virtio-drivers` returns `BusDeviceIterator` and
`CapabilityIterator`, and `pci_types` returns `CapabilityIterator`.
Change: `walk(access, root_bus)` returns an iterator that holds the access, and `enumerate` goes.
The root bus is P1-5's, and `virtual_io_capabilities` leaves with D10. Door: one-way (D3). Effort: M.

#### P0-4. `read_bars` reports a refusal through a callback and folds five causes into `None`

Verified in source.
`read_bars` returns `[Option<Bar>; 6]`. `None` stands for the upper half of a 64-bit register, an
I/O register, an unimplemented one, a slot past the header's last and a refused one. A refusal
reaches the caller through the `refused` closure as a `BarRefusal`, which is exhaustive and
implements neither `Display` nor `core::error::Error`. `Bar` drops the prefetchable bit. Rules 1,
2, 4 and 10 of §329 (one error convention for the library crates) cover each point.
`virtio-drivers`' `bars` returns `Result<[Option<BarInfo>; 6], PciError>`, and both comparators
report an I/O register and the prefetchable bit.
Change: each slot answers a `Result` whose error is `BarError`, by §329, and `Bar` tells memory
from I/O and carries the prefetchable bit. Door: one-way (D4). Effort: M.

#### P0-5. Eight public structs are exhaustive

Verified in source.
`Function`, `Bar`, `BridgeBuses`, `VirtualIoCapability`, `MsixCapability`, `MsiCapability`,
`MsiTarget` and `BusDeviceFunction` have public fields and no `#[non_exhaustive]`. The crate
builds six of them and a caller only reads them. Growth is in sight: the prefetchable bit of P0-4,
a function's revision and subsystem identifiers, and the message count and mask of an MSI
capability, which `pci_types` has.
Change: private fields with accessor methods on the six the crate builds, as 1210's D3 does for
`static_elf`. Door: one-way (D5). Effort: S.

#### P0-6. `BusDeviceFunction` holds values that name no function

Verified in source.
The three fields are public `u8`s. `ecam_offset` and `requester_id` mask a wide device or
function number, so `{ device: 33 }` addresses device 1 and compares unequal to it. The type has
no place for a segment group, which `pci_types`' `PciAddress::new` takes first. `requester_id`
returns a `u32` that its own doc says always fits 16 bits. `PciAddress` keeps one private `u32`.
Change: private fields, a constructor that returns a `Result` with a variant for a device above 31
and one for a function above 7, three accessors, and `requester_id` as `u16`. Door: one-way (D6). Effort: S.

#### P0-7. Byte registers share a type with dword offsets, and only a dword read exists

Verified in source.
`HEADER_TYPE_REGISTER` (`0x0e`) and `INTERRUPT_PIN_REGISTER` (`0x3d`) are byte offsets, and
`MESSAGE_CONTROL_REGISTER` (`0x02`) a word offset, beside six dword offsets of the same type. `read32(function, INTERRUPT_PIN_REGISTER)` compiles and is an
unaligned read. The crate writes `HEADER_TYPE_REGISTER & !3` and a shift three times, and no
function returns the interrupt pin that `intx_interrupt_number` takes. `pci_types` has
`header_type`, `id`, `revision_and_class`, `command`, `update_command` and `interrupt`.
Change: each register is a `Register<T>` that carries its width, and the named functions stay.
Door: one-way (D7). Effort: S.

#### P0-8. `intx_interrupt_number` hard-codes one board's mapping and computes pin 0 as pin A

Verified in source.
The function returns `base + (device + pin - 1) % 4`. The base is the caller's argument, and the
mapping from device and pin to an input is what its doc calls the swizzle of QEMU's `virt` boards. A pin of 0, the register's "no interrupt", is computed as pin A, and a pin above 4
wraps. Rule 1 of §329 makes what the input decides a refusal. Linux's
`pci_swizzle_interrupt_pin` (`drivers/pci/irq.c`) maps a pin to a pin, so a caller composes it
through each bridge, and leaves the interrupt number to the host bridge's map. 1105's item on
the bridge route waits on that composition.
Change: a pin type of four values, read as `None` for 0, a swizzle from pin to pin and a route
helper. Door: one-way (D8). Effort: S.

#### P0-9. `memory_window_32_bit` parses a device tree and returns a bare pair

Verified in source.
The function reads a host bridge's `ranges` property, assumes cells of 3, 2 and 2, and returns
`Option<(u64, u64)>`. `None` means "no entry qualifies" and "the bytes are malformed" alike, which
rule 1 of §329 refuses. It reads no configuration space. None of the three ranked crates parses
`ranges`.
Change: the function leaves the 0.1.0 interface. Door: one-way (D9). Effort: S.

#### P0-10. Virtio identities sit at the crate root

Verified in source.
Of the 41 public constants, 19 begin `VIRTUAL_IO_`, five of them device types that the virtio
specification defines for every transport. Two class codes, for the two controllers one consumer drives,
stand beside them. `virtio-drivers` keeps these in its own transport, and `pci_types` derives a
`DeviceType` from a table of class codes. A published constant cannot leave.
Change: every virtio item leaves for the virtio drivers, and the two class codes leave for the
crates that drive those controllers. Door: one-way (D10). Effort: S.

#### P0-11. `MsiTarget` is a struct no function uses

Verified in source.
Its own doc says no function of the crate takes or returns one. It has two public fields and
cannot grow. Change: take it out of the published interface. Door: one-way (D11). Effort: S.

#### P0-12. Three ratified names read as something else

Verified in source.
`Function::device` is a device identifier, and `BusDeviceFunction::device` is a device number,
so `function.device` and `function.bus_device_function.device` differ in kind. `Function::vendor`
is the vendor identifier. `MsiCapability::data` returns the offset of the data register, not
data. `virtio-drivers` writes `vendor_id` and `device_id`, and `pci_types` `VendorId` and
`DeviceId`. The naming rules keep `id` whole and end a register offset in `_REGISTER`.
Change: `vendor_id`, `device_id` and `message_data_register`. Door: one-way (D12). Effort: S.

#### P0-13. A base address register index out of range passes through

Verified in source.
A function has six base address registers. `MsixCapability::table_bar` and
`pending_bit_array_bar` keep three bits, so `table_bar: 7` passes, and
`VirtualIoCapability::bar` keeps the whole byte, so `bar: 200` passes. Rule 1 of §329 makes what
the input decides a refusal. Change: the decode refuses an index above 5, with its own cause, and
the virtio decode's check goes with it under D10. Door: settled by §329. Effort: S.

### P1 and P2

The seven P1 items and the three P2 items are in
[the appendix](1211-pci-configuration-space-release-review/later-items.md). P1-1 changes behavior:
`read_bars` probes with memory decoding left on.

### Measured performance

Each crate reads one fake bus 0 of four endpoints, on a Linux x86_64 host. Each range covers
three runs of the program, and the appendix gives the loop.

| task | `pci_configuration_space` | `pci_types` | `virtio-drivers` |
|---|---|---|---|
| list the functions of bus 0 | 244 to 340 ns | 321 to 383 ns, the loop written by the caller | 749 to 807 ns |
| find MSI-X, the third of three capabilities | 33 to 43 ns | 54 to 55 ns | 15 to 23 ns, the identifier alone |

Inferred: the `dyn` closures cost nothing a caller can measure, so P0-2 rests on borrowing and
types, not on speed. On a device each access is a memory-mapped read or a trap to a hypervisor.

## One-way doors

- D1, the offset width (P0-1). Ruled 2026-12-01 (UTC): `u32` for every register offset in
  partsfoundry, which covers `ecam_offset`.
- D2, the access (P0-2). Ruled by the same ruling: each crate keeps its own register trait at
  0.1.0, so one trait replaces §18's closures.
- D3, sequences (P0-3). Ruled 2026-12-02 (UTC): option A, iterators, and `enumerate` goes.
  `walk` keeps its ceiling. OpenBSD's `pci_enumerate_bus` stops through a callback's return value;
  Rust has iterators, so the caller stops by not asking for more.
- D4, a refused register (P0-4). The `Result` for each slot and its error `BarError` are ruled by
  §329. Container ruled 2026-12-02 (UTC): option A, `read_bar` for one slot and `read_bars` over
  the header's slots. `BarSlot` names the two absences, an upper half and an unimplemented slot.
- D5, the decoded structs (P0-5). Ruled 2026-12-07 (UTC): private fields with accessor methods, as
  1210's D3, confirming the provisional choice.
- D6, `BusDeviceFunction` (P0-6). Ruled 2026-12-07 (UTC): private fields and a constructor that
  returns a `Result`, confirming the provisional choice. It leaves room for a segment group.
- D7, the byte registers (P0-7). Ruled 2026-12-07 (UTC): option D. A generic `Register<T>` checks
  its offset against its width, narrow registers get typed constants, and the named functions stay.
- D8, the interrupt swizzle (P0-8). Rule 1 of §329 rules the refusal of pin 0. Ruled 2026-12-07
  (UTC): option B. The crate has `InterruptPin`, the swizzle and a whole-route helper,
  `route_to_host_bridge`; the board's map to an interrupt number stays outside it, and
  `intx_interrupt_number` leaves.
- D9, the `ranges` parser (P0-9). Ruled 2026-12-07 (UTC): option B. `memory_window_32_bit` leaves; `device_tree_blob`
  decodes `ranges` (built as `PciRange`, #20 to #22).
- D10, the virtio items (P0-10). Ruled 2026-12-07 (UTC): option B, no `virtual_io` module, and
  P0-10's change, confirming the provisional choice. The two class codes go to `non_volatile_memory_express`
  and `extensible_host_controller_interface`.
- D11, `MsiTarget` (P0-11). Ruled 2026-12-08 (UTC): option A, it stays removed, as built.
- D12, three names (P0-12). Ruled 2026-12-02 (UTC): `vendor_id`, `device_id` and
  `message_data_register`.

The names these changes add are provisional, for a names round. They are the access trait (D2),
`BarError` and its variants (D4), the accessors (D5), the constructor and its error (D6), the functions of
D7, the pin type and the swizzle (D8), and the refusal of P0-13. D3 and D4 add `Walk`, `Bars`,
`BarSlot`, `read_bar` and `SlotOutOfRange`. The P2 additions add `extended_capability_entries`,
`ExtendedCapabilityEntries`, `ExtendedCapabilityEntry`, `SimulatedConfigurationSpace` and its
methods, and `message_address_high`.

## Evidence for the shared decisions

[The appendix](1211-pci-configuration-space-release-review/shared-decisions.md) gives this crate's evidence for each
shared decision.

## Follow-on

- **Outstanding.** The names round.

## Done when

The `pci_configuration_space` review is done once its P0 and P1 items read Done or Will not fix,
D1 to D12 have rulings, the names round has ratified this block's new names, and
`script/review-status` lists BUILT.

## BUGS

- The benchmark runs against memory. It measures the decode and the dispatch, not a device.
- `virtio-drivers`' figures count a whole driver crate, so they overstate the use of its PCI
  module.
- The review read `pcics` and `pci-driver` for their shape alone, and did not read `tinypci`.
- The review did not read the two files of `docs/`, by the lane's rule.

## Index row

The release review of `pci_configuration_space` against eight crates, Linux and OpenBSD. Thirteen
interface changes come before the first published version: one access trait, iterators,
a `Result` for each base address register, and structs that can grow. Its bus walk takes 244 to
340 ns on a fake bus against 321 to 383 ns for `pci_types`, and every door has a ruling.
