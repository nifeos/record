# The riscv64 IOMMU driver

*Name: provisional, minted 2026-10-23 (UTC) by the riscv64 lane of milestone 929 (comments across
first-party Rust meet nife's convention).*

An appendix to [notes/riscv-port.md](../riscv-port.md). It carries the design behind
`kernel/src/arch/riscv64/iommu.rs`. The portable seam, the domain builder and the confinement test
are [notes/iommu.md](../iommu.md).

## The shape

The ratified RISC-V IOMMU (v1.0.1) is the architectural twin of aarch64's SMMUv3, and the rhyme is
the point of building both. A device directory table takes the place of a stream table, keyed by
the PCIe requester id (the specification's `device_id`). A device context takes the place of an STE
and CD: its first-stage `iosatp` is the IOMMU's copy of `satp`, naming an Sv39 root the seam built.
A command queue carries invalidations, and a fault queue records blocked transactions.

On QEMU's `virt` the IOMMU is itself a PCI function, `riscv-iommu-pci` (1b36:0014). Its registers
live in BAR 0, which the kernel places like any other BAR, since the kernel is the firmware here
([notes/pcie.md](../pcie.md)). The seam does that PCI work and hands the driver its register base.

`init` refuses a unit without Sv39 first-stage support. It polls both queues rather than taking
their interrupts. The directory is two-level (`ddtp` mode `2LVL`): a root frame of 512 non-leaf
entries, each naming one leaf frame of contexts. With `MSI_FLAT` the extended 64-byte context fills
a leaf with 64, so the directory holds requester ids 0 to 32767, buses 0 to 127; `attach` refuses a
higher one with an error. Installing the root arms translation, and from that write an unattached
device is blocked with `DDT_ENTRY_INVALID`, at the root or at its context, rather than reaching
memory. Before
`init` the reset `ddtp` mode is `Off`, which blocks every transaction, so the pre-init window fails
closed by architecture; the SMMU needs an explicit `GBPA.ABORT` for the same posture.

Sv39 single-stage translation requires `U` on every leaf, because a device does not request
supervisor privilege. That is why the seam builds domains with user-data flags (`page_tables::domain`).

`attach` allocates a device's leaf the first time its range attaches, publishes the zeroed leaf and
only then writes the root entry naming it. It writes the context's address and tag words first and
the valid bit last, with a barrier between, so the IOMMU never sees a valid entry with a stale
root. Where the unit walks Sv39x4, `iohgatp` names the shared second stage and the device's own
GSCID (below); elsewhere it stays Bare. Then `IODIR.INVAL_DDT` with DV set drops that one device's
cached context and the non-leaf entries that locate it. With a second stage, `IOTINVAL.VMA` and
`IOTINVAL.GVMA`, each with GV set and the device's GSCID, drop exactly its first-stage,
second-stage and MSI entries; without one, `IOTINVAL.VMA` with no address and no PSCID drops every
translation. `IOFENCE.C` orders them before any later transaction. A command is published with a barrier before the tail write, and the driver polls the
head, which is the architectural contract; QEMU happens to process the queue on the tail write.

`scope_of` answers "the whole bus" whenever the unit is up, because the device tree's `iommu-map` is
an identity over it, so there is no second unit for a device to belong to. VT-d is where that stops
being true (`arch::x86_64::iommu::scope_of`). The RISC-V IOMMU has no firmware table of reserved
DMA regions like VT-d's RMRRs.

## MSI confinement

The IOMMU consults an MSI page table only after a second stage: the specification associates its
translations with a GSCID and caches them under GSCID and guest physical address ("Identifiers used
to tag IOATC entries": "MSI page table | `GSCID`, `GPA` | `IOTINVAL.GVMA`"), and its `msiptp` note
says the same. So where the unit offers Sv39x4 (`CAPS` bit 17), the flat MSI page table
(`MSI_FLAT`, bit 22) and MRIF mode (`MSI_MRIF`, bit 23), and the machine has the AIA's interrupt
files, the kernel remaps messages:

- **One second stage for the machine.** An identity Sv39x4 table of 2048 leaves of 1 GiB each,
  covering the 41 bits Sv39x4 takes in, built once in a 16 KiB-aligned root. It changes no
  address; each device's own first stage still says what it may reach. It exists so a context may
  name an MSI page table.
- **A GSCID for each device.** The requester id, so no two devices on one unit share a tag, and an
  invalidation after one device's table changes names that device and no other.
- **An MSI page table for each device**, one frame of 256 16-byte entries, the route table's bound.
  `msi_addr_pattern` names the MSI window (256 pages, placed where no RAM, PCI window or interrupt
  file is, which `initialize` checks) and `msi_addr_mask` its low eight page bits. Every domain
  maps the window through its first stage, so a message passes the first stage and then meets the
  table. Page `i` of the window is identity `i`.
- **Entries in MRIF mode** (provisional). A basic-translate entry forwards the data the device
  wrote, so a device that writes another device's identity to its own page would raise it. An MRIF
  entry sets a bit in a memory-resident interrupt file and then sends its own notice, the granted
  identity, to the hart's supervisor file. The device's data never becomes the identity. One MRIF
  frame with every identity enabled serves every entry, since the IOMMU delivers only the notice.

A grant writes the entry's notice half, then its valid half, then sends `IOTINVAL.GVMA` for that
page under the device's GSCID and `IOFENCE.C`. Handing an identity to a new requester revokes the
last holder's entry, so a function that ignores its silenced MSI-X table still cannot raise it: a
write to a page whose entry is not valid faults with cause 262.

Where the unit lacks any of the three capabilities, or the machine has no AIA, `msiptp` stays
`Off`, the kernel builds no second stage, and an MSI is an ordinary write through the device's domain, which
maps the interrupt files. The extended context format stays whenever the unit offers `MSI_FLAT`;
the machine description reports the capability bit apart from the context size it implies.

MSI confinement lives in a different place on each architecture. On x86_64 it is a separate IOMMU
feature (`ECAP.IR`), because VT-d intercepts writes to the MSI address range, so DMA remapping alone
does not cover them. On aarch64 it is a separate device, the GICv3 ITS. Here it is a table the
device context already names ([milestone 317
(the interrupt-remapping flags)](../../design/roadmap/0317-interrupt-remapping-flags/riscv64.md)).

`a_confined_function_raises_only_its_own_identity` is step 5 of milestone 1068 (the kernel turns
interrupt remapping on where an IOMMU offers it) on this architecture, on the `NIFE_AIA=1` leg.
The PCI disk, aimed at this hart, writes another requester's identity as
data to its own window page and raises only its own; it then writes to that requester's page,
raises nothing, and faults with cause 262.

## What the proofs cover

The Kani harnesses run on an aarch64 host, never on riscv64, through a proof-only module in
`arch/mod.rs` that exists under `cfg(all(kani, target_arch = "aarch64"))`. Inside it `crate::arch`
is aarch64's, so nothing that calls through `crate::arch` is proved. No harness does:
`device_context`, `directory_limit`, `directory_position`, `non_leaf_entry`, `iodir_inval_ddt`,
`msi_entry`, `second_stage_leaf` and `iotinval_gscid` are word arithmetic.
`script/lint` fails if this file gains an unrecorded `crate::arch` reference, since then a harness
could prove aarch64's code while reading as riscv64's
([notes/kernel-proofs.md](../kernel-proofs.md), stub-list item 8).

The register offsets and bit constants are not proved and cannot be. The harnesses read fields
back at the positions the specification (v1.0.1, chapter 3) gives them, so a misreading makes the
code and the proof wrong together, and the boot-time confinement test stays necessary.

The SMMU splits a 64-bit address across two 32-bit words shared with control bits. This context is
written in whole 64-bit stores, so that hazard does not exist here. The harnesses ask the same two
questions in this format's shape instead.

- Does the context name exactly the domain the seam built? `iosatp.MODE` is Sv39 for every root,
  with no assumption, because MODE 0 is Bare: translation switched off rather than pointed wrong.
  The PPN, reserved bits, PSCID and remaining words are exact for a page-frame root below 2^56.
- Can one requester id's entry, or its invalidation, land on another's? The stride depends on a
  capability read at run time, so the bound must agree with it in both formats, and both are taken
  symbolically, over every `u32`. A refused id is a `None` and never a panic.
- Does the root name exactly the leaf the kernel allocated? A lost PPN bit walks another frame, and
  a set reserved bit makes the IOMMU refuse the leaf as misconfigured. `IODIR.INVAL_DDT` must decode to this device, with DV set; without DV it means
  every device, and the old context could stay cached for the device just re-attached.
- Does a device raise only the identity its entry names? The entry is MRIF mode, its notice id is
  the granted identity, and its notice page is the granted file, for every identity and address.
- Is the second stage the identity? Leaf `i` maps guest physical GiB `i` to physical GiB `i`, with
  the leaf permissions and nothing else.
- Does an invalidation name exactly this device? `IOTINVAL` carries GV and this GSCID, and an
  address only when asked.

A wrong PSCID is invisible to every test where there is no second stage: the confinement test
attaches one device, and `attach` invalidates the whole cache after every write, so two domains
sharing a tag never both have live entries. With a second stage, invalidation narrows to one GSCID,
which is why a harness proves the GSCID's invalidation.

## BUGS

- What `msiptp.MODE = Off` does to a transaction, on a unit or machine that does not remap
  messages, is a reading of the specification, not a measurement. It says MSI address translation
  is not performed and the write is translated as an ordinary memory access, which would keep an
  MSI-shaped write inside the `iosatp` domain. The forged-message test covers only the remapping case.
- A device's MSI page table is never freed: the driver has no detach, and a re-attached device
  keeps the table its context already names.
- Nobody has measured what the second stage and the MSI page table cost: QEMU walks them in host code,
  outside the instruction counts `script/bench` keeps.
- No board ships the ratified RISC-V IOMMU (milestone 143 (silicon IOMMU)), and the
  JH7110 has none. So the base 32-byte context format, for silicon without MSI support, has run zero
  times. This architecture is confined in the emulated case only, with no second witness, where
  x86_64 has xenon.
- `take_fault` is drained only by the confinement test; no production fault handler exists.
