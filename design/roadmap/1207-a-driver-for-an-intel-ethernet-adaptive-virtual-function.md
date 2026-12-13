---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1062, 1129, 1201
decision_dependencies: 329, 333
machine_requirements: an IOMMU host with an Intel 700-series or 800-series controller that offers SR-IOV, a hypervisor that passes a virtual function to a guest by VFIO behind a virtual IOMMU, and the physical function's port cabled to a local area network for the traffic steps
specific_machine: none (unit-specific details are kept off-tree by the maintainers)
needs_person: yes
---
# 1207. A driver for an Intel Ethernet adaptive virtual function

*(The number, title, slug and crate name are provisional. The branch that wrote this block is
`roadmap/1207-intel-adaptive-virtual-function-driver`.)*

Raised 2026-12-01 (UTC). nife drives a virtual function of an Intel Ethernet controller through
Intel's published Adaptive Virtual Function interface, the virtual channel messages Intel's headers
call `virtchnl`. The driver talks over its mailbox to the host's physical-function driver, sets up
its rings, takes a DHCP lease and measures a transfer. The IOMMU confines its DMA, as milestone 494
(a driver for the network card a PC actually has) confines `e1000e`'s.

One driver covers every part that presents this interface. OpenBSD's `iavf` claims four device ids
(`iavf_devices` in `if_iavf.c`): the 700-series virtual function `0x154c` (X710, XL710 and
siblings), its Hyper-V variant `0x1571`, the X722's `0x37cd`, and the adaptive virtual function
`0x1889` of the 800 series (E810). Any hypervisor or cloud instance that hands a guest one of these
functions is the same target. This block has not measured how many clouds do so.

Reuse: none exists in Rust. crates.io searched on 2026-12-01 (UTC) for `iavf`, `virtchnl`, `i40e`,
`sr-iov` and "adaptive virtual function" returned no driver; Redox has none. The C drivers below are
prior art. The link report is the shared `Link` of milestone 1201 (the shared network-driver
pieces).

## What it is

Two pieces, split the way milestone 494 split `e1000e`:

- A `no_std`, sans-I/O crate in partsfoundry, in [the shape the five network-driver crates
  share](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#the-shape-the-five-crates-share)
  of milestone 1196 (a virtio-net driver crate that lays out its own queues). It owns its DMA region
  by value, reaches registers through a caller's trait and allocates nothing. It holds the virtual
  channel codec, the mailbox ring, the descriptor formats and ring logic, the bring-up state
  machine, and the stop that leaks the region when the function does not confirm it has stopped.
- nife's side, in the xHCI shape (below): the kernel finds and confines the function and hands it
  to a userspace process, whose transport presents smoltcp's `phy::Device` inside `net_stack`, as
  `e1000e_transport` does.

Bring-up, read from OpenBSD's `if_iavf.c` and the register names in its `if_ixlreg.h`, with
FreeBSD's `virtchnl.h` for the message layouts:

1. Wait for the function's reset to finish (`VFGEN_RSTAT` at `0x8800`).
2. Set up the mailbox: the transmit side at `VF_ATQBAL1` (`0x7c00`) and the receive side at
   `VF_ARQBAL1` (`0x6c00`).
3. `VIRTCHNL_OP_VERSION` (1.1), then `VIRTCHNL_OP_GET_VF_RESOURCES`, which answers with the
   capability flags, the queue count and a MAC address.
4. Choose the MAC address. FreeBSD's physical-function driver reports an all-zero address unless an
   administrator set the virtual function's `mac-addr` (`ixl_vf_get_resources_msg`). The driver then
   picks a random locally administered address, as OpenBSD's `iavf_attach` (`ether_fakeaddr`) and
   FreeBSD's `iavf_set_mac_addresses` do. It sends `VIRTCHNL_OP_ADD_ETH_ADDR` for the address it
   uses, so the physical function's filter passes its frames (OpenBSD's `iavf_iff`).
5. `VIRTCHNL_OP_CONFIG_VSI_QUEUES` carries each ring's bus address (`dma_ring_addr`) to the
   physical function, which programs the queue context. `VIRTCHNL_OP_CONFIG_IRQ_MAP` maps the
   queues to a vector for the write-back plan below, and the receive-side scaling key and table
   follow. Then `VIRTCHNL_OP_ENABLE_QUEUES`.
6. Frames move by writing the tail registers, `QTX_TAIL1(q)` at `0x0000 + 4q` and `QRX_TAIL1(q)`
   at `0x2000 + 4q`.
7. Link changes arrive as `VIRTCHNL_OP_EVENT` on the mailbox. With
   `VIRTCHNL_VF_CAP_ADV_LINK_SPEED`, the event carries the speed in Mbit/s as a `u32` and no duplex
   (`virtchnl_pf_event`'s `link_event_adv`). 1201's `Option<MegabitsPerSecond>`, its door E2
   option A, holds that speed as it stands.

### Base mode

The driver asks for base mode first. FreeBSD's iavf(4) manual page ("Adaptive Virtual Function")
lists what every adaptive virtual function offers: four queue pairs, the mailbox,
descriptor write-back, and receive-side scaling with a 64-entry indirection table and key,
configured through the physical function. Base mode here includes receive-side scaling and the
write-back plan. VLAN offloads, flow director and the 800 series' flexible descriptors come later.

The write-back plan. The hardware may write transmit completions back in groups of four, in which
case a poller can wait on up to three finished descriptors. The group size is unsettled: no BSD or
DPDK source this block read states it, and the specification settles it. Forcing the write-back
takes one of two paths, and both act through a vector, which is why step 5 sends `CONFIG_IRQ_MAP`:

- Write-back on the interrupt throttle timer, `VIRTCHNL_VF_OFFLOAD_WB_ON_ITR`, with interrupts
  left disabled: DPDK's `iavf_init_queues` sets `IAVF_VFINT_DYN_CTLN1_WB_ON_ITR_MASK` on the
  vector. DPDK's physical-function host grants that capability for the X722 alone
  (`i40e_pf_host_process_cmd_get_vf_resource`), and FreeBSD's grants it to no part.
- An interrupt on the vector, which the X710 and its siblings need: without the capability, DPDK's
  `iavf_init_queues` enables the vector's interrupt for descriptor write-back. The driver either
  takes it or masks the vector's MSI-X entry; the build settles which, against the simulated
  physical function.

A bench on an X722 negotiates write-back on the timer and does not exercise the X710's path. The
simulated physical function covers that path, and a run on an X710 or an E810 confirms it.

## Why a virtual function, and not a physical-function driver

The other route is a physical-function driver, a port of OpenBSD's `ixl` for the 700 series. This
block recommends the virtual function for three reasons.

- **The physical-function driver contains a bug in nife's driver.** A virtual function cannot
  issue admin-queue commands to the firmware. The host's physical-function driver reads, checks
  and acts on each mailbox message, so a malformed queue configuration from nife reaches a driver
  that refuses it, not the firmware. The cost: that host driver must stay healthy, and a hang
  there takes the virtual function's link with it, beyond nife's reach.
- **A virtual function hides most part differences.** A chipset-integrated part such as the X722
  takes the receive-side scaling key and table through admin-queue commands, where the X710 writes
  registers (FreeBSD's `ixl_set_rss_key`, which tests for `I40E_MAC_X722`). A physical-function
  driver proved on the X722 would leave the X710's paths untested. A virtual function sends the key
  and table as messages on both parts; FreeBSD's `ixl_vf_config_rss_key_msg` and
  `ixl_vf_config_rss_lut_msg` pick the path. The flags a physical function grants can still differ
  by part: DPDK's grants `WB_ON_ITR` to the X722 alone.
- **A wedged physical function can cost the host a reboot.** A chipset-integrated part cannot be
  reseated or power-cycled alone. If its physical function wedges past a function-level reset,
  recovery is a reboot of the host and every virtual machine on it.

## Prior art, and where nife differs

| source | revision | file | lines | license |
|---|---|---|---|---|
| Intel | revision 1.0, February 2018, order number 336311-002 | [Adaptive Virtual Function Hardware Architecture Specification](https://web.archive.org/web/20250913035758/https://www.intel.com/content/dam/www/public/us/en/documents/product-specifications/ethernet-adaptive-virtual-function-hardware-spec.pdf) (archived copy of 2025-09-13; Intel has since removed the original) | not counted | Intel's terms |
| OpenBSD | `openbsd/src@fc3d937` | [`sys/dev/pci/if_iavf.c`](https://github.com/openbsd/src/blob/fc3d937e4fb0751312df9568b02de277bfe844b8/sys/dev/pci/if_iavf.c), [`sys/dev/pci/if_ixlreg.h`](https://github.com/openbsd/src/blob/fc3d937e4fb0751312df9568b02de277bfe844b8/sys/dev/pci/if_ixlreg.h) | 3,182 and 5,368 | BSD-3-Clause (Intel) and ISC |
| FreeBSD | `freebsd/freebsd-src@6c5783d` | [`sys/dev/iavf/`](https://github.com/freebsd/freebsd-src/tree/6c5783d83c95a51d0b2845c3785c08a69d9be87c/sys/dev/iavf), [`sys/dev/ixl/ixl_pf_iov.c`](https://github.com/freebsd/freebsd-src/blob/6c5783d83c95a51d0b2845c3785c08a69d9be87c/sys/dev/ixl/ixl_pf_iov.c); [iavf(4)](https://man.freebsd.org/cgi/man.cgi?query=iavf&sektion=4) | 8,615 in `if_iavf_iflib.c`, `iavf_lib.c`, `iavf_vc_common.c`, `iavf_adminq.c`, `iavf_txrx_iflib.c` and `virtchnl.h` (990); 2,449 in `ixl_pf_iov.c` | BSD-3-Clause (Intel) |
| NetBSD | `NetBSD/src@30dc056` | `sys/dev/pci/if_iavf.c` | 5,376 | OpenBSD's two, from which it descends, and BSD-2-Clause (Internet Initiative Japan) |
| DPDK | `DPDK/dpdk@ddb3b0c` | [`drivers/net/intel/iavf/`](https://github.com/DPDK/dpdk/tree/ddb3b0c47d172d951b1b3660e8acd754a6a92eb0/drivers/net/intel/iavf), [`drivers/net/intel/i40e/i40e_pf.c`](https://github.com/DPDK/dpdk/blob/ddb3b0c47d172d951b1b3660e8acd754a6a92eb0/drivers/net/intel/i40e/i40e_pf.c); [guide](https://doc.dpdk.org/guides/nics/intel_vf.html) | 11,271 in `iavf_ethdev.c`, `iavf_vchnl.c` and `iavf_rxtx.c`; 1,659 in `i40e_pf.c` | BSD-3-Clause |

Intel's specification is the source the crate would follow first. Its PDF refused an automated fetch
on 2026-12-01 (UTC), so this block read only its cover and revision history, through a search index;
every register fact above comes from the drivers. FreeBSD's `iavf` is Intel's own code, and
OpenBSD's `if_iavf.c` is the smallest whole driver. Under the permissive-source notice rule the
crate carries the notice of whichever it follows, and cites OpenBSD's register names first. Linux is
no source for this crate, as [milestone 1196's prior
art](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#prior-art) states.

How nife differs:

- **Every one of them allocates.** OpenBSD, FreeBSD and NetBSD allocate rings and mailbox buffers
  through their kernels' DMA interfaces, DPDK through its huge-page allocator. The crate lays out
  the mailbox, rings and buffers inside one region the caller gives it.
- **The crate trusts no reply from the physical function.** A buggy or newer physical-function
  driver can send a reply the crate does not expect. A total parser decodes every reply, under
  fuzzing and Kani. This block did not audit how the drivers above check a reply's lengths.
- **A message aims the rings.** The ring addresses travel in `CONFIG_VSI_QUEUES`, so whoever holds
  the mailbox can aim the rings anywhere, and the IOMMU is the whole of the confinement, as it is
  for `e1000e` in milestone 494 by a different path.
- **It polls**, as DPDK's driver and `e1000e` do, with the write-back plan of base mode. The kernel
  drivers above take MSI-X interrupts.

## Shared code instead of a per-crate copy

Against [the shared list in
1196](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#shared-code-instead-of-a-per-crate-copy)
and milestone 1201, which settles its first two items, this crate brings:

- PHY registers: none. The physical function owns the PHY, so 1201's PHY crate does not apply.
- Link vocabulary: 1201's `Link`, from its link crate, with the speed of bring-up step 7. The crate
  defines no `link` module of its own.
- DMA region and register access: milestone 1129's rows, as every sibling takes them, and the
  shared trait of milestone 1206 (one direct memory access region trait for the drivers) if it
  exists when the crate starts.
- Frame interface: 1201's provisional call A, no stack trait; nife adapts the inherent data-plane
  shape the sibling drivers share.

Kept in this crate: the virtual channel codec, the mailbox and data rings, the bring-up state
machine and the simulated physical function.

## nife's side

Milestone 1062 (the device control planes leave the kernel) is PARTIAL. Its step 1 moves `e1000e`
to the shape milestone 242 (xHCI) gives USB, in which the kernel finds and confines a device and a
userspace process drives it. This driver starts in that shape, after step 1 (door D4). It mirrors
`kernel/src/extensible_host_controller_interface.rs`:

- A find function in `kernel/src/pci.rs` for the four device ids, as `find_xhci_device` finds the
  xHCI class code.
- A register window over BAR0, drawn in `driver_process_contract`, that withholds any page the
  MSI-X table or pending-bit array shares.
- A refusal when the IOMMU does not confine the function, as xHCI's `Absent::Unconfined`, checked
  before any DMA is allocated.
- A `driver_process_contract` handoff module (name provisional) carrying the region and the
  window, with a round-trip proof and its falsification patch, as xHCI's handoff has.
- The spawn, which grants the register pages and the confined region, and the transport.

Milestone 1064 (PCI enumeration leaves the kernel) later moves the find function out with every
other device's.

## The bench

The bench is a virtual function passed by VFIO into a virtual machine that boots nife.
Unit-specific details are kept off-tree by the maintainers. The run needs:

- The host's IOMMU on, with interrupt remapping, and the function in an IOMMU group of its own.
- A physical function that offers SR-IOV and function-level reset, so the host can create a virtual
  function, hand it to the guest and reset it between runs.
- A virtual IOMMU in the guest. QEMU's `intel-iommu` refuses device assignment without
  `caching-mode=on` (`vtd_dev_set_iommu_device` in `hw/i386/intel_iommu.c` at `qemu/qemu@4fc49f4`,
  nife's QEMU 11.1.2). nife's `kernel/src/arch/x86_64/iommu.rs` (nife `main` at `f4778fe2e`) already
  meets what caching mode asks. `domain_id` never hands out domain 0, which caching mode reserves,
  and `next_did` starts at 1. `attach` ends in `invalidate_all`, a global context-cache and IOTLB
  invalidation, on which QEMU's `vtd_context_global_invalidate` and `vtd_iotlb_global_invalidate`
  replay every mapping.

## The journey

1. **Bring-up needs no link.** Probe, the mailbox handshake, `GET_VF_RESOURCES`, the MAC address
   (assigned, or chosen at random and sent by `ADD_ETH_ADDR`), queue configuration, receive-side
   scaling and enabled rings all complete with the port uncabled. The log names the device id, the
   negotiated version and flags, the queue count, the MAC address and who chose it, and link down.
2. **Traffic needs the physical function's port cabled to a local area network.** The guest takes
   a DHCP lease and measures a transfer from a host on that network, as milestone 494's exit
   criterion 2 does for the I219.
3. **Nobody has tested traffic between two virtual functions with the link down.** The
   controller's internal switch might pass frames between two virtual functions with no cable, and
   step 2 could then run against a second guest. This block does not assume it works. The run
   sets the virtual function's link state to enabled from the host with `ip link ... vf N state
   enable`, observes the link the guest reports, and records whether frames then pass.

## Gating

Bench steps never block merges.

QEMU has no model of this device: `hw/net` at `qemu/qemu@4fc49f4` holds `e1000`, `e1000e`, `igb`
and `igbvf`, and nothing for the 700 or 800 series. So continuous integration covers what runs on a
host, which is most of the crate:

- The virtual channel codec: encode and decode for every operation the driver sends or reads.
  Kani proves each decoder total, one harness per message type, each bounded by the largest reply
  that type can carry (for `GET_VF_RESOURCES`, the fixed part plus the virtual station interface
  entries the crate accepts). proptest round-trips every message the driver builds.
- The mailbox and data rings: index arithmetic and the tail update under Kani, each harness with a
  falsification patch, as in `e1000e`.
- A simulated physical function under `#[cfg(test)]` that drives bring-up with an assigned and an
  all-zero MAC address, receive, transmit, link events, both write-back paths, a reset mid-run and
  every refusal path.
- A fuzz target for each mailbox reply, each `VIRTCHNL_OP_EVENT` and each descriptor write-back.
- nife's side builds and lints in CI on x86_64, and its handoff proof runs there.

## Size

An estimate: 3,500 to 5,000 code lines for the crate, a quarter of them the simulated physical
function. OpenBSD does the whole driver in 3,182 lines of C. The ownership shape, the stop and
leak, and the Kani and fuzz layout come from `e1000e_ethernet`; the rings and the mailbox share
nothing with it.

## Doors

Milestone 1196's [rule for
doors](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#open-doors) applies. Each
answer is the maintainer's provisional answer of 2026-12-01 (UTC).

- D1, the crate name: `iavf_ethernet`. §333 (how the Ethernet driver crates are named) takes the
  owner's identifier for the family plus the owner's kind word. Intel's identifier is its driver's
  name, `iavf` (i for Intel, then AVF), kept whole as in `e1000e_ethernet`, `igb_ethernet` and
  `igc_ethernet`. The item that lists the supported devices carries `#[doc(alias = "avf")]` and
  `#[doc(alias = "virtchnl")]`, since rustdoc refuses an alias on a crate root. The name was free
  on crates.io and in partsfoundry on 2026-12-01 (UTC). The repository takes it, and the release
  review rechecks it before publication.
- D2, the first scope: base mode, with receive-side scaling and the write-back plan. Each further
  offload is a negotiated capability the driver can add without changing what it already sends.
- D3, the frame interface: 1201's provisional call A, no stack trait in version 0.1.
- D4, nife's side: in this milestone, after step 1 of 1062. The bench run is the only end-to-end
  test this device has, and a crate with no consumer cannot reach it.

## Dependencies

- Milestone 1062, step 1, for the shape of nife's side.
- Milestone 1129 (the combine review), for the DMA region and register access rows.
- Milestone 1201, for the shared `Link` and the frame interface.
- Decision 329 (one error convention for the library crates), option A.
- Decision 333, for D1.

Effort: L. A bench machine, and a cable for step 2.

## Done when

1. After the architect clears its review, a partsfoundry repository holds the crate, with the
   notice of each permissive source it follows.
2. The simulated physical function tests everything the Gating list names. Kani proves each
   message decoder and the ring arithmetic, with a falsification patch per harness, and every word
   the physical function or device writes has a fuzz target.
3. nife carries the find function, the register window, the handoff, the spawn and the transport,
   confined by the IOMMU on x86_64, and refuses a virtual function no IOMMU confines.
4. On the bench, journey step 1, logged and committed to nife's `bench/`.
5. On the bench, journey step 2, logged the same way, with step 3 recorded as found.
6. Doors D1 to D4 each carry a ruling or a provisional answer.

No tag and no publish: each needs its own go.

## Index row

nife drives an Intel Ethernet virtual function through Intel's published adaptive virtual function
interface. One driver covers the X710, XL710, X722 and E810 and any guest handed one of their
virtual functions, with the host's driver between nife and the firmware.
