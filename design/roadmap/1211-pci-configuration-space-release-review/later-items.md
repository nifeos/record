# P1 and P2: before the first release, and what may follow

An appendix to [the milestone](../1211-pci-configuration-space-release-review.md).

## P1: before the first release

### P1-1. `read_bars` probes with memory decoding left on

Verified in source and in the comparators' source.
`read_bars` writes all ones to each register and never reads the command register. Its doc says a
caller sizes the registers before it enables the function. Firmware hands over functions it
already enabled, such as the disk it booted from, and a register that reads all ones for a moment
decodes at the top of the address space while the function still answers memory accesses. Linux
v6.12's `__pci_read_base` clears the two decode bits first unless the device sets
`mmio_always_on`, and restores them after. OpenBSD's `obsd_pci_mem_find` clears
`PCI_COMMAND_MEM_ENABLE` around the probe. `virtio-drivers`' `bar_info` opens with "Disable address
decoding while sizing the BAR". `pci_types`' `bar` does not.
Change: save the command word, clear its memory and I/O decode bits, probe, and restore it.
Door: two-way. Effort: S.

### P1-2. The capability walk is private

Verified in source.
`capabilities`, the one bounded walk, is private. A caller can find MSI, MSI-X and the virtio
vendor capabilities and nothing else: not the PCI Express capability, power management, or another
vendor's. `virtio-drivers` yields `CapabilityInfo { offset, id, private_header }` for every
entry, and `pci_types` yields a typed `PciCapability`.
Change: a public iterator over every entry, with the same 64-entry bound, yielding the offset, the
identifier and the first dword. It lands with P0-3. Door: two-way (an addition). Effort: S.

### P1-3. No function is `#[must_use]`

Verified in source.
`grep must_use src/lib.rs` finds nothing. `ecam_offset`, `requester_id`, `bridge_buses`,
`read_bars`, `msi_capability`, `msix_capability`, `intx_interrupt_number`,
`memory_window_32_bit` and the two methods of `MsiCapability` return an answer a caller may drop.
Change: the attribute on each that remains. Door: two-way. Effort: S.

### P1-4. `BusDeviceFunction` has no `Display`, `Hash` or `Ord`

Verified in source (C-COMMON-TRAITS).
The type derives `Debug`, `Clone`, `Copy`, `PartialEq` and `Eq`. A caller that logs a function
writes the `bus:device.function` form by hand, and one that keys a map by function cannot.
`virtio-drivers`' `DeviceFunction` derives `Ord` and `Hash` and prints as `00:01.0`, and
`pci_types`' `PciAddress` prints the same with its segment.
Change: the three traits, with `Display` in that form. Door: two-way. Effort: S.

### P1-5. `walk` starts at bus 0 of one segment, and the README does not say so

Verified in source.
The bus queue starts with bus 0 alone and follows bridges from it. A machine whose firmware
describes a second host bridge, with its own root bus or its own ECAM window, has functions the
walk never reaches. The README's BUGS section lists three limits and not this one.
Change: say so in BUGS. P0-3's `walk` takes the root bus in its signature, so that half is a P0
change. Door: two-way. Effort: S.

### P1-6. The package ships the repository's own files

Verified by a run.
The manifest has no `include` list. `cargo package --list` names 28 files, among them
`CODEOWNERS`, `CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `rustfmt.toml` and two
files of `docs/`. The manifest has no `documentation` key.
Change: an `include` list and the key. Door: two-way. Effort: S.

### P1-7. Seven public functions have no example

Verified in source (C-EXAMPLE).
`enumerate` and `intx_interrupt_number` have one each. `bridge_buses`, `walk`, `read_bars`,
`virtual_io_capabilities`, `msi_capability`, `msix_capability` and `memory_window_32_bit` have
none, and no example sizes a register or follows a bridge.
Change: an example on each that remains, over the fake of P2-3. Door: two-way. Effort: S.

## P2: may follow

### P2-1. No extended capability list

Verified in source.
The walk masks its pointer to eight bits, so it stays in the first 256 bytes. The extended list
that starts at `0x100` holds single-root I/O virtualization and advanced error reporting. `pcics`
decodes it. Change: a second bounded iterator. Door: two-way (an addition). Effort: M.
Built in partsfoundry/pci_configuration_space#19, by the maintainer's provisional ruling of
2026-12-09 (UTC): `extended_capability_entries` walks the list as OpenBSD's
`pci_get_ext_capability` does, with a bound of 480 entries that OpenBSD's lacks.

### P2-2. No function enables MSI or MSI-X

Verified in source and in the comparators' source.
The crate locates the two capabilities and exports the enable and mask bits as constants, and the
caller composes the write. `pci_types` has `set_enabled`, `set_function_mask` and
`set_message_info`. Change: none before the first release; with P0-2's trait, methods that write
the control word. Door: two-way (an addition). Effort: S.
Built in #9, #16 and #21, by the maintainer's provisional ruling of 2026-12-09 (UTC). Each
capability reads and writes its Message Control word, and `MsiCapability` names its upper address
register, as FreeBSD's and OpenBSD's `pcireg.h` do. Helpers that set the enable and mask bits, the
multiple-message fields and per-vector masking wait past 0.1.0 as additions: the control word and
the exported bits already set enable and mask.

### P2-3. The fake configuration space is private

Verified in source.
`FakeCfg` lives in `src/tests.rs`, and the fuzz target has another. A caller that tests its own
enumeration writes a third. Block 1142's D5 ruled the feature name `simulator` for a partsfoundry
driver that exports its test double. Change: once P0-2 lands, the fake behind that feature.
Door: two-way (an addition). Effort: S.
Built in #19, by the maintainer's provisional ruling of 2026-12-09 (UTC):
`SimulatedConfigurationSpace` behind the `simulator` feature, off by default, linking `std`.

### P2-4. No bus-number assignment pass

Verified in source.
`walk` enters a bridge only when its secondary bus number is above its own bus, so a window whose
firmware left the bridges unconfigured yields the bridge and nothing behind it. The crate assigns
no bus number; the README's [Before a walk: the bus numbers are the platform's](https://github.com/partsfoundry/pci_configuration_space/blob/main/README.md#before-a-walk-the-bus-numbers-are-the-platforms)
section says so and shows a caller assigning the numbers itself. A bounded assignment pass inside
the crate would let it stand on a bare window, and it is a new class of access: a write pass, with
the proofs grown around it and an example beside them.
`SimulatedConfigurationSpace::add_bridge` takes the three bus numbers and they are writable, so the
simulator can exercise the pass, but no run can show that the writes agree with a chip.
Change: a bounded assignment pass, roughly 200 to 300 lines with the proofs and an example.
Door: two-way (an addition). Effort: M.
Reopens on a machine whose firmware leaves bridges unconfigured, or on a consumer with a bare ECAM
window. Ruled on partsfoundry/pci_configuration_space#33 on 2026-12-16 (UTC), which split the work:
the README section is partsfoundry/pci_configuration_space#37, and the assignment pass is this item.
