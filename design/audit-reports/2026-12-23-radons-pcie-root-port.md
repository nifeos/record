# Security audit, 2026-12-23: radon's PCI Express root port

**Kind:** security. **Lens:** radon's PCI Express root port and the devices it exposes, read as a
holder that turned hostile: the register windows and translation entries the bring-up programs,
what Bus-Master Enable and the inbound window give a device behind each port, when the DMA gate
decides, and what the M.2 NVMe controller and the VL805 xHCI controller receive. **Findings:**
fixed 4, minted 3, accepted 1.

The finding to carry off is an order. The kernel's DMA gate refuses a driver on a board with no
IOMMU until the owner opts in and a bench proof exists, and both the NVMe starter and the xHCI
starter call it. But the gate runs after `pci::find_nvme_device` or `pci::find_xhci_device` places
the function's BARs and sets Memory-Space Enable and Bus-Master Enable. It also runs after
`bring_up_jh7110_root_port` sets the root port's own Bus-Master Enable and opens its inbound
window over 2^38 bytes from bus address 0. On a VisionFive 2 whose tree turns a port on, with no
IOMMU, a controller whose driver the gate refused keeps bus mastering, and all of physical memory lies in its reach.
The gate keeps a process away from the registers; it does not keep the device off the bus.

Nothing read gives a confined process a path to a root port: its pages stay in the kernel's direct
map, and no process holds them. The gate refuses every NVMe and xHCI driver on that board by
default. One confined process does reach all of memory on a machine with no IOMMU, the driver of a
virtio display, and [the framebuffer note](../../notes/framebuffer-contract.md) already said so
(finding 2). The other findings cover the record's claims about the order and
the missing mention of the PCI Express devices' DMA trust, one stale description of the JH7110's
second port, the xHCI MSI-X withholding that takes ranges from the device's own word, and the
virtio PCI path that skips the gate when no IOMMU is active.

## Why this lens

`script/audits` on `main` at d6e3ea07b reported both kinds DUE. For security the triggers were
milestones built 542 to 587 (+45, fires at 15), ABI constants 99 to 208 (+109, any change fires)
and external packages 208 to 218 (+10, fires at 10); for documentation, milestones built +45 and
ABI constants +109. `audit-cadence` failed on that line, and nifeos/record#744 is its repeat row.
This report closes the security kind. The documentation sweep that closes the other belongs to
its own lane, as the two audits of 2026-11-24 were two lanes.

The README's candidate list named radon's PCI Express root port and the devices it exposes, and
the 2026-11-24 security audit ([the graphical drivers' parsers](2026-11-24-the-graphical-drivers-parsers.md))
left it as the next lens. The window since that audit (nife `00f4046eb` to `4da74d348275`)
brought the second host: milestone 163 (the JH7110's PCIe root complex) now brings up port 0 as
host 1 for the VL805 (`nifeos/nife:notes/vl805-behind-jh7110-port-zero.md`), and the DMA gate
arrived on 2026-12-09 (`unconfined_device`). No board has run port 0 yet. No audit has read the
root port's own authority or that gate's order.

### The two uncountable triggers, answered

Has a new component taken device or network authority? **The kernel itself holds more of it, and
milestone 163's port-0 step exposes one device behind port 0 for the first time.** The kernel
brings up each JH7110 root port the tree enables, with its inbound window, and its code walks to the VL805 xHCI
controller behind port 0, which no board has run. One userspace program took device authority in
the window: `jh7110_audio_output` holds the audio converter's registers and a DMA engine's first
page. The DMA gate names it `PulseWidthModulationAudio`, and only the `audio_bench` boot starts
it. This report does not read it.

Has this booted on a new machine class? **No.** The window's bench logs are radon's and xenon's,
and both booted before it.

## What was read, and what came back clean

Every nife file this report cites was read at nife `4da74d348275` (basalt's pin). The audit read
`jh7110_pci_express` and `pci_configuration_space` at their Cargo.lock entries, version 0.1.0 from
crates.io, and `extensible_host_controller_interface` at `9a5245d55d7f`, the revision nife's
`Cargo.lock` pins.

**The register windows.** `drivers::jh7110_pci_express::regions` takes the bridge and `cfg`
windows from the tree and clamps each to the size the tree describes. The STG and SYS system
controllers and the SYS GPIO controller are 0x1000 bytes each by the crate's constants, and the
PHY's is one page of a window the crate gives as 0x1_0000.
`mmu::map_everything` step 6f maps each window device-typed through the direct map, and no process
holds a capability for any of them. `Controller::word` refuses an offset that is not word-aligned
or that would read past the window, and counts it. `configuration_word` bounds the offset by one
function's 0x1000 bytes and the address by the mapped `cfg` buses.

**The bring-up.** `jh7110_pci_express::bring_up` encodes every outbound translation entry before
the first write, so a window it cannot express writes nothing. `root_port::configure` checks the
vendor, the bridge header and the memory window's alignment and 4 GiB end before it writes, then
reads the bus numbers and memory word back. The memory window it forwards is the port's 32-bit
range. The kernel maps 2 MiB of that range for BARs, and `place_bars` holds every BAR inside that
clamp.

**BAR placement and adoption.** `place_bars` refuses a BAR whose size runs past the host's
window, and it sizes alignment from the BAR's own mask. `adopt` maps a firmware-placed BAR only
inside the direct map, outside usable RAM and page by page, and moves it on any failure.
`bar_census` counts stranded functions without writing config space. A virtio or xHCI function
with no route for its interrupt does not come up, and `pci::bring_up` and `find_xhci_device` then
restore its command word. An e1000e with no vector stays up and polls, and the NVMe path always
polls.

**The devices behind the ports.** The NVMe class walk and the xHCI class walk read config space
only. `program_msix` refuses a table entry that does not fit the BAR its BIR names, and writes the
entry before it enables MSI-X. The xHCI starter refuses, and frees, a region past the
VL805's 36-bit DMA reach before any driver holds it. The xHCI driver's register window withholds the MSI-X table and pending-bit
array, and it refuses a needed register that shares a withheld page. The `unconfined_device` proof
table holds only the GMAC and the SD/MMC host for the VisionFive 2, so the booted system admits
neither the NVMe driver nor the xHCI driver there without an owner's word and a bench proof.

## Findings

### 1. MINTED: a refused DMA driver leaves its device bus-mastering

`pci::find_nvme_device`, `pci::find_xhci_device` and `pci::find_e1000e_device` in
`kernel/src/pci.rs` place a function's BARs and set `COMMAND_MEMORY_SPACE_ENABLE |
COMMAND_BUS_MASTER_ENABLE` in its command register. `pci::bring_up` does the same for a virtio
function. Each starter calls `unconfined_device::admit` after that happens.
`non_volatile_memory_express::find_and_confine` calls it after `admitted_device` has called
`find_nvme_device`; `extensible_host_controller_interface::bring_up` calls it after
`pci::find_xhci_device`; and `e1000e::admitted_device` after `pci::find_e1000e_device`. Where an
IOMMU covers the device this is harmless, because its tables deny an unattached device. The
`find_nvme_device` and `find_xhci_device` comments say so.

On the VisionFive 2 there is no IOMMU. A port comes up there only when its tree node says `okay`;
radon's firmware tree says `disabled` for both, so this finding needs an edited or later tree. The
gate is the only decision there, and it refuses both
`NonVolatileMemoryExpress` and `UsbHost`, because `BENCH_PROVEN_WITHOUT_AN_IOMMU` in
`kernel/src/unconfined_device.rs` holds only `DesignwareEthernet` and `DesignwareMobileStorage`.
The refused controller keeps Memory-Space Enable and Bus-Master Enable set, and its BARs stay
mapped in the kernel's window. Its root port is open too. `jh7110_pci_express::root_port::configure`
(version 0.1.0) writes `COMMAND_MEMORY_SPACE_ENABLE | COMMAND_BUS_MASTER_ENABLE` on the root port
at `00:00.0`, and `jh7110_pci_express::bring_up`'s `open_inbound_window` sets inbound entry 0's
size to 2^38 bytes from bus address 0. A root port with Bus-Master Enable set forwards upstream
requests from the device behind it, whatever that device's own command register says. A hostile
device or firmware can ignore that register in any case. A device the kernel refused a driver for
therefore has direct memory access to all of physical memory through the kernel's own bring-up.

The comment on `pci::print_dma_path` says a root port with Bus-Master clear forwards no upstream
DMA and that this kernel sets Bus-Master on the endpoint only. The first half is why this finding
matters; the second half is false for the JH7110 root port.

Severity medium: no program reaches it, and it needs a hostile or compromised device on a board
with no IOMMU. It defeats a gate the tree added on 2026-12-09. Proposed as [the DMA gate decides
before a device is given bus mastering](../roadmap/proposals/the-dma-gate-decides-before-a-device-is-given-bus-mastering.md).

### 2. MINTED: a virtio function with no IOMMU passes the DMA gate

`virtual_io::register` in `kernel/src/virtual_io.rs` asks `unconfined_device::admit` only when the
transport is `Transport::Mmio`. The gate names `Driver::VirtualIoMmio`, which its own crate doc
limits to the virtio-mmio bus. A PCI virtio function passes `rid: Some(_)`, so it skips that
branch. When `crate::iommu::is_active()` is false it skips the `iommu::confine` block too, and no
other call site asks the gate for a virtio function. On a machine with no active IOMMU, the kernel
registers and drives that function with neither the owner's word nor a bench proof.

For most virtio devices the kernel still bounds the driver there: it checks each descriptor and
copies it to a shadow ring the driver cannot write. A virtio display is the exception. Its backing
addresses travel inside a command the kernel does not parse, so with no IOMMU the display driver, a
confined process, can point the device at any physical address.
[The framebuffer note](../../notes/framebuffer-contract.md) already states that hazard and leaves
the choice open. The gate is where the owner would make it, and `display_service::wire_device`
reaches `register` without asking. This audit also corrects that note,
[the DMA note](../../notes/dma.md) and
[the IOMMU domain note](../../notes/verification/iommu-domain.md) on HVF, whose runner has an SMMUv3 in front of its PCI devices.

A card in the VisionFive 2's M.2 slot can reach that path once the board's tree enables the slot's
port (finding 1). A virtio display there reaches it when the boot archive holds the display
programs. `pci::find_gpu_device` finds it, `pci::bring_up` brings it up, and
`display_service::wire_device` hands it to `register` with its requester id. A virtio block card
reaches it too: `wire_disk_zero` in `kernel/src/user/self_test_hand_over.rs` registers the first
block function for the boot self-test, and the file service uses the second. On that board the
card already sits behind a root port whose inbound window spans memory (finding 3). The same gap
would hold on any machine with no IOMMU that attaches a virtio function.

Severity medium: a confined driver escapes where it applies, but no board has a virtio function,
and the x86_64 QEMU runner has one with no IOMMU only under `NIFE_IOMMU=none`. Proposed as [a virtio
function with no IOMMU passes the DMA gate](../roadmap/proposals/a-virtio-function-with-no-iommu-passes-the-dma-gate.md).

### 3. ACCEPTED: the inbound window puts all of memory in reach of a device behind a root port

`open_inbound_window` in `jh7110_pci_express` 0.1.0 leaves the enable bit as the entry holds it
and replaces the size field with `INBOUND_SIZE_ORDER`, 2^38 bytes from bus address 0. The radon
bench log read `0x3b` before the kernel's write, so the entry already had its enable bit set, and
`0x4b` after it ([the bench results](../../notes/jh7110-pci-express-bench-results.md), 2026-12-04).
Once a port forwards and its root port's Bus-Master Enable is set, a device behind the port can
read and write every byte of physical memory, and the port forwards its requests. The VisionFive 2
has no IOMMU. A VisionFive 2 puts one device behind each port, the M.2 drive on port 1 and the
VL805 on port 0.

Software chooses the window's size. The entry held 2^30 bytes before the kernel's write, which
reaches no memory at all on a board whose memory starts at 0x4000_0000. The kernel accepts 2^38
bytes because an admitted device must reach a DMA buffer wherever the frame allocator puts it.
Finding 1's proposal keeps the root port's Bus-Master Enable clear until the gate admits a device,
so what this finding accepts is the reach of an admitted device.

The record now states this in the `BUGS` sections of
[notes/jh7110-pci-express.md](../../notes/jh7110-pci-express.md) and
[notes/pcie.md](../../notes/pcie.md). Severity medium for what it reaches, with no reach from any
program today.

### 4. FIXED: the PCI note said the kernel grants Bus-Master Enable last

[notes/pcie.md](../../notes/pcie.md), under "The shape of PCI, in one screen", said the kernel
grants Bus-Master Enable last, after the confined transport registers. It does not.
`pci::bring_up` sets it before `function_interrupt` and before `virtual_io::register` calls
`iommu::confine`. The NVMe, xHCI and e1000e finders set it before their starters call
`unconfined_device::admit` (finding 1). Where the machine has an IOMMU, the IOMMU's default deny
keeps an unattached device from memory until `iommu::confine` maps its region, not the order of
the writes. The paragraph now states the order and that boundary, and points at finding 1 for the
no-IOMMU case.

### 5. FIXED: the PCI note still described the path before the two-host JH7110 root port

The window brought two changes that [notes/pcie.md](../../notes/pcie.md) had not taken in:
milestone 163 (the JH7110's PCIe root complex)'s port 0 as a second host, and the MSI-X routing
that replaced the INTx-only path. Five passages now read as the code runs:

- "INTx" said MSI-X is "a deliberate later step" that nothing nife drives needs.
- "Placing BARs, and routing interrupts" said one cursor places every BAR the kernel assigns and
  named only the virtio devices and the IOMMU. `pci.rs` keeps a cursor per host, records a JH7110
  host per port through `memory::record_pci_host`, and places NVMe, xHCI and e1000e BARs through
  the same `place_bars`.
- "What is proven, and where the edges are" said both boards' suites run the INTx path and that
  the edges were "INTx only, no MSI-X". The same note's next section describes MSI-X; the riscv
  runner gives INTx through the PLIC by default and `NIFE_AIA=1` gives the AIA an MSI vector, and
  the aarch64 runner gives a GICv3 ITS under TCG once a virtio or NVMe function is attached.
- The `BUGS` entry said the kernel neither reads nor writes a bridge's memory window and linked a
  deleted proposal path. `jh7110_pci_express::root_port::configure` writes the JH7110 root port's
  bus numbers, memory window and closed I/O and prefetch windows; the item lives in milestone 325
  (four things the PCI scan reads and does not yet program).
- The `BUGS` entry "Only `x86_64` surveys" said the survey had no home on a device-tree board.
  `bring_up_jh7110_root_port` surveys each host through `survey_host` after it maps the host's
  `cfg` window.

### 6. FIXED: the JH7110 note still said one port at a time

[notes/jh7110-pci-express.md](../../notes/jh7110-pci-express.md), under "Where the kernel does
it", said `memory` records port 1 and named `memory::record_pci_regions` as the call after the
bring-up. Its `BUGS` said "One port at a time": `memory::pci_regions` held one host, so port 0 and
the VL805 waited for `pci.rs` to carry two ECAM windows. `memory::record_pci_host` records both
ports now, port 1 as host 0 and port 0 as host 1. The note says so, points at
`nifeos/nife:notes/vl805-behind-jh7110-port-zero.md`, and drops the stale `BUGS` entry. No board
has run port 0 yet.

### 7. FIXED: the security policy omits the PCI Express devices from the VisionFive 2's trust

nife's `SECURITY.md`, under "DMA escape", says that on the VisionFive 2 the virtio confinement is
the software validator and nothing else. It names the board's SD/MMC and Ethernet servers as
outside the validator and confined by their own code. It then says that two processes the booted
system does start there hold authority over the whole machine, the clock and reset server and the
power management chip route. It does not name the PCI Express root ports or the devices behind
them.

The kernel brings up each root port whose tree node is a `starfive,jh7110-pcie` node with `status`
`okay`, sets its Bus-Master Enable and opens its inbound window over 2^38 bytes from bus address 0.
Radon's firmware tree says `disabled` for both, so a stock boot brings up neither. Port 1 has come
up only from a tree edited in U-Boot, and no board has run port 0. On a board with no IOMMU, any device
behind a brought-up port reaches all memory (finding 3). The booted system admits no NVMe or xHCI
driver there by default, and finding 1 is why that refusal does not yet stop the device. A reader
of the policy would not learn that the board trusts its PCI Express devices with the machine.

Severity low for records, medium for what the policy understates. The paired nife pull request
corrects the bullet, and the pull request that carries this report waits on it.

### 8. MINTED: the xHCI withheld range comes from the device unchecked

`pci::find_xhci_device` builds `withheld`, the MSI-X table and pending-bit-array ranges, from
`pci_configuration_space::msix_capability`'s reading of the device's own configuration space. It
checks the table bar's index and never checks that either range fits BAR0. A device that names an
offset past the BAR leaves `withheld` overlapping no mapped page.
`driver_process_contract::extensible_host_controller_interface::register_window` then masks no
page out of the driver's register window, and a driver could write the table the kernel meant to
keep from it.

`pci_messages::program_msix` does check entry 0 against the BAR, and it refuses the function when
the table does not fit. That holds only where `function_interrupt` calls it. On a machine that
routes the controller's interrupt by INTx (a PLIC, as on radon and the riscv64 runner's default,
or a GIC with no ITS), `function_interrupt` returns the INTx line without calling `program_msix`,
so the function proceeds with the unchecked range.

Severity low: it needs a device that misreports its own table, and such a device can already issue
any write its IOMMU allows. Radon admits no xHCI driver by default. The riscv64 runner does, because
its IOMMU confines the controller, so there the driver would hold the table's page.
Proposed as [the xHCI
withheld range is checked against its BAR](../roadmap/proposals/the-xhci-withheld-range-is-checked-against-its-bar.md).

## Fatal-risk implications

Risk 7 (the confinement claim): findings 1, 2 and 8 bear on it. Finding 2 is the one that
gives a confined program a path to all of memory, through a virtio display with no IOMMU, a hazard
the record already stated. Finding 1 means the `unconfined_device` gate the tree added on 2026-12-09 keeps
a driver process from a device without an IOMMU, not the device from memory. Until the order
changes, a board with no IOMMU trusts every device behind a brought-up root port with the machine.
Finding 3 is the window that lets it, which the kernel sets. Finding 2 leaves a virtio function ungated when no IOMMU is active.
Finding 8 needs a
hostile device as well as a hostile driver, and it applies wherever INTx carries the interrupt, with
an IOMMU or without.

## What was deliberately not examined

- The VL805's own firmware and the keyboard driver's handling of the controller's overfetch
  (Linux's `XHCI_TRB_OVERFETCH`), which `nifeos/nife:notes/vl805-behind-jh7110-port-zero.md`
  records.
- `jh7110_audio_output`, the audio-out driver, and its DMA engine.
- The NVMe driver's checks of completion values the device writes. The 2026-08-15 audit accepted
  the panic on two of them, and this report did not revisit the values.
- Bus addresses above 2^38 and whether they alias onto memory, which no board has measured.
- The DMA coherence of the PCI Express master beyond the bench's landing digest of 2026-12-04.
- The data planes of the GMAC, e1000e and SD/MMC controllers, apart from their PCIe bring-up.
- What a second device behind a root port would receive. Radon has one device per port.
- The 109 ABI constants added since 2026-11-24 (99 to 208), `DESTROY_SUBTREE` among them. This
  report's baseline row resets that trigger, so the README names them as the next security lens.
- Nothing ran on a board. Every finding came from reading code, the record, and the bench logs on
  record.

## What wants a lane of its own

- [The DMA gate decides before a device is given bus mastering](../roadmap/proposals/the-dma-gate-decides-before-a-device-is-given-bus-mastering.md), finding 1.
- [A virtio function with no IOMMU passes the DMA gate](../roadmap/proposals/a-virtio-function-with-no-iommu-passes-the-dma-gate.md), finding 2.
- [The xHCI withheld range is checked against its BAR](../roadmap/proposals/the-xhci-withheld-range-is-checked-against-its-bar.md), finding 8.
