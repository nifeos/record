---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1129
decision_dependencies: 329
machine_requirements: a PCIe host with a Realtek RTL8125 (A or B revision) and a wired 2.5-gigabit peer
specific_machine: none (the record names no machine of this project with an RTL8125)
needs_person: yes
---
# 1198. A driver crate for the Realtek RTL8125 2.5-gigabit family

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1196-1200-network-driver-crates`.)*

Raised 2026-12-01 (UTC), one of five network driver crates the architect asked for that day
(1196 to 1200). This block is the Realtek RTL8125, the 2.5-gigabit part. The crate lands in
partsfoundry first; nife's starter, grant and pin come after it, in a later milestone of their own.

Why a stranger would want it: consumer desktop boards and small Arm boards now ship the RTL8125.
The record's `notes/aarch64-modern-board-survey/pi5-and-rk3588.md` lists RTL8125B and RTL8125BG
ports on three RK3588 boards. The one crate for it needs an allocator and a driver framework.

Reuse: `realtek-rtl8125` 0.3.3, read at source and weighed below. It needs `alloc` and four
framework crates, so a kernel without them cannot take it as it stands.

## What the crate is

A `no_std`, sans-I/O driver for the RTL8125's descriptor engine, with no allocation. The shape
follows `partsfoundry/e1000e` and `partsfoundry/designware_ethernet`:

- a data plane that owns a caller's region by value, through
  `unsafe trait DirectMemoryAccessRegion`, whose `direct_memory_access_bus_address()` returns
  `memory_address_kinds::VirtualDeviceAddress`;
- a register-and-time trait like `Hardware`, so the crate never makes a volatile access;
- a `link` module with the ratified `LinkSpeed` variants and one more,
  `TwoAndAHalfGigabitsPerSecond`, provisional until a ruling names it;
- `StopError` with `into_inner`, and a stop that leaks the region with `mem::forget` when the
  chip does not confirm it has stopped;
- a simulator under `#[cfg(test)]`, named `simulator` if the crate ever exports it (ruled
  2026-12-01 UTC);
- Kani harnesses over the ring arithmetic, each with a falsification patch;
- a fuzz target for every word the chip writes: each descriptor's command and status words and
  the interrupt status;
- the crate-workflows template, and no mention of nife in crate text.

OpenBSD's `if_rgereg.h` gives the transmit descriptor as two 32-bit words, a 64-bit address and
16 reserved bytes, and a shorter second form for later chips. The ownership bit sits where the
RTL8111's does.

## Prior art

| source | revision | file | lines | licence |
|---|---|---|---|---|
| Linux | `torvalds/linux@19cc08c` (v7.4-rc5) | `drivers/net/ethernet/realtek/r8169*` (shared with the RTL8111) | 9,103 | GPL-2.0 |
| FreeBSD | `freebsd/freebsd-src@5321904` | `sys/dev/rge/` | 16,674, of which 10,256 are `if_rge_microcode.h` | BSD-2-Clause SPDX line over ISC text (Kevin Lo, Adrian Chadd) |
| OpenBSD | `openbsd/src@d726961` | `sys/dev/pci/if_rge.c`, `sys/dev/pci/if_rgereg.h` | 5,095 and 710 | ISC (Kevin Lo) |
| Redox | `redox-os/base@3f3e9c8` | none | none | none |
| crates.io | `realtek-rtl8125` 0.3.3 (`rcore-os/tgoskits`) | whole crate | 2,291 | MIT |

OpenBSD's `rge` claims the RTL8125, RTL8126 and RTL8127, and the Killer E3000 and E5000 that
rebrand them. FreeBSD's `rge` ports OpenBSD's. Linux claims all three chips in `r8169`, beside the
RTL8111.

`realtek-rtl8125` claims only `0x8125`. It depends on `alloc`, `ax_sync`, `dma_api`, `mmio_api`
and `rdif_eth`, and touches registers through `mmio_api`. Measured 2026-12-01 (UTC) with User-Agent
`crate-demand-check`: 511 recent downloads (1,868 total), one reverse dependency (`ax-driver`),
updated 2026-09-09. It is the only crate on crates.io for any Realtek gigabit-class part, and its
demand comes from one framework.

## Datasheets and the source the crate would follow

Realtek does not publish the RTL8125 register reference. This block did not find a public copy and
did not search the web for one. Unlike the RTL8111 of milestone 1197 (a driver crate for the Realtek RTL8111), the RTL8125
has a complete permissive driver: OpenBSD's `if_rge.c` and `if_rgereg.h`, under the ISC licence.
FreeBSD's port carries its microcode header under the same ISC text, with a line crediting
hardware programming portions to Realtek Semiconductor. The crate would follow OpenBSD's `rge` and, under the
permissive-source notice rule, carry its ISC notice and Kevin Lo's copyright line beside the
crate's own, as `designware_ethernet` carries OpenBSD's.

PHY microcode is the catch. OpenBSD's `rge` loads it from a firmware file through
`loadfirmware`, and FreeBSD embeds it as tables. Linux loads `rtl_nic/rtl8125a-3.fw`,
`rtl8125b-2.fw` and five more. A door below asks where the crate gets it.

## How it is tested without a board

QEMU 11.1.2 (`qemu/qemu@4fc49f4`, nife's `.qemu-version`) has no RTL8125 model; `hw/net` holds
one Realtek device, the RTL8139. The simulator carries every test until a bench machine with an
RTL8125 runs the crate. The record names no machine of this project with one. An RK3588 board, a
cheap PCIe card in a PC, or a board with the chip built in would each serve.

## Size, and what comes from `e1000e`

`e1000e` at `partsfoundry/e1000e@825c823` holds 7,344 code lines. Its two largest files are the
Sunrise Point sequence (1,494 lines) and its simulator (1,145). OpenBSD's `rge` is 5,805 C lines for
three chips; an RTL8125-only crate needs 4,000 to 6,000 code lines with its simulator, plus the
MAC and PHY setup tables. From `e1000e` it takes the data plane's ownership shape, the stop and
leak logic, the `link` module, the clause 22 PHY reading, and the Kani and fuzz layout. The
descriptor format and the bring-up share nothing.

## Shared code instead of a per-crate copy

Each piece below would come from shared code rather than a copy in this crate. Each is an open
dependency on milestone 1129 (the combine review); none is decided here.

- The PHY's clause 22 registers and autonegotiation (IEEE 802.3). `e1000e`'s
  `physical_layer_device::registers` and `designware_ethernet`'s `management_data_io.rs` each
  define their own copy today. The RTL8125 reaches its PHY through an on-chip window (OpenBSD's
  `RGE_PHYOCP`), and its 2.5-gigabit advertisement bit (`RGE_ADV_2500TFDX`) lies outside the
  clause 22 set, so a shared piece would need an extension point. 1129's table has no row for this yet; this block names it as a
  candidate.
- The link vocabulary: `LinkSpeed`, duplex and the link report. This crate adds
  `TwoAndAHalfGigabitsPerSecond`, which a shared enum would carry for every crate. No 1129 row yet.
- The DMA region trait and the register-and-time trait. 1129's table holds both open.
- The frame interface a network stack drives. Prior art is smoltcp's `phy::Device` and
  `embassy-net-driver`'s `Driver`, which has 1,000,432 recent downloads. nife's
  `components/src/nic_device.rs` wraps each transport into a smoltcp `Device` by hand. No 1129 row
  yet.

Per chip, never shared: the descriptor format, the rings, the MAC and PHY setup tables, the
microcode loading, and the simulator.

## Open doors

None of these is decided. Each stays open until the architect rules it or, for a two-way door, the
maintainer records a provisional answer.

- D1, one crate or two with the RTL8111 (milestone 1197). Linux uses one driver; both BSDs use two.
  Two crates follow the BSD split, which also keeps this crate on an ISC source and out of the
  RTL8111's licence door.
- D2, the RTL8126 and RTL8127. OpenBSD's `rge` drives the 5-gigabit and 10-gigabit parts with the
  same code. Claim the RTL8125 alone first, or the family.
- D3, the crate name. Provisional: `realtek_multi_gigabit_ethernet`. Alternatives: `rge`, after
  the BSD driver, and `realtek_rtl8125`. The repository takes the crate's name.
- D4, the `LinkSpeed` variant. Provisional: `TwoAndAHalfGigabitsPerSecond`, under the rule that
  spells units out. D2 adds five and ten gigabits if it claims the family.
- D5, microcode. Take it as caller bytes, embed the tables FreeBSD carries with their notice, or
  claim only revisions that run without a patch.
- D6, the frame interface, as in 1196's D5.

## Recommended order among the five

Fourth of the five: 1196, 1199, 1200, 1198, then 1197. It has an ISC source and measured demand
(511 recent downloads for the one existing crate), and RK3588 boards carry it. It comes after the
Intel parts because those have public datasheets and, for the I210, a QEMU model.

## Dependencies

- Milestone 1129's shared decisions for the PHY registers, link vocabulary, DMA region, register
  access and frame interface.
- Decision 329 (one error convention for the library crates), option A.

Effort: L, and a bench machine.

## Done when

1. A partsfoundry repository holds the crate, built from the crate-workflows template, after the
   architect clears its review, with OpenBSD's ISC notice beside the crate's own.
2. The simulator tests bring-up, receive, transmit, stop and every failure path, and Kani proves
   the ring arithmetic with a falsification patch per harness.
3. A fuzz target covers every device-written word named above.
4. Each claimed revision sends and receives at 2.5 gigabits on a bench machine, and the run's log
   names the chip revision; a revision with no run stays unclaimed.
5. Doors D1 to D6 each carry a ruling or a provisional answer.

No tag and no publish: each needs its own go.

## Index row

A `no_std`, sans-I/O driver crate for the Realtek RTL8125 2.5-gigabit family, following OpenBSD's
ISC-licensed `rge`. No QEMU model; the simulator carries the tests until a bench machine runs it.
