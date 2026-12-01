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
call `virtchnl`. The driver probes the function, talks over its mailbox to the host's
physical-function driver, and sets up its queues and rings. It then takes a DHCP lease and a
measured transfer, with its DMA confined by the IOMMU the way milestone 494 (a driver for the network card a
PC actually has) confines `e1000e`.

One driver then covers every part that presents this interface. Linux's `iavf` claims four device
ids (`drivers/net/ethernet/intel/iavf/iavf_devids.h`): the 700-series virtual function `0x154c`
(X710, XL710 and their siblings) and its Hyper-V variant `0x1571`. It also claims the X722's own
virtual function `0x37cd` and the adaptive virtual function `0x1889`, which the 800 series (E810)
presents. Any hypervisor or cloud instance that hands one of these functions to a guest is the
same target. This block has not measured how many clouds do so.

Reuse: none exists in Rust. crates.io searched on 2026-12-01 (UTC) for `iavf`, `virtchnl`, `i40e`,
`sr-iov` and "adaptive virtual function" returned no driver; Redox has none. The C drivers below are
prior art, and two of them carry permissive licenses a crate could follow. The link report is
milestone 1201's shared `Link` (the shared network-driver pieces).

## What it is

Two pieces, split the way milestone 494 split `e1000e`:

- A `no_std`, sans-I/O crate in partsfoundry, in [the shape the five network-driver crates
  share](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#the-shape-the-five-crates-share):
  it owns its DMA region by value, reaches registers only through a caller's trait, allocates
  nothing, and holds every computed thing. It holds the virtual channel message codec, the
  mailbox (admin queue) descriptor ring, the transmit and receive descriptor formats and ring
  logic. It also holds the bring-up state machine and the stop that leaks the region when the
  function does not confirm it has stopped. It reports the link as 1201's `Link`.
- nife's side, in the shape step 1 of milestone 1062 (the device control planes leave the kernel)
  gives `e1000e` and milestone 242 (xHCI) gives USB. The kernel finds the function, draws its
  register window, confines its DMA and hands it to a userspace process; it refuses to start the
  driver when the IOMMU does not confine the function. The process runs the crate, and a
  transport presents smoltcp's `phy::Device` inside `net_stack`, as `e1000e_transport` does.
  "nife's side" below lists the kernel work.

Bring-up, read from Linux's `iavf_virtchnl.c` and `include/linux/net/intel/virtchnl.h` at
`torvalds/linux@693c2e0`:

1. Wait for the function's reset to finish (`VFGEN_RSTAT` at `0x8800`).
2. Set up the mailbox: the transmit side at `VF_ATQBAL1` (`0x7c00`) and the receive side at
   `VF_ARQBAL1` (`0x6c00`).
3. `VIRTCHNL_OP_VERSION` (1.1), then `VIRTCHNL_OP_GET_VF_RESOURCES`, which answers with the
   capability flags, the queue count and a MAC address.
4. Choose the MAC address. Linux's physical-function driver zeroes the address it reports unless
   an administrator set one (`i40e_vc_get_vf_resources_msg` in `i40e_virtchnl_pf.c`, lines
   2224 to 2234). On an all-zero address the driver picks a random locally administered one, as
   Linux's `iavf` (`iavf_main.c`, lines 2827 to 2830) and OpenBSD (`if_iavf.c`, lines 1050 to
   1053) do. Either way it then sends `VIRTCHNL_OP_ADD_ETH_ADDR`, so the physical function's
   filter passes frames to that address (`iavf_virtchnl.c`, line 623; OpenBSD's `iavf_iff`,
   lines 1619 to 1623).
5. `VIRTCHNL_OP_CONFIG_VSI_QUEUES` carries each ring's bus address (`dma_ring_addr`) to the
   physical function, which programs the queue context. `VIRTCHNL_OP_CONFIG_IRQ_MAP` maps the
   queues to a vector for the write-back plan below, and the receive-side scaling key and table
   follow. Then `VIRTCHNL_OP_ENABLE_QUEUES`.
6. Frames move by writing the tail registers, `QTX_TAIL1(q)` at `0x0000 + 4q` and `QRX_TAIL1(q)`
   at `0x2000 + 4q`.
7. Link changes arrive as `VIRTCHNL_OP_EVENT` messages on the receive side of the mailbox. With
   `VIRTCHNL_VF_CAP_ADV_LINK_SPEED` negotiated, the event carries the speed in Mbit/s as a `u32`
   (`virtchnl.h`, line 1134), which 1201's `Option<MegabitsPerSecond>` under its door E2 option A
   holds as it stands. The event carries no duplex.

### Base mode

The driver asks for base mode first. Linux's `iavf` documentation (`iavf.rst`, lines 95 to 114, receive-side scaling at line 108)
lists what every adaptive virtual function offers: four queue pairs, the mailbox, descriptor
write-back and receive-side scaling with a 64-entry indirection table and key, configured through
the physical function. Base mode here includes receive-side scaling and the write-back plan. VLAN
offloads, flow director and the 800 series' flexible descriptors are later work, and the driver
runs without them.

The write-back plan. The hardware writes transmit completions back in groups of four, so a
poller can wait on up to three finished descriptors that never come back (`WB_STRIDE` and the
check in `iavf_txrx.c`, lines 331 to 343). A poller needs one of two ways to force the
write-back, and both act through a vector, which is why step 5 sends `CONFIG_IRQ_MAP`:

- Write-back on the interrupt throttle timer, `VIRTCHNL_VF_OFFLOAD_WB_ON_ITR`, which writes back
  with interrupts left disabled (`iavf_enable_wb_on_itr`, `iavf_txrx.c`, line 375). Linux's `i40e`
  sets the capability on the X722 alone (`i40e_adminq.c`, line 516), and the physical function
  grants the flag only where it is set (`i40e_virtchnl_pf.c`, lines 2201 to 2204).
- A software interrupt on the vector (`iavf_force_wb`, `iavf_txrx.c`, line 157), which the X710 and
  its siblings need. It also enables the vector's interrupt, so the driver either takes that
  interrupt or masks the vector's MSI-X entry; the build settles which, against the simulated
  physical function.

A bench on an X722 negotiates write-back on the timer and does not exercise the X710's path. The
simulated physical function covers that path, and a run on an X710 or an E810 confirms it.

## Why a virtual function, and not a physical-function driver for the X710 family

A physical-function driver is the other route: an `i40e` port for the 700 series. This block
recommends the virtual function, for three reasons, and states the cost of each.

### The physical-function driver contains a bug in nife's driver

A virtual function cannot issue admin-queue commands to the firmware. It sends virtual channel
messages over its mailbox, and the host's physical-function driver reads each one, checks it and
acts for it (Linux's `i40e_virtchnl_pf.c`, `ice`'s equivalent). A malformed queue configuration
from nife reaches a driver that refuses it, not the firmware. Two IOMMUs confine the function's DMA: the host's IOMMU holds it to the guest's memory, and nife's IOMMU holds it to its own region.

The caveat: the host's physical-function driver sits in that path and must stay healthy. A bug or
a hang there takes the virtual function's link with it, and nife cannot repair it from inside the
guest. The containment moves the risk to code nife does not own; it does not remove it.

### A chipset-integrated part is not a full stand-in for the X710 on the physical-function route

A chipset-integrated part such as the X722 differs from the X710 in ways a physical-function
driver would inherit. In `i40e_adminq.c`, the `I40E_MAC_X722` case sets `I40E_HW_CAP_RSS_AQ`,
`I40E_HW_CAP_NVM_READ_REQUIRES_LOCK`, `I40E_HW_CAP_AQ_SRCTL_ACCESS_ENABLE` and
`I40E_HW_CAP_WB_ON_ITR`, among others. With `RSS_AQ` set, `i40e_config_rss` in `i40e_main.c`
writes the receive-side-scaling key and lookup table through admin-queue commands
(`i40e_config_rss_aq`) instead of register writes (`i40e_config_rss_reg`). A physical-function
driver proved on the X722 would leave those X710 paths untested.

The virtual function hides most of that difference. A virtual function that negotiates
`VIRTCHNL_VF_OFFLOAD_RSS_PF` sends the key and table as virtual channel messages on both parts.
The physical function's `i40e_vc_config_rss_key` and `i40e_vc_config_rss_lut`
(`i40e_virtchnl_pf.c`, lines 3422 and 3459) pass them to `i40e_config_rss`, which picks the
admin-queue or register path. It does not hide all of it: the flags the physical function grants
in `i40e_vc_get_vf_resources_msg` still differ by part. `WB_ON_ITR`, `ENCAP_CSUM`,
`RSS_PCTYPE_V2` and `RSS_AQ` each depend on a capability the X722 sets and the X710 may not.

### A wedged physical function can cost the host a reboot

A chipset-integrated part such as the X722 cannot be reseated or power-cycled alone. If its
physical function wedges past a function-level reset, recovery is a reboot of the host, which
stops every virtual machine on it. A physical-function driver under development is the likeliest
thing to wedge it. A virtual-function driver leaves the physical function to the host's mature
driver.

## Prior art, and where nife differs

| source | revision | file | lines | license |
|---|---|---|---|---|
| Intel | revision 1.0, February 2018, order number 336311-002 | [Adaptive Virtual Function Hardware Architecture Specification](https://www.intel.com/content/dam/www/public/us/en/documents/product-specifications/ethernet-adaptive-virtual-function-hardware-spec.pdf) | not counted | Intel's terms |
| Linux | `torvalds/linux@693c2e0` | [`drivers/net/ethernet/intel/iavf/`](https://github.com/torvalds/linux/tree/693c2e04e3f1d4c59af236e1211b7b8cb165a790/drivers/net/ethernet/intel/iavf), [`include/linux/net/intel/virtchnl.h`](https://github.com/torvalds/linux/blob/693c2e04e3f1d4c59af236e1211b7b8cb165a790/include/linux/net/intel/virtchnl.h); [documentation](https://docs.kernel.org/networking/device_drivers/ethernet/intel/iavf.html) | 11,176 in `iavf_main.c`, `iavf_virtchnl.c` and `iavf_txrx.c`; 1,944 in `virtchnl.h` | GPL-2.0 |
| FreeBSD | `freebsd/freebsd-src@6c5783d` | [`sys/dev/iavf/`](https://github.com/freebsd/freebsd-src/tree/6c5783d83c95a51d0b2845c3785c08a69d9be87c/sys/dev/iavf); [iavf(4)](https://man.freebsd.org/cgi/man.cgi?query=iavf&sektion=4) | 8,615 in `if_iavf_iflib.c`, `iavf_lib.c`, `iavf_vc_common.c`, `iavf_adminq.c`, `iavf_txrx_iflib.c` and `virtchnl.h`, the last 990 of them | BSD-3-Clause (Intel) |
| OpenBSD | `openbsd/src@fc3d937` | [`sys/dev/pci/if_iavf.c`](https://github.com/openbsd/src/blob/fc3d937e4fb0751312df9568b02de277bfe844b8/sys/dev/pci/if_iavf.c) | 3,182 | BSD-3-Clause (Intel) and ISC |
| NetBSD | `NetBSD/src@30dc056` | `sys/dev/pci/if_iavf.c` | 5,376 | OpenBSD's two notices, from which it descends, and a BSD-2-Clause notice of Internet Initiative Japan |
| DPDK | `DPDK/dpdk@ddb3b0c` | [`drivers/net/intel/iavf/`](https://github.com/DPDK/dpdk/tree/ddb3b0c47d172d951b1b3660e8acd754a6a92eb0/drivers/net/intel/iavf); [guide](https://doc.dpdk.org/guides/nics/intel_vf.html) | 11,271 in `iavf_ethdev.c`, `iavf_vchnl.c` and `iavf_rxtx.c` | BSD-3-Clause |

Intel's specification is the source the crate would follow first. Its PDF refused an automated
fetch on 2026-12-01 (UTC), so this block read its cover and revision history through a search
index and nothing of its body; every register fact above is from the drivers. FreeBSD's `iavf`
is Intel's own code under BSD-3-Clause, and OpenBSD's `if_iavf.c` is the smallest whole driver.
Under the permissive-source notice rule the crate carries the notice of whichever it follows, and
cites OpenBSD's spelling first for register names. Linux and its GPL `virtchnl.h` give facts read
and cited, not followed.

How nife differs:

- **Every one of them allocates.** Linux, FreeBSD and OpenBSD allocate rings and mailbox buffers
  through their kernels' DMA interfaces, and DPDK through its huge-page allocator. The crate takes
  one region from the caller and lays out the mailbox, rings and buffers inside it.
- **The crate trusts no reply from the physical function.** A guest already trusts its host with
  its secrets, but a buggy or newer physical-function driver can still send a reply the crate does
  not expect. A total parser decodes every reply, and fuzzing and Kani cover that parser.
  This block did not audit how the drivers above check a reply's lengths and counts.
- **A message aims the rings, not a register.** On `e1000e` the ring base registers share a
  page with the tail registers, so the IOMMU is the whole of the confinement (milestone 494).
  Here the ring addresses travel in `CONFIG_VSI_QUEUES`, so whoever holds the mailbox can aim the
  rings anywhere, and the IOMMU is again the whole of the confinement. That is the same argument
  as 494's, reached by a different path.
- **It polls.** The kernel drivers above take MSI-X interrupts. DPDK's polls, and so does nife's
  first virtual-function driver, as `e1000e` does, with the write-back plan of base mode.

## Shared code instead of a per-crate copy

Against [the shared list in 1196](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#shared-code-instead-of-a-per-crate-copy)
and milestone 1201 (the shared network-driver pieces), which settles the first two items, this
crate brings:

- PHY registers: none. The physical function owns the PHY, and the virtual function never reads a
  clause 22 register, so 1201's PHY crate does not apply.
- Link vocabulary: 1201's `Link`, from its link crate. The speed arrives in Mbit/s (bring-up step
  7). The crate defines no `link` module of its own.
- DMA region and register access: 1129's rows, as every sibling takes them, and the shared DMA
  region trait of milestone 1206 if it exists when the crate starts.
- Frame interface: 1201's provisional call A, no stack trait; the crate keeps the inherent
  data-plane shape the sibling drivers share, and nife adapts it.

Kept in this crate: the virtual channel codec, the mailbox and the data rings, the bring-up state
machine and the simulated physical function. Nothing in the 700 series' descriptor format is
shared with `e1000e_ethernet`.

## nife's side

Milestone 1062 is PARTIAL. Its step 1 moves `e1000e` to the xHCI shape, in which the kernel finds
and confines a device and a userspace process drives it. This driver arrives in that shape from
the start, so its nife side follows step 1 and is part of this milestone (door D4). It mirrors
what `kernel/src/extensible_host_controller_interface.rs` does for xHCI:

- A find function in `kernel/src/pci.rs` that matches the four device ids, as
  `find_xhci_device` matches the xHCI class code.
- A register window over BAR0, drawn by a function in `driver_process_contract`, that withholds
  any page the MSI-X table or pending-bit array shares.
- A refusal when the IOMMU does not confine the function's requester id, as xHCI's
  `Absent::Unconfined` refuses, checked before any DMA is allocated.
- The handoff: a `driver_process_contract` module (name provisional) carrying the DMA region's
  address and page count and the register window, with its round-trip proof and falsification
  patch, as the xHCI handoff has.
- The spawn, which grants the process its register pages and the confined region, and the
  transport in `net_stack`.

Milestone 1064 (PCI enumeration leaves the kernel) moves the find function out of the kernel
later, with every other device's.

## The bench

The bench is a virtual function passed by VFIO into a virtual machine that boots nife.
Unit-specific details are kept off-tree by the maintainers. What the bench run needs, in general
terms:

- The host's IOMMU is on, with interrupt remapping, and the controller's function sits in an IOMMU
  group of its own.
- The physical function offers SR-IOV and advertises function-level reset, so the host can create
  a virtual function, hand it to the guest and reset it between runs.
- For nife to confine the function inside the guest, the hypervisor presents a virtual IOMMU.
  QEMU's `intel-iommu` refuses device assignment without `caching-mode=on`
  (`hw/i386/intel_iommu.c` at `qemu/qemu@4fc49f4`, nife's QEMU 11.1.2). nife's
  `kernel/src/arch/x86_64/iommu.rs` (nife `main` at `f4778fe2e`) already meets what caching mode
  asks of a guest. It never hands out domain 0, which caching mode reserves: `domain_id` skips it
  (line 292) and `next_did` starts at 1 (line 626). And `attach` ends in `invalidate_all` (line
  1278), a global context-cache and IOTLB invalidation, on which QEMU replays every mapping
  (`vtd_context_global_invalidate` at line 2297 and `vtd_iotlb_global_invalidate` at line 2450 of
  `intel_iommu.c`).

## The journey

1. **Bring-up needs no link.** Probe, the mailbox handshake, `GET_VF_RESOURCES`, the MAC address
   (the one the physical function assigned, or a random locally administered one sent by
   `ADD_ETH_ADDR` when it assigned none), queue configuration, receive-side scaling and enabled
   rings all complete with the physical function's port uncabled. The run's log names the device
   id, the negotiated version and capability flags, the queue count, the MAC address and whether
   the driver chose it, and reports link down.
2. **Traffic needs the physical function's port cabled to a local area network.** With a cable,
   the guest takes a DHCP lease from the network and measures a transfer from a host on it, as
   milestone 494's exit criterion 2 does for the I219.
3. **Nobody has tested traffic between two virtual functions with the link down.** The
   controller's internal switch might pass frames between two virtual functions on the same
   physical function with no cable. Step 2's lease and transfer could then run against a second
   guest. This block does not assume it works. Linux's `ip link ... vf N state enable` forces a
   virtual function's reported link up regardless of the physical link
   (`i40e_ndo_set_vf_link_state`, `i40e_virtchnl_pf.c`, line 4792); whether frames then pass is
   what the run would find.

## Gating

Bench steps never block merges.

QEMU has no model of this device. `hw/net` at `qemu/qemu@4fc49f4` holds `e1000`, `e1000e`, `igb`
and `igbvf`, and nothing for the 700 or 800 series. So unlike 494, no QEMU gate exercises the
driver end to end, and continuous integration covers what can run on a host, which is most of the
crate. 494 put every computed thing in a crate tested against a simulated device and kept only the
spawn and the transport in nife; this block makes the same split:

- The virtual channel message codec: encode and decode for every operation the driver sends or
  reads, version negotiation and the capability flags. Kani proves each decoder total over any
  reply, with one harness per message type, each bounded by the largest reply that type can carry
  (for `GET_VF_RESOURCES`, the fixed part plus the virtual station interface entries the crate
  accepts). proptest round-trips every message the driver builds.
- The mailbox descriptor ring and the transmit and receive rings: index arithmetic and the tail
  update under Kani, each harness with a falsification patch, as in `e1000e`.
- A simulated physical function under `#[cfg(test)]` that answers the mailbox and moves frames,
  driving bring-up (with an assigned and with an all-zero MAC address), receive, transmit, link
  events, both write-back paths, a function reset mid-run and every refusal path.
- A fuzz target for every word the physical function or the device writes: each mailbox reply,
  each `VIRTCHNL_OP_EVENT`, and each descriptor write-back.
- nife's side builds and lints in CI on x86_64, and its handoff carries its proof there; its spawn
  has nothing to run against until the bench.

## Size

An estimate, not a measurement: 3,500 to 5,000 code lines for the crate, of which the simulated
physical function is about a quarter. OpenBSD does the whole driver in 3,182 lines of C, attach
and interface glue included. The ownership shape, the stop and leak, and the Kani and fuzz layout
come from `e1000e_ethernet` (§333's name for `e1000e`); the ring format and the mailbox share
nothing with it.

## Doors

Milestone 1196's [rule for doors](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#open-doors)
(a virtio-net driver crate that lays out its own queues) applies. Each answer below is the
maintainer's provisional answer of 2026-12-01 (UTC).

- D1, the crate name: `iavf_ethernet`. §333 (how the Ethernet driver crates are named) door 1
  takes the owner's identifier for the family and adds the owner's kind word. Intel's identifier
  is its driver's name, `iavf`, kept whole as `e1000e_ethernet`, `igb_ethernet` and
  `igc_ethernet` keep theirs. The name is i for Intel plus AVF, so it is not an acronym of a
  spoken phrase to spell out. The item that lists the supported devices carries
  `#[doc(alias = "avf")]` and `#[doc(alias = "virtchnl")]`, since rustdoc refuses an alias on a
  crate root (§333). The name was free on crates.io and in partsfoundry on 2026-12-01 (UTC). The
  repository takes the crate's name, and the release review rechecks it before publication.
- D2, the scope at first: base mode, with receive-side scaling and the write-back plan. Each
  further offload is a negotiated capability the driver can add later without changing what it
  already sends.
- D3, the frame interface: 1201's provisional call A, no stack trait in version 0.1, as for every
  network-driver crate.
- D4, nife's side: part of this milestone, sequenced after step 1 of milestone 1062, because the
  bench run is the only end-to-end test this device has, and a crate with no consumer cannot reach
  it.

## Dependencies

- Milestone 1062 (the device control planes leave the kernel), step 1, for the shape nife's side
  takes. Milestone 1064 (PCI enumeration leaves the kernel) follows it and does not block this
  one.
- Milestone 1129 (the combine review), for the DMA region and register access rows.
- Milestone 1201 (the shared network-driver pieces), for the shared `Link` and the frame interface.
- Decision 329 (one error convention for the library crates), option A.
- Decision 333 (how the Ethernet driver crates are named), for D1.

Effort: L. A bench machine, and a cable for step 2.

## Done when

1. After the architect clears its review, a partsfoundry repository holds the crate, with the
   notice of each permissive source it follows.
2. The simulated physical function tests bring-up, both MAC address cases, receive-side scaling,
   receive, transmit, both write-back paths, link events, a reset and every refusal path. Kani
   proves each message decoder and the ring arithmetic, with a falsification patch per harness.
   Every word the physical function or device writes has a fuzz target.
3. nife carries the find function, the register window, the handoff, the spawn and the transport,
   confined by the IOMMU on x86_64, and refuses a virtual function no IOMMU confines, as it
   refuses an unconfined xHCI controller.
4. On the bench, journey step 1: bring-up with the link down, logged with the device id and
   negotiated capabilities, and committed to nife's `bench/`.
5. On the bench, journey step 2: a DHCP lease and a measured transfer, logged the same way. The log
   records step 3 as found, either way.
6. Doors D1 to D4 each carry a ruling or a provisional answer.

No tag and no publish: each needs its own go.

## Index row

nife drives an Intel Ethernet virtual function through Intel's published adaptive virtual function
interface. One driver covers the X710, XL710, X722 and E810 and any guest handed one of their
virtual functions, with the host's driver between nife and the firmware.
