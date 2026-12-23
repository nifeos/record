---
status: PROPOSED
raised: 2026-12-23
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# The DMA gate decides before a device is given bus mastering

Raised 2026-12-23 (UTC) by lane `lane/744-audit-cadence`, from finding 1 of
[the 2026-12-23 security audit](../../audit-reports/2026-12-23-radons-pcie-root-port.md). Name:
provisional.

Reuse: `unconfined_device::admit` and its `Admission`, which the DMA starters already take;
`pci::find_nvme_device`, `find_xhci_device` and `find_e1000e_device`'s walk and BAR placement; and
`jh7110_pci_express::root_port::configure`.

## Why

The gate refuses a driver on a machine whose IOMMU does not confine its device, unless the owner
opts in and a bench run proves the driver on the board. On a VisionFive 2, which has no IOMMU, it
refuses both the NVMe driver and the xHCI driver.

The refusal comes too late to keep the device off the bus. `pci::find_nvme_device`,
`find_xhci_device` and `find_e1000e_device` place the BARs and set Memory-Space Enable and
Bus-Master Enable in the function's command register before their starters call
`unconfined_device::admit`. `pci::bring_up` does the same for a virtio function before
`virtual_io::register` calls `iommu::confine`. The JH7110 port itself opens at bring-up:
`root_port::configure` sets the root port's Bus-Master Enable, and `bring_up` opens inbound entry
0 over 2^38 bytes from bus address 0. A refused controller on that board keeps bus mastering over
all of physical memory.

Severity medium: no program reaches it, and it needs a hostile device on a board with no IOMMU.

§319 (a device and its DMA domain as kernel objects) already rules that the kernel refuses bus
mastering until a device has a domain, and milestone 1064 (PCI enumeration leaves the kernel) builds
that. §319 covers only a machine with an IOMMU, so the new half here is the board without one.

## What changes

1. In nife's `kernel/src/pci.rs`, call `unconfined_device::admit` before the code writes the
   function's command register. Then set Memory-Space Enable alone, because the xHCI starter reads
   BAR0 to size the region it passes to `iommu::confine`. Set Bus-Master Enable only after
   `confine` succeeds, or after the gate admits an unconfined device. On a refusal, clear
   Memory-Space Enable and Bus-Master Enable,
   whatever firmware left there. Milestone 693 (should the kernel clear Bus Master Enable on every
   PCI function it does not own, before the IOMMU turns on?) ruled against clearing functions the
   kernel never brings up, on the strength of an IOMMU's default deny. This is a function the
   kernel asked for and refused, on a board with no IOMMU.
2. Give a virtio function the same order. `pci::bring_up` sets Memory-Space Enable alone, which it
   needs to write the MSI-X table through a BAR. Bus-Master Enable follows once
   `virtual_io::register` has confined the function, or `confine_to` in
   `kernel/src/user/virtual_io_grant.rs` has for a direct grant, which never calls `register`. It
   also follows once the gate has admitted the function unconfined.
   Clear both when the gate or `confine` refuses it.
3. In `jh7110_pci_express` 0.1.0 (a partsfoundry crate), or in nife's `bring_up_jh7110_port`,
   leave the root port's Bus-Master Enable clear until a device on that host passes the gate. The
   port's own Bus-Master Enable then gates upstream DMA in hardware until then.
4. Correct the comments in `kernel/src/pci.rs` that say bus mastering goes on the endpoint only
   and last: `print_dma_path`, `bring_up` and `find_nvme_device`. The comment on
   `find_xhci_device` gives today's order, so it changes with the code.

## Done when

- A kernel test on a fake of the NVMe or xHCI command register starts with both bits set, as
  firmware may leave them, and sees the refused path leave both clear.
- An xHCI or NVMe controller the gate refuses on the VisionFive 2 sits behind a root port whose
  Bus-Master Enable reads clear.
- nife's `script/lint` and the RISC-V host tests pass.
