---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1129
decision_dependencies: 329
machine_requirements: a PCIe host with an Intel I210 or I211 and a wired gigabit peer, for the parts QEMU's 82576 model does not cover
specific_machine: none (the record names no machine of this project with an I210)
needs_person: yes
---
# 1199. A driver crate for the Intel I210

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1196-1200-network-driver-crates`.)*

Raised 2026-12-01 (UTC), one of five network driver crates the architect asked for that day
(1196 to 1200). This block is the Intel I210 and its sibling the I211, members of the family Linux
drives with `igb`. The crate lands in partsfoundry first; nife's starter, grant and pin come after
it, in a later milestone of their own.

Why a stranger would want it: the I210 is the gigabit controller of embedded and industrial x86
boards, small routers and server management ports. Milestone 87 (the x86_64 bare-metal machine)
names the PC Engines apu2, whose ports are I210s. The one crate that claims it has eight recent
downloads.

Reuse: `eth-igb` 0.1.1, read at source and weighed below, and `partsfoundry/e1000e`, whose code
this crate would take the most from of the five.

## What the crate is

A `no_std`, sans-I/O driver for the I210's descriptor engine, with no allocation. The shape follows
`partsfoundry/e1000e` and `partsfoundry/designware_ethernet`:

- a data plane that owns a caller's region by value, through
  `unsafe trait DirectMemoryAccessRegion`, whose `direct_memory_access_bus_address()` returns
  `memory_address_kinds::VirtualDeviceAddress`;
- a register-and-time trait like `Hardware`, so the crate never makes a volatile access;
- a `link` module with the ratified `LinkSpeed` variants, ten megabits to one gigabit;
- `StopError` with `into_inner`, and a stop that leaks the region with `mem::forget` when the
  device's GIO master status bit does not clear, as `e1000e`'s does;
- a simulator under `#[cfg(test)]`, named `simulator` if the crate ever exports it (ruled
  2026-12-01 UTC);
- Kani harnesses over the ring arithmetic, each with a falsification patch;
- a fuzz target for every word the device writes: each descriptor's write-back words, the
  interrupt cause, and the words the crate reads from the non-volatile memory;
- the crate-workflows template, and no mention of nife in crate text.

Queue 0's registers sit where `e1000e`'s do: `E1000_RDBAL(0)` is `0x2800` in FreeBSD's
`e1000_regs.h`. The descriptor format is a door below.

## Prior art

| source | revision | file | lines | licence |
|---|---|---|---|---|
| Linux | `torvalds/linux@19cc08c` (v7.4-rc5) | `drivers/net/ethernet/intel/igb/` | 29,168 | GPL-2.0 |
| FreeBSD | `freebsd/freebsd-src@5321904` | `sys/dev/e1000/e1000_i210.c`, `e1000_82575.c`, `igb_txrx.c` | 951, 3,540 and 645 | BSD-3-Clause (Intel); `igb_txrx.c` BSD-2-Clause (Matthew Macy) |
| OpenBSD | `openbsd/src@d726961` | `sys/dev/pci/if_em.c`, `if_em_hw.c` | 4,298 and 12,004 | Intel three-clause BSD |
| Redox | `redox-os/base@3f3e9c8` | none (`e1000d` claims older parts) | none | none |
| crates.io | `eth-igb` 0.1.1 (drivercraft) | whole crate | 2,805 | MIT |

Linux's `e1000_hw.h` lists seven I210 and I211 ids, `0x1533` to `0x157C`, including two
flashless parts that keep their settings in on-chip one-time memory (iNVM). OpenBSD drives the
I210 with `em`, the same driver as the 82574 and the I219, and uses the legacy receive descriptor
there. FreeBSD and Linux use the advanced descriptor.

`eth-igb` claims the 82576 (`0x10C9`) and the I210 (`0x1533`) and depends on `dma-api`. Measured
2026-12-01 (UTC) with User-Agent `crate-demand-check`: 8 recent downloads (832 total), no reverse
dependency, updated 2025-07-18. It is no measure of demand for the chip; it shows nobody has made
the crate people take.

## Datasheets and the source the crate would follow

Intel publishes the I210 datasheet without an agreement, as it does the 82574's that `e1000e`
follows. This block recalls that and did not fetch it. The crate would follow the datasheet first
and FreeBSD's Intel shared code second. Under the permissive-source notice rule it then carries the
Intel BSD-3-Clause notice and, if it follows `igb_txrx.c`, the FreeBSD BSD-2-Clause notice.
`e1000e` already carries both (`LICENSE-BSD-3-Clause-Intel`, `LICENSE-BSD-2-Clause-FreeBSD`), so
the notices add no new licence to partsfoundry.

## How it is tested without a board

QEMU 11.1.2 (`qemu/qemu@4fc49f4`, nife's `.qemu-version`) has `hw/net/igb.c`, which presents an
82576 (`E1000_DEV_ID_82576`) for single-root input-output virtualization testing, as
`docs/system/devices/igb.rst` says. It does not present an I210. Milestone 87's line that the
model covers I210-class parts holds for the shared queue registers and advanced descriptors, not
for the I210's id, its iNVM or its internal PHY.

One more limit, read at source: `igb_rx_use_legacy_descriptor` in `hw/net/igb_core.c` returns
false, with a TODO. QEMU's model writes only advanced receive descriptors, so a crate that uses
legacy ones cannot run its receive path there.

So a crate that also claims the 82576 runs its rings end to end on QEMU in `tests/qemu-smoke`, as
`e1000e` does. The I210's bring-up, flash and iNVM reading and PHY setup need a bench machine, and
the simulator carries them until one runs.

## Size, and what comes from `e1000e`

`e1000e` at `partsfoundry/e1000e@825c823` holds 7,344 code lines. Its two largest files are the
Sunrise Point sequence (1,494 lines) and its simulator (1,145). The I210 has no platform
controller hub to reconcile with, so its bring-up is shorter. The estimate is 4,500 to 6,500 code
lines. It takes from `e1000e` more than any other block of the five:

- the data plane's ownership shape, the stop and its GIO master wait, and the leak on failure;
- the queue register offsets and tail handling (`Tails`, adopted for `e1000e` on 2026-11-30 UTC);
- the clause 22 PHY reading over the `MDIC` register, which the I210's internal PHY also answers;
- the legacy descriptor and its proofs, if the descriptor door picks it;
- the `link` module, the Kani and fuzz layout, and the QEMU smoke test's harness.

## Shared code instead of a per-crate copy

Each piece below would come from shared code rather than a copy in this crate. Each is an open
dependency on milestone 1129 (the combine review); none is decided here.

- The PHY's clause 22 registers and autonegotiation (IEEE 802.3). `e1000e`'s
  `physical_layer_device::registers` and `designware_ethernet`'s `management_data_io.rs` each
  define their own copy today. 1129's table has no row for this yet; this block names it as a
  candidate.
- The link vocabulary: `LinkSpeed`, duplex and the link report. `e1000e` and
  `designware_ethernet` each define their own `link.rs`. No 1129 row yet either.
- The DMA region trait and the register-and-time trait. 1129's table holds both open. The Intel
  queue registers and `Tails` would make this crate the third user of `e1000e`'s register shape.
- The frame interface a network stack drives. Prior art is smoltcp's `phy::Device` and
  `embassy-net-driver`'s `Driver`, which has 1,000,432 recent downloads. nife's
  `components/src/nic_device.rs` wraps each transport into a smoltcp `Device` by hand. No 1129 row
  yet.
- Intel ring code shared with `e1000e`. A shared Intel queue crate is a new name and a new
  repository, which 1129 gives to the architect.

Per chip, never shared: the I210's bring-up and reset, its flash and iNVM reading, the PHY setup
the internal PHY needs, and the simulator.

## Open doors

None of these is decided. Each stays open until the architect rules it or, for a two-way door, the
maintainer records a provisional answer.

- D1, one crate or two with the I225 and I226 of milestone 1200 (a driver crate for
  the Intel I225 and I226). Linux and FreeBSD use two drivers,
  `igb` and `igc`. The I225's advanced descriptors descend from the I210's, but Linux moves its
  queue registers to `0x0C000` and its PHY differs. One crate shares the rings; two crates keep each chip's bring-up out
  of the other's simulator.
- D2, the descriptor format. Legacy, as OpenBSD's `em` uses and `e1000e` already proves; or
  advanced, which QEMU's model needs on receive and the I225 shares.
- D3, the 82576. Claim it too, so QEMU tests the claimed id end to end, or claim the I210 and I211
  alone and test the rings through a QEMU-only path.
- D4, the crate name. Provisional: `igb`, after the family's Linux driver as `e1000e` kept its own;
  crates.io had no crate by that name on 2026-12-01 (UTC). Alternatives: `intel_i210`, and
  `intel_gigabit_ethernet` if D1 makes one crate. The repository takes the crate's name.
- D5, a shared Intel queue crate, as listed above.
- D6, the frame interface, as in 1196's D5.

## Recommended order among the five

Second of the five: 1196, 1199, 1200, 1198, then 1197. QEMU tests its rings, Intel publishes its
datasheet, and it takes the most from `e1000e`. Its measured demand is low (8 recent downloads for
the one crate), so the case rests on testability and on the I225 crate that follows from it.

## Dependencies

- Milestone 1129's shared decisions for the PHY registers, link vocabulary, DMA region, register
  access and frame interface.
- Decision 329 (one error convention for the library crates), option A.

Effort: M for the crate on QEMU; the I210's own paths need a bench machine.

## Done when

1. A partsfoundry repository holds the crate, built from the crate-workflows template, after the
   architect clears its review, with the Intel and FreeBSD notices it follows.
2. `tests/qemu-smoke` sends and receives a frame through QEMU 11.1.2's igb model.
3. Kani proves the ring arithmetic with a falsification patch per harness, and a fuzz target covers
   every device-written word named above.
4. An I210 sends and receives on a bench machine, and the run's log names the part and its id; an
   id with no run stays unclaimed.
5. Doors D1 to D6 each carry a ruling or a provisional answer.

No tag and no publish: each needs its own go.

## Index row

A `no_std`, sans-I/O driver crate for the Intel I210 and I211, built from `e1000e`'s shape. QEMU's
igb model tests its rings as an 82576; the I210's own bring-up needs a bench machine.
