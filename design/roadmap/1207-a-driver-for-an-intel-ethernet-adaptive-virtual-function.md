---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1129
decision_dependencies: 329, 333
machine_requirements: an IOMMU host with an Intel 700-series or 800-series controller that offers SR-IOV, a hypervisor that passes a virtual function to a guest by VFIO behind a virtual IOMMU, and the physical function's port cabled to a local area network for the traffic steps
specific_machine: none (a maintainer's server; unit-specific details are kept off-tree by the maintainers)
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
prior art, and two of them carry permissive licenses a crate could follow.

## What it is

Two pieces, split the way milestone 494 split `e1000e`:

- A `no_std`, sans-I/O crate in partsfoundry, in [the shape the five network-driver crates
  share](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#the-shape-the-five-crates-share):
  it owns its DMA region by value, reaches registers only through a caller's trait, allocates
  nothing, and holds every computed thing. It holds the virtual channel message codec, the
  mailbox (admin queue) descriptor ring, the transmit and receive descriptor formats and ring
  logic. It also holds the bring-up state machine, the `link` module and the stop that leaks the region when the
  function does not confirm it has stopped.
- nife's side: a transport presenting smoltcp's `phy::Device` inside `net_stack`, as
  `e1000e_transport` does, and a spawn that grants the process the function's register pages and a
  confined DMA region. Under milestone 1062 (the device control planes leave the kernel) the
  kernel keeps only the confinement: it binds the function's requester id to the region and grants
  the pages. The driver polls, as `e1000e` does, so the spawn grants no interrupt.

Bring-up, read from Linux's `iavf_virtchnl.c` and `include/linux/net/intel/virtchnl.h` at
`torvalds/linux@693c2e0`:

1. Wait for the function's reset to finish (`VFGEN_RSTAT` at `0x8800`).
2. Set up the mailbox: the transmit side at `VF_ATQBAL1` (`0x7c00`) and the receive side at
   `VF_ARQBAL1` (`0x6c00`).
3. `VIRTCHNL_OP_VERSION` (1.1), then `VIRTCHNL_OP_GET_VF_RESOURCES`, which answers with the
   capability flags, the queue count and the MAC address the physical function assigned.
4. `VIRTCHNL_OP_CONFIG_VSI_QUEUES` carries each ring's bus address (`dma_ring_addr`) to the
   physical function, which programs the queue context; then `VIRTCHNL_OP_ENABLE_QUEUES`.
5. Frames move by writing the tail registers, `QTX_TAIL1(q)` at `0x0000 + 4q` and `QRX_TAIL1(q)`
   at `0x2000 + 4q`.
6. Link changes arrive as `VIRTCHNL_OP_EVENT` messages on the receive side of the mailbox.

The driver asks for base mode first: Linux's `iavf` documentation lists four queue pairs and the
mailbox as the features every adaptive virtual function offers. Receive-side scaling, VLAN
offloads, flow director and the 800 series' flexible descriptors are later work, and the driver
runs without them.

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

### The X722 is not a full stand-in for the X710 on the physical-function route

The bench card is an X722, integrated in an Intel chipset. Linux's `i40e` treats it differently
from the X710 in ways a physical-function driver would inherit. In `i40e_adminq.c`, the
`I40E_MAC_X722` case sets `I40E_HW_CAP_RSS_AQ`, `I40E_HW_CAP_NVM_READ_REQUIRES_LOCK` and
`I40E_HW_CAP_AQ_SRCTL_ACCESS_ENABLE`, among others. With `RSS_AQ` set, `i40e_config_rss` in
`i40e_main.c` writes the receive-side-scaling key and lookup table through admin-queue commands
(`i40e_config_rss_aq`) instead of register writes (`i40e_config_rss_reg`). A physical-function
driver proved on the X722 would leave those X710 paths untested.

The virtual function hides the difference. A virtual function that negotiates
`VIRTCHNL_VF_OFFLOAD_RSS_PF` sets the key and table by virtual channel message on both parts, and
the physical-function driver picks the admin-queue or register path behind it
(`i40e_vc_get_vf_resources_msg` in `i40e_virtchnl_pf.c`). The one visible difference is the device
id, `0x37cd` against `0x154c`.

### A wedged physical function can cost the host a reboot

The X722 is part of the chipset, so nobody can reseat or power-cycle it alone. If the physical
function wedges past a function-level reset, recovery is a reboot of the host, which stops every
virtual machine on it. A physical-function driver under development is the likeliest thing to
wedge it. A virtual-function driver leaves the physical function to the host's mature driver.

## Prior art, and where nife differs

| source | revision | file | lines | license |
|---|---|---|---|---|
| Intel | revision 1.0, February 2018, order number 336311-002 | [Adaptive Virtual Function Hardware Architecture Specification](https://www.intel.com/content/dam/www/public/us/en/documents/product-specifications/ethernet-adaptive-virtual-function-hardware-spec.pdf) | not counted | Intel's terms |
| Linux | `torvalds/linux@693c2e0` | [`drivers/net/ethernet/intel/iavf/`](https://github.com/torvalds/linux/tree/693c2e04e3f1d4c59af236e1211b7b8cb165a790/drivers/net/ethernet/intel/iavf), [`include/linux/net/intel/virtchnl.h`](https://github.com/torvalds/linux/blob/693c2e04e3f1d4c59af236e1211b7b8cb165a790/include/linux/net/intel/virtchnl.h); [documentation](https://docs.kernel.org/networking/device_drivers/ethernet/intel/iavf.html) | 11,176 in `iavf_main.c`, `iavf_virtchnl.c` and `iavf_txrx.c`; 1,944 in `virtchnl.h` | GPL-2.0 |
| FreeBSD | `freebsd/freebsd-src@6c5783d` | [`sys/dev/iavf/`](https://github.com/freebsd/freebsd-src/tree/6c5783d83c95a51d0b2845c3785c08a69d9be87c/sys/dev/iavf); [iavf(4)](https://man.freebsd.org/cgi/man.cgi?query=iavf&sektion=4) | 8,615 in the six main files, `virtchnl.h` 990 of them | BSD-3-Clause (Intel) |
| OpenBSD | `openbsd/src@fc3d937` | [`sys/dev/pci/if_iavf.c`](https://github.com/openbsd/src/blob/fc3d937e4fb0751312df9568b02de277bfe844b8/sys/dev/pci/if_iavf.c) | 3,182 | BSD-3-Clause (Intel) and ISC |
| NetBSD | `NetBSD/src@30dc056` | `sys/dev/pci/if_iavf.c` | 5,376 | as OpenBSD's, from which it descends |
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
  first virtual-function driver, as `e1000e` does.

## The bench

The bench is a virtual function of a chipset-integrated X722 on a maintainer's server, passed by
VFIO into a bench virtual machine that boots nife. Unit-specific details are kept off-tree by the
maintainers. What the bench run needs, in general terms:

- The host's IOMMU is on, with interrupt remapping, and the X722's function sits in an IOMMU group
  of its own.
- The physical function offers SR-IOV and advertises function-level reset, so the host can create
  a virtual function, hand it to the guest and reset it between runs.
- For nife to confine the function inside the guest, the hypervisor presents a virtual IOMMU.
  QEMU's `intel-iommu` refuses device assignment without `caching-mode=on`
  (`hw/i386/intel_iommu.c` at `qemu/qemu@4fc49f4`, nife's QEMU 11.1.2). With caching mode the
  guest must invalidate the IOTLB after mapping a page that was not present, and nife's
  `kernel/src/arch/x86_64/iommu.rs` (nife `main` at `f4778fe2e`) names no caching-mode bit.
  A lane checks whether its invalidation already covers that case before the first bench boot.

## The journey

1. **Bring-up needs no link.** Probe, the mailbox handshake, `GET_VF_RESOURCES`, queue
   configuration and enabled rings all complete with the physical function's port uncabled. The
   run's log names the device id, the negotiated version and capability flags, the queue count and
   the MAC address the physical function assigned, and reports link down.
2. **Traffic needs the physical function's port cabled to a local area network.** It is not cabled
   today. With a cable, the guest takes a DHCP lease from the network and measures a transfer from
   a host on it, as milestone 494's exit criterion 2 does for the I219.
3. **Nobody has tested traffic between two virtual functions with the link down.** The X722's
   internal switch might pass frames between two virtual functions on the same physical function
   with no cable. Step 2's lease and transfer could then run against a second guest. This
   block does not assume it works. Linux's `ip link ... vf N state enable` forces a virtual function's reported link up (recalled, not read); whether frames then
   pass is what the run would find.

## Gating

Bench steps never block merges.

QEMU has no model of this device. `hw/net` at `qemu/qemu@4fc49f4` holds `e1000`, `e1000e`, `igb`
and `igbvf`, and nothing for the 700 or 800 series. So unlike 494, no QEMU gate exercises the
driver end to end, and continuous integration covers what can run on a host, which is most of the
crate. 494 put every computed thing in a crate tested against a simulated device and kept only the
spawn and the transport in nife; this block makes the same split:

- The virtual channel message codec: encode and decode for every operation the driver sends or
  reads, version negotiation and the capability flags. Kani proves the decoders total over any
  reply up to the mailbox buffer size; proptest round-trips every message the driver builds.
- The mailbox descriptor ring and the transmit and receive rings: index arithmetic and the tail
  update under Kani, each harness with a falsification patch, as in `e1000e`.
- A simulated physical function under `#[cfg(test)]` that answers the mailbox and moves frames,
  driving bring-up, receive, transmit, link events, a function reset mid-run and every refusal
  path.
- A fuzz target for every word the physical function or the device writes: each mailbox reply,
  each `VIRTCHNL_OP_EVENT`, and each descriptor write-back.
- nife's side builds and lints in CI on x86_64; its spawn has nothing to run against until the
  bench.

## Size

An estimate, not a measurement: 3,500 to 5,000 code lines for the crate, of which the simulated
physical function is about a quarter. OpenBSD does the whole driver in 3,182 lines of C, attach
and interface glue included. The ownership shape, the stop and leak, the `link` module and the
Kani and fuzz layout come from `e1000e_ethernet` (§333's name for `e1000e`); the ring format and the
mailbox share nothing with it.

## Open doors

The architect has ruled none of these. The [rule for
doors](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#open-doors) of milestone 1196 (a
virtio-net driver crate that lays out its own queues) applies.

- D1, the crate name. Provisional: `ethernet_adaptive_virtual_function`. Under §333 (how the
  Ethernet driver crates are named) door 1, a crate takes the owner's identifier for the family,
  spelled out under the acronym rules. It leaves out the company and adds the owner's kind word
  where the identifier lacks it. Intel names this interface the Intel Ethernet Adaptive Virtual
  Function, and Linux's driver `iavf` takes that phrase's initials. People speak the expansion. (Linux's
  and FreeBSD's documentation title their drivers with it.) So §154 (the acronym test is whether the phrase is spoken) spells it
  out, and leaving out the company gives `ethernet_adaptive_virtual_function`, with "Ethernet"
  already in Intel's word order as in `designware_ethernet_quality_of_service`. The crate carries
  `#[doc(alias = "iavf")]`, `#[doc(alias = "avf")]` and `#[doc(alias = "virtchnl")]`. The
  alternative reads Intel's driver name as an opaque identifier the way §333 keeps `igb` and
  `igc`: `iavf_ethernet`. Both names were free on crates.io on 2026-12-01 (UTC), and partsfoundry
  has neither. A one-way door at first publication; the repository takes the crate's name.
- D2, base mode only at first, or receive-side scaling and the 800 series' flexible descriptors
  from the start. Recommended: base mode; each offload is a negotiated capability the driver can
  add later without changing what it already sends.
- D3, the frame interface, as in 1196's D5; one ruling covers all the network-driver crates.
- D4, whether nife's transport and spawn are this milestone or a later adoption milestone, as the
  five crates of 1196 to 1200 leave adoption for later. Recommended: this milestone, because the
  bench run is the only end-to-end test this device has, and a crate with no consumer cannot
  reach it.

## Dependencies

- Milestone 1129 (the combine review), for the shared pieces the network-driver crates take.
- Decision 329 (one error convention for the library crates), option A.
- Decision 333 (how the Ethernet driver crates are named), for D1.

Effort: L. A bench machine, and a cable for step 2.

## Done when

1. After the architect clears its review, a partsfoundry repository holds the crate, with the
   notice of each permissive source it follows.
2. The simulated physical function tests bring-up, receive, transmit, link events, a reset and
   every refusal path. Kani proves the message decoders and the ring arithmetic, with a
   falsification patch per harness. Every word the physical function or device writes has a fuzz
   target.
3. nife carries the transport and the spawn, confined by the IOMMU on x86_64, and refuses a
   virtual function no IOMMU confines, as it refuses an unconfined xHCI controller.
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
