# VT-d interrupt remapping

*Name: provisional, minted 2026-11-11 (UTC) by milestone/1068-vtd-interrupt-remapping.*

An appendix to [notes/iommu.md](../iommu.md), which links it from its VT-d section. The driver is
`kernel/src/arch/x86_64/iommu.rs`. Its limits stay in that note's BUGS. AMD-Vi's remapping, a table
per device rather than one entry per grant, is in [notes/amd-vi.md](../amd-vi.md#interrupt-remapping).

## Why DMA remapping is not enough

An MSI is a memory write to the interrupt address window, so DMA remapping does not confine it. A
component that writes a device's MSI-X table could aim it at any vector.

## Turning it on

Remapping needs the unit's `ECAP.IR` and the DMAR's `INTR_REMAP` both; Linux needs the flag too.
Then `initialize` installs an all-absent table of 256 entries and invalidates the interrupt entry
cache. It clears `GCMD.CFI`, which blocks compatibility-format messages, and sets `GCMD.IRE`.

The interrupt entry cache has no register-based invalidation. Section 6.5.2 forbids register-based
invalidation once the queue is on. So every unit with `ECAP.QI` invalidates through its queue.

## One entry per grant

`alloc_msi_vector(requester_id)` writes one entry per grant: the vector, this core, and the
requester id. The entry sets `SVT` = 01 and `SQ` = 00, so all sixteen bits must match. The device
gets a remappable-format message that names the entry and no vector (`remap_message`). The bus
server can choose only which entry to name.

The unit refuses two forgeries. A forger that copies another device's message faults with reason
0x26: the entry's requester id is not the forger's. A compatibility-format message faults with
reason 0x25.

## The IO APIC

With `CFI` clear, the IO APIC's own messages need entries too. Each line keeps one for good. It
names the requester id from the DMAR's IO APIC scope. `route_gsi` writes the line in remappable
format (`remap_io_apic_line`). Where no DMAR scope names the IO APIC, remapping stays off, as in
Linux. Rewriting an unchanged entry writes nothing. A moved line changes only the low half.

## What checks it

Two Kani harnesses hold the encodings. The test
`a_message_forged_from_another_devices_grant_is_refused` is step 5 of milestone 1068 (the kernel
turns interrupt remapping on where an IOMMU offers it). It skips on the AMD-Vi leg, where
`amd_vi`'s test of the same name runs instead.

QEMU 11.1.2's `vtd_interrupt_remap_msi` forwards a message without the format bit whatever `CFI`
says. So the test asserts the compatibility half only on bare metal, where `CPUID.1:ECX[31]` is
clear. Under a hypervisor it prints a line instead.

## A message borne by DMA

A driver holding a direct grant names its own buffers, so it can aim the device's DMA at the
message window. That write is an interrupt request, not DMA: translation never sees it, and only
the remapping entry's requester-id check stands between it and every vector an entry carries. The
test `a_direct_driver_that_aims_its_device_at_the_message_window_raises_no_unowned_vector` sweeps
every handle the table holds, and four past it, from a virtio disk's reads. It first runs the same
reads aimed back into the DMA region, and skips if any vector rises then. On VT-d the sweep names
each of the disk's own entries once, so its own vectors must take as many messages as the disk
holds entries. The test counts only device vectors: a message that landed on a vector the kernel
keeps for itself, or arrived as an NMI, SMI or INIT, would not show.

QEMU 11.1.2 does not model the check for such a write. `vtd_mem_ir_write` takes the write's
unspecified attributes as no source id, so `vtd_irte_get` skips the `SVT` check and the write
reaches every present entry, another device's and an IO APIC line's alike. Absent entries and
handles past the table still fault. AMD-Vi's `amdvi_mem_ir_write` takes the write as the IO
APIC's, so it looks the data word up in the IO APIC's table and never in the disk's: a message
arrives only when a sector's last bytes name an IO APIC line.

So under QEMU the test skips: on VT-d after printing each vector the disk does not own that took a
message, and its owner; on AMD-Vi as unproven, since no message reached the disk's own vectors.
No run has watched the assertion that no other vector rises fail; runs have watched only the VT-d
control fail. It needs bare metal and a DMA device other than virtio.
