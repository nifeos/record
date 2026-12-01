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

Raised 2026-12-01 (UTC) as the third of 1196 to 1200; this block is the Realtek RTL8125, the
2.5-gigabit part. Milestone 1196 (a virtio-net driver crate that lays out its own queues) holds
what the five share; nife's side comes after the crate.

Why a stranger would want it: consumer desktop boards and small Arm boards now ship the RTL8125.
The record's `notes/aarch64-modern-board-survey/pi5-and-rk3588.md` lists RTL8125B and RTL8125BG
ports on three RK3588 boards. The one crate for it needs an allocator and a driver framework.

Reuse: `realtek-rtl8125` 0.3.3, read at source and weighed below. It needs `alloc` and four
framework crates, so a kernel without them cannot take it as it stands.

## What the crate is

A `no_std`, sans-I/O driver for the RTL8125's descriptor engine, with no allocation, in
[the shape the five crates share](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#the-shape-the-five-crates-share). What the RTL8125 adds:

- `LinkSpeed` gains `TwoAndAHalfGigabitsPerSecond`, provisional until a ruling names it.
- The stop sets `RGE_CMD_STOPREQ` and waits for both buffer-empty bits in `RGE_MCUCMD`, as
  OpenBSD's `rge_reset` does.
- The device-written words are each descriptor's command and status words and the interrupt
  status.

OpenBSD's `if_rgereg.h` gives the transmit descriptor as two 32-bit words, a 64-bit address and
16 reserved bytes, and a shorter second form for later chips. The ownership bit sits where the
RTL8111's does.

## Prior art

| source | revision | file | lines | license |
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
has a complete permissive driver: OpenBSD's `if_rge.c` and `if_rgereg.h`, under the ISC license.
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
MAC and PHY setup tables. `e1000e` lends it the parts no
vendor owns: how the data plane holds its region, the stop with its leak, the `link` module, clause
22 PHY reads, and where proofs and fuzz targets live. Its descriptors and bring-up are new.

## Shared code instead of a per-crate copy

The RTL8125 meets [1196's list of shared pieces](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#shared-code-instead-of-a-per-crate-copy), each open on milestone 1129 (the
combine review), like this:

- PHY registers: the chip reaches its PHY through an on-chip window (OpenBSD's `RGE_PHYOCP`), and
  its 2.5-gigabit advertisement bit (`RGE_ADV_2500TFDX`) lies outside the clause 22 set, so a
  shared piece would need an extension point.
- Link vocabulary: `TwoAndAHalfGigabitsPerSecond`, which a shared enum would carry for all.
- DMA region and register access: one region; MAC registers reached directly and through the
  `RGE_MACOCP` window.
- Frame interface: no difference from the other four.

Kept in this crate: the descriptor format, the rings, the MAC and PHY setup tables, the microcode
loading, and the simulator.

## Open doors

The architect has ruled only the crate name; milestone 1196's [rule for doors](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#open-doors) applies.

- D1, one crate or two with the RTL8111 (milestone 1197). Linux uses one driver; both BSDs use two.
  Two crates follow the BSD split, which also keeps this crate on an ISC source and out of the
  RTL8111's license door.
- D2, the RTL8126 and RTL8127. OpenBSD's `rge` drives the 5-gigabit and 10-gigabit parts with the
  same code. Claim the RTL8125 alone first, or the family.
- D3, the crate name, as §333 (which convention should the partsfoundry Ethernet driver crates
  follow) ruled it on 2026-12-01 (UTC): `r8125_ethernet`, after Realtek's identifier for the RTL8125
  family. It assumes two crates under D1 and the RTL8125 alone under D2. The repository takes the
  crate's name.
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

- Milestone 1129, for the shared pieces named above.
- Decision 329 (one error convention for the library crates), option A.

Effort: L, and a bench machine.

## Done when

1. The architect clears the crate's review, and a partsfoundry repository holds it with OpenBSD's
   ISC notice beside the crate's own.
2. The simulator covers bring-up, traffic, stop and every RTL8125 failure path.
3. Kani proves the ring arithmetic; every harness carries a falsification patch.
4. Every device-written word named above has a fuzz target.
5. Each claimed revision sends and receives at 2.5 gigabits on a bench machine, and the run's log
   names the chip revision; a revision with no run stays unclaimed.
6. Doors D1 to D6 each carry a ruling or a provisional answer.

No tag and no publish: each needs its own go.

## Index row

A `no_std`, sans-I/O driver crate for the Realtek RTL8125 2.5-gigabit family, following OpenBSD's
ISC-licensed `rge`. No QEMU model; the simulator carries the tests until a bench machine runs it.
