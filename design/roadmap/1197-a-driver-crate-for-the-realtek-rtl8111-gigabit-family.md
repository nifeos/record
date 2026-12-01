---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1129
decision_dependencies: 329
machine_requirements: an x86_64 PC or PCIe board with a Realtek RTL8111 (RTL8168) of each revision claimed, and a wired gigabit peer
specific_machine: none (the record names no machine with an RTL8111)
needs_person: yes
---
# 1197. A driver crate for the Realtek RTL8111 gigabit family

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1196-1200-network-driver-crates`.)*

Raised 2026-12-01 (UTC), one of five network driver crates the architect asked for that day
(1196 to 1200). This block is the Realtek RTL8111, which Realtek also sells as the RTL8168. The
crate lands in partsfoundry first; nife's starter, grant and pin come after it, in a later
milestone of their own.

Why a stranger would want it: the RTL8111 sits on a large share of consumer desktop boards from the
last fifteen years, and crates.io has no driver for it. That share is judged, not measured: no
source this block read counts installed chips.

Reuse: none exists on crates.io. A search on 2026-12-01 (UTC) for `rtl8168`, `rtl8169`, `r8168`
and `r8169` found no crate; `realtek-rtl8125` claims only the 2.5-gigabit part, the subject of milestone 1198 (a driver crate for the
Realtek RTL8125).
`rtl8139-rs` drives the older 100-megabit chip, a different descriptor model. Redox's
`rtl8168d` (MIT) is the one permissive driver, and the licence door below weighs it.

## What the crate is

A `no_std`, sans-I/O driver for the RTL8111 family's descriptor engine (the chip's C+ mode), with
no allocation. The shape follows `partsfoundry/e1000e` and `partsfoundry/designware_ethernet`:

- a data plane that owns a caller's region by value, through
  `unsafe trait DirectMemoryAccessRegion`, whose `direct_memory_access_bus_address()` returns
  `memory_address_kinds::VirtualDeviceAddress`;
- a register-and-time trait like `Hardware`, so the crate never makes a volatile access;
- a `link` module with the ratified `LinkSpeed` variants, ten megabits to one gigabit;
- `StopError` with `into_inner`, and a stop that leaks the region with `mem::forget` when the
  chip does not confirm it has stopped;
- a simulator under `#[cfg(test)]`, named `simulator` if the crate ever exports it (ruled
  2026-12-01 UTC);
- Kani harnesses over the ring arithmetic, each with a falsification patch;
- a fuzz target for every word the chip writes: each receive and transmit descriptor's status
  word, and the interrupt status;
- the crate-workflows template, and no mention of nife in crate text.

The descriptor is 16 bytes: a command and status word whose bit 31 is ownership and bit 30 marks
the ring's end, a VLAN word, and a 64-bit buffer address (Linux `r8169_main.c`, `DescOwn` and
`RingEnd`). The scope door below decides how many chip revisions the crate claims.

## Prior art

| source | revision | file | lines | licence |
|---|---|---|---|---|
| Linux | `torvalds/linux@19cc08c` (v7.4-rc5) | `drivers/net/ethernet/realtek/r8169*` | 9,103 | GPL-2.0 |
| FreeBSD | `freebsd/freebsd-src@5321904` | `sys/dev/re/if_re.c`, `sys/dev/rl/if_rlreg.h` | 4,295 and 1,174 | BSD-4-Clause (Bill Paul) |
| OpenBSD | `openbsd/src@d726961` | `sys/dev/ic/re.c`, `sys/dev/ic/rtl81x9reg.h` | 2,667 and 1,095 | BSD-4-Clause (Bill Paul) |
| OpenBSD | same | `sys/dev/pci/if_re_pci.c` | 251 | ISC |
| Redox | `redox-os/base@3f3e9c8` | `drivers/net/rtl8168d` | 463 | MIT |

Linux's `r8169.h` enumerates 58 MAC versions across the RTL8169, RTL8111, RTL8125, RTL8126 and
RTL8127, and its `r8169_main.c` names 18 firmware files for the RTL8111 and its sibling chips
(`rtl_nic/rtl8168d-1.fw` through `rtl_nic/rtl8107e-2.fw`). Redox's driver claims
`0x8168` and `0x8169` and carries no per-revision PHY setup.

## Datasheets and the source the crate would follow

Realtek does not publish the RTL8111 register reference; it gives datasheets to board makers under
agreement. This block did not find a public copy and did not search the web for one. The crate
therefore needs a source driver, and every complete one carries a licence the crate cannot simply
follow:

- Linux is GPL-2.0, and the crates are MIT OR Apache-2.0 (decision 87).
- FreeBSD's and OpenBSD's drivers carry Bill Paul's four-clause BSD licence with its advertising
  clause. The record's `notes/bsd-source-crate-candidates.md` rejected `re.c` on this ground, and
  the template's `deny.toml` does not allow the licence.
- Redox's `rtl8168d` is MIT and short. It brings a chip up without per-revision PHY fixes, so a
  crate that follows it would work on fewer revisions.

The permissive-source notice rule makes a crate carry the notice of each permissive file it follows
closely, and lets it cite a file it reads for facts. Register offsets and bit positions are facts;
the routines around them are expression. The licence door below lists the routes.

## How it is tested without a board

QEMU 11.1.2 (`qemu/qemu@4fc49f4`, nife's `.qemu-version`) has no RTL8111 model. Its only Realtek
device, `hw/net/rtl8139.c`, emulates the RTL8139C+, whose C+ mode shares the ownership bit and
the 16-byte descriptor idea but not the RTL8111's registers or its gigabit PHY. Milestone 494 (a
driver for the network card a PC actually has) recorded the same gap. The simulator carries every
test until a bench machine with an RTL8111 runs the crate; the record names no such machine, and
one has to come from somewhere.

## Size, and what comes from `e1000e`

`e1000e` at `partsfoundry/e1000e@825c823` holds 7,344 code lines. Its two largest files are the
Sunrise Point sequence (1,494 lines) and its simulator (1,145). An RTL8111 crate that claims one
or two late revisions (RTL8111H, say) needs 4,000 to 6,000 code lines. Each further revision adds
its PHY setup table, a few hundred lines each in Linux's `r8169_phy_config.c` (1,380 lines in all).
From `e1000e` it takes the data plane's ownership shape, the stop and leak logic, the `link`
module, the clause 22 PHY reading, and the Kani and fuzz layout. The descriptor format and the
bring-up share nothing.

## Shared code instead of a per-crate copy

Each piece below would come from shared code rather than a copy in this crate. Each is an open
dependency on milestone 1129 (the combine review); none is decided here.

- The PHY's clause 22 registers and autonegotiation (IEEE 802.3). `e1000e`'s
  `physical_layer_device::registers` and `designware_ethernet`'s `management_data_io.rs` each
  define their own copy today. The RTL8111 reaches its PHY through its `PHYAR` register, and later
  revisions through an indirect window, but the registers behind are clause 22. 1129's table has
  no row for this yet; this block names it as a candidate.
- The link vocabulary: `LinkSpeed`, duplex and the link report. `e1000e` and
  `designware_ethernet` each define their own `link.rs`. No 1129 row yet either.
- The DMA region trait and the register-and-time trait. 1129's table holds both open: one region
  trait or two, and one register access shape or each crate its own.
- The frame interface a network stack drives. Prior art is smoltcp's `phy::Device` and
  `embassy-net-driver`'s `Driver`, which has 1,000,432 recent downloads. nife's
  `components/src/nic_device.rs` wraps each transport into a smoltcp `Device` by hand. No 1129 row
  yet.

Per chip, never shared: the descriptor format, the rings, the per-revision bring-up and PHY setup
tables, the firmware loading, and the simulator.

## Open doors

None of these is decided. Each stays open until the architect rules it or, for a two-way door, the
maintainer records a provisional answer.

- D1, one crate or two with the RTL8125 (milestone 1198). Linux drives both in one `r8169` driver.
  FreeBSD and OpenBSD split them: `re` for the RTL8111 and `rge` for the RTL8125, RTL8126 and
  RTL8127. The descriptor ownership bits agree; the register map, the PHY access and the licence
  of the available sources differ. Two crates follow the BSD split and let the RTL8125 crate start
  from a permissive source.
- D2, the crate name. Provisional: `realtek_gigabit_ethernet`. Alternatives: `rtl8169`, after the
  family's Linux driver as `e1000e` kept its own, and `realtek_ethernet` if D1 makes one crate. The
  repository takes the crate's name.
- D3, the licence route. (a) Follow Redox's MIT driver and carry its notice, citing the BSD and
  Linux drivers for facts only. (b) Write from register facts alone, with each fact cited. (c)
  Wait for a datasheet under terms that allow publishing what it says. (d) Do not build the crate.
- D4, the revisions claimed. One or two late revisions with a bench run each, or the whole family
  with per-revision tables the simulator alone checks.
- D5, firmware. Linux loads PHY patches from `linux-firmware`'s `rtl_nic` files. The crate could
  take the patch as caller bytes, embed none, and claim only revisions that run without one.
- D6, the frame interface, as in 1196's D5.

## Recommended order among the five

Last of the five: 1196, 1199, 1200, 1198, then 1197. The RTL8111 is the most common chip of the
four hardware parts, which argues for it. Against it: no emulator, no public datasheet, and no
complete permissive source, so its licence door has to rule before code starts. The RTL8125 crate
first gives this one a tested shape to follow if D1 makes two crates.

## Dependencies

- Milestone 1129's shared decisions for the PHY registers, link vocabulary, DMA region, register
  access and frame interface.
- Decision 329 (one error convention for the library crates), option A.
- D3, which gates the first line of code.

Effort: L, and a bench machine.

## Done when

1. D3 carries a ruling, and the crate's notices match the route it rules.
2. A partsfoundry repository holds the crate, built from the crate-workflows template, after the
   architect clears its review.
3. The simulator tests bring-up, receive, transmit, stop and every failure path, and Kani proves
   the ring arithmetic with a falsification patch per harness.
4. A fuzz target covers every device-written word named above.
5. Each claimed revision sends and receives on a bench machine, and the run's log names the chip
   revision; a revision with no run stays unclaimed.
6. Doors D1 to D6 each carry a ruling or a provisional answer.

No tag and no publish: each needs its own go.

## Index row

A `no_std`, sans-I/O driver crate for the Realtek RTL8111 gigabit family. No QEMU model and no
public datasheet; every complete source is GPL-2.0 or four-clause BSD, so the licence route rules
first, and a bench machine carries the runs.
