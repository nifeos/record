---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1129
decision_dependencies: 329
machine_requirements: none
specific_machine: none (QEMU's virtio-net model carries every test)
needs_person: yes
---
# 1196. A virtio-net driver crate that lays out its own queues

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1196-1200-network-driver-crates`.)*

Raised 2026-12-01 (UTC), one of five network driver crates the architect asked for that day
(1196 to 1200). This block is the virtio-net one. The crate lands in partsfoundry first; nife's
starter, grant and pin come after it, in a later milestone of their own.

Why a stranger would want it: every cloud instance and most virtual machines present virtio-net,
and the one maintained Rust driver for it allocates its own memory and touches its registers
itself. A kernel that hands a driver one region and checks every device access has no crate that
fits it today.

Reuse: `virtio-drivers` 0.13.0, read at source and weighed below. Milestone 784 (reuse what the
tree wrote) refused it for nife's mediated path under option D, and this crate differs from it on
four counts. `virtio-queue` (rust-vmm) is the device side and does not apply.

## What the crate is

A `no_std`, sans-I/O driver for a virtio 1.2 network device, with no allocation. It lays out its
own split virtqueues (one receive, one transmit) inside a direct memory access (DMA) region the
caller owns.

## The shape the five crates share

Each of the five crates takes the shape of `partsfoundry/e1000e_ethernet` and
`partsfoundry/designware_ethernet_quality_of_service`, and the other four blocks point here for it:

- a data plane that owns the region by value, through
  `unsafe trait DirectMemoryAccessRegion`, whose `direct_memory_access_bus_address()` returns
  `memory_address_kinds::VirtualDeviceAddress`;
- a register-and-time trait like `Hardware`, so the crate never makes a volatile access;
- a `link` module with the ratified spelled-out `LinkSpeed` variants;
- `StopError` with `into_inner`, and a stop that leaks the region with `mem::forget` when the
  device does not confirm it has stopped;
- a simulator under `#[cfg(test)]`, named `simulator` if the crate ever exports it (ruled
  2026-12-01 UTC);
- Kani harnesses over descriptor and index arithmetic, each with a falsification patch;
- a fuzz target for every word the device writes;
- the crate-workflows template, and no mention of nife in crate text.

Here, the `link` module reads the device's speed field when the device offers
`VIRTIO_NET_F_SPEED_DUPLEX`. The stop counts as confirmed when the status register reads zero after
a reset. The device-written words are the used ring's index and elements, the network header on
receive, and the configuration space fields.

The duplex field's encoding contradicts itself in the virtio specification. Its descriptive text
gives 0x01 for full and 0x00 for half, as FreeBSD's `virtio_net.h` does. Its device-normative text
gives 0x00 for full and 0x01 for half. The crate follows the descriptive text and FreeBSD, and its
documentation names the contradiction (read at oasis-tcs/virtio-spec@bb1dd2e1fe89,
`device-types/net/description.tex`).

The transport is a door (below). Two exist: virtio-mmio, which nife's driver uses today, and modern
virtio-pci, which cloud instances present. Milestone 964 (an aarch64 cloud instance drives its
PCIe devices) names a virtio-net-pci function the booted system does not reach.

## Prior art

| source | revision | file | lines | license |
|---|---|---|---|---|
| FreeBSD | `freebsd/freebsd-src@5321904` | `sys/dev/virtio/network/if_vtnet.c` | 4,952 | BSD-2-Clause |
| OpenBSD | `openbsd/src@d726961` | `sys/dev/pv/if_vio.c` | 2,192 | BSD-2-Clause style |
| Redox | `redox-os/base@3f3e9c8` | `drivers/net/virtio-netd` | 240 | MIT |
| crates.io | `virtio-drivers` 0.13.0 | `src/queue.rs`, `src/device/net/` | 1,293 and about 750 | MIT |

The source this crate follows is the virtio 1.2 specification, sections 2.7 (split virtqueues),
4.1 (PCI), 4.2 (MMIO) and 5.1 (network device). The specification is public and free to read, and
nife's `virtual_io_net_registers.rs` already cites section 4.2.2. The BSD drivers serve as facts
read and cited, not followed, so the crate carries no third notice. If a lane does follow
`if_vtnet.c` closely, the permissive-source notice rule makes it carry the BSD-2-Clause notice.

Linux is no source for this crate, its siblings 1197 to 1200, or milestone 1207 (a driver for an
Intel Ethernet adaptive virtual function), decided 2026-12-02 (UTC). A lane may run Linux beside
a crate as a behavioral cross-check, and reads none of its driver.

### How it differs from `virtio-drivers`

Milestone 784 refused `virtio-drivers` on 2026-10-24 (UTC) because the library lays out its own
queues, while nife's kernel builds every ring through `SETUP_QUEUE` under a validator Kani proves
(decision 23, multi-queue DMA confinement). The keyboard trial measured 11% more per key press and
21% to 56% more on bring-up. This crate lays out its own queues too, so it would not serve that
mediated path either. It serves a different one, the direct grant:

1. `virtio-drivers` allocates through `Hal::dma_alloc`, a static function on a global trait, and
   shares each buffer through `Hal::share`. This crate allocates nothing and takes one region.
2. Its transports touch registers themselves through `safe-mmio`. This crate goes through a
   caller's trait, so a test drives it with no device at all.
3. It carries no Kani proof and no fuzz target. This crate proves its index arithmetic and fuzzes
   every device-written word.
4. Its `VirtIONetRaw` takes caller buffers through `unsafe fn transmit_begin` and
   `unsafe fn receive_begin`. This crate owns its buffers inside the region, so the calls are safe.

Measured 2026-12-01 (UTC) with User-Agent `crate-demand-check`: `virtio-drivers` has 102,380
recent downloads (449,398 total) and 91 reverse dependencies, updated 2026-03-03. Most of the
dependents are teaching kernels and the ArceOS driver layer. That demand is the case for the
crate and also the case against it: a door below asks whether to contribute to `virtio-drivers`
instead.

### Where nife stands

nife's `components/src/virtual_io_net_transport.rs` (292 lines at `nifeos/nife@cb7031566`) drives
virtio-mmio with kernel-laid rings: decision 23 places queue q's rings at `q * 0x200`, with two
queues at most. Its header carries milestone 784's option D reuse line. Decision 332, proposed in
nifeos/record#195 and not ruled, asks whether virtio leaves kernel mediation. Its recommended
option gives the direct grant to every PCI function behind an input-output memory management unit
(IOMMU), and keeps virtio-mmio mediated. The mediated path stays nife's until 332 rules. This
crate does not wait on 332, because a crate stands alone; nife's use of it does.

Milestone 395 (a third program directory) touches this only in its list of what it does not
decide: whether `virtual_io_net_transport` becomes a crate, which milestone 175 (split `user/`) left open. This
block answers that question for the direct path and leaves the mediated transport where it is.

## How it is tested without a board

QEMU 11.1.2 (`qemu/qemu@4fc49f4`, nife's `.qemu-version`) models the device twice:
`hw/virtio/virtio-net-pci.c` over `virtio-pci.c`, and `hw/virtio/virtio-mmio.c` with
`hw/net/virtio-net.c` behind it. A `tests/qemu-smoke` like `e1000e`'s boots a small guest that
brings the device up, sends a frame and receives one. The simulator carries every failure path the
model cannot raise. No bench machine is needed.

## Size, and what comes from `e1000e`

`e1000e` at `partsfoundry/e1000e_ethernet@825c823` holds 7,344 code lines. Its two largest
files are the Sunrise Point sequence (1,494 lines) and its simulator (1,145). A virtio device needs no bring-up sequence beyond the
status handshake, so the estimate is 3,000 to 4,500 code lines: the split virtqueue about 1,000,
two transports about 800, the network layer about 800, and a simulator about 1,000. It takes from
`e1000e` the data plane's ownership shape, the stop and leak logic, the `link` module and the Kani
and fuzz layout. The ring format itself shares nothing.

## Shared code instead of a per-crate copy

Each piece below would come from shared code rather than a copy in each crate. Each is an open
dependency on milestone 1129 (the combine review); none is decided here. This list is the home for
all five blocks, and each of the other four says only what its chip adds.

- The PHY's clause 22 registers and autonegotiation (IEEE 802.3). `e1000e`'s
  `physical_layer_device::registers` and `designware_ethernet`'s `management_data_io.rs` each
  define their own copy today. 1129's table has no row for it yet; these blocks name it as a
  candidate. A virtio network device has no physical layer device (PHY), so it does not apply here.
- The link vocabulary: `LinkSpeed`, duplex and the link report. `e1000e` and
  `designware_ethernet` each define their own `link.rs` today. No 1129 row yet. virtio reports
  speeds past 2.5 gigabits, so a shared enum would need more variants or a raw megabits value.
- The DMA region trait. 1129's row is ruled: each driver keeps its own trait for 0.1.0, and
  milestone 1206 (one direct memory access region trait for the drivers) builds one shared trait in its own crate. A crate would use the shared trait if
  one exists when it starts.
- The register-and-time trait. 1129's register access row holds the shared shape open. virtio's
  configuration space has 8-bit and 16-bit fields, which `e1000e`'s 32-bit `Hardware` does not
  read; a shared shape would have to.
- The frame interface a network stack drives. Prior art is smoltcp's `phy::Device` and
  `embassy-net-driver`'s `Driver`, which has 1,000,432 recent downloads. nife's
  `components/src/nic_device.rs` wraps each transport into a smoltcp `Device` by hand (147 lines).
  No 1129 row yet.

Per crate, never shared: descriptor formats, rings, bring-up sequences and simulators. Here that
means the split virtqueue layout and its proofs (unless D2 below gives virtqueues a crate), the
feature negotiation and the network header.

## Open doors

In all five blocks, each door stays open until the architect rules it or, for a two-way door, the
maintainer records a provisional answer. The architect ruled the crate-name door in each with
[§333 (which convention should the partsfoundry Ethernet driver crates follow)](../decisions/0333-how-the-ethernet-driver-crates-are-named.md).

- D1, the crate name, as §333 ruled it on 2026-12-01 (UTC): `virtual_io_network`, the
  specification's word for the device, with `#[doc(alias = "virtio")]` and
  `#[doc(alias = "virtio-net")]`. The repository takes the crate's name.
- D2, a shared virtqueue crate first. A `virtual_io_queue` crate would serve this crate and later
  block, console and input crates. Against it: one user today, and 1129's rule that a shared shape
  becomes its own crate only by a new name the architect gives.
- D3, the transports. Both in one crate behind a transport trait, or virtio-pci only, since cloud
  instances present it and decision 332 keeps virtio-mmio mediated.
- D4, build or contribute. Contribute a caller-owned region mode to `virtio-drivers` instead. The
  four differences above touch its central `Hal` trait, so the contribution would be large.
- D5, the frame interface. Implement `embassy-net-driver`'s `Driver`, smoltcp's `phy::Device`, or
  neither and leave adapters to the caller. One ruling would cover all five crates.

## Recommended order among the five

First of the five: 1196, then 1199, 1200, 1198 and 1197. It is the only one QEMU tests end to end
with no bench, it has the largest measured demand of the five (102,380 recent downloads for the
nearest crate), and it gives decision 332's direct grant a driver to run.

## Dependencies

- Milestone 1129's shared decisions for the DMA region, register access, link vocabulary and
  frame interface. The crate may start before they rule and follow each as it lands, as
  `e1000e` did.
- Decision 329 (one error convention for the library crates), option A.
- Not a dependency: decision 332. nife's adoption waits on it; the crate does not.

Effort: M for the crate; nife's starter, grant and pin are a separate later milestone.

## Done when

1. A partsfoundry repository holds the crate, built from the crate-workflows template, after the
   architect clears its review.
2. `tests/qemu-smoke` sends and receives a frame through QEMU 11.1.2's virtio-net model on every
   transport the crate carries.
3. Kani proves the ring index and descriptor arithmetic, and each harness has a falsification
   patch that makes it fail.
4. A fuzz target covers every device-written word named above.
5. Doors D1 to D5 each carry a ruling or a provisional answer.

No tag and no publish: each needs its own go.

## Index row

A `no_std`, sans-I/O virtio-net driver crate that lays out its own queues in a region the caller
owns, tested on QEMU's model, for the direct grant decision 332 proposes; the mediated path stays
nife's.
