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

Raised 2026-12-01 (UTC) with its four siblings, 1196 to 1200; this block is the Realtek RTL8111,
which Realtek also sells as the RTL8168. Milestone 1196 (a virtio-net driver crate that lays out
its own queues) holds what the five share, and nife's side follows each crate in a later milestone.

Why a stranger would want it: the RTL8111 sits on a large share of consumer desktop boards from the
last fifteen years, and crates.io has no driver for it. That share is judged, not measured: no
source this block read counts installed chips.

Reuse: none exists on crates.io. A search on 2026-12-01 (UTC) for `rtl8168`, `rtl8169`, `r8168` and
`r8169` found no crate; `realtek-rtl8125` claims only the 2.5-gigabit part, the subject of
milestone 1198 (a driver crate for the Realtek RTL8125). `rtl8139-rs` drives the older 100-megabit
chip, a different descriptor model. Redox's `rtl8168d` (MIT) is the one permissive driver, and the license
door below weighs it.

## What the crate is

A `no_std`, sans-I/O driver for the RTL8111 family's descriptor engine (the chip's C+ mode), with no
allocation, in [the shape the five crates
share](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#the-shape-the-five-crates-share).
What the RTL8111 adds:

- `LinkSpeed` runs from ten megabits to one gigabit, the variants already ratified.
- The stop turns the receive filter off, then asks the chip to stop and waits for its transmit
  queue to drain before it masks interrupts, as OpenBSD's `re_stop` does. It writes
  `RL_CMD_STOPREQ` and, on the revisions that set `RL_FLAG_CMDSTOP_WAIT_TXQ`, polls
  `RL_TXCFG_QUEUE_EMPTY` (bit 11 of `TXCFG`).
- The device-written words are each receive and transmit descriptor's status word and the
  interrupt status.

The descriptor is 16 bytes: a command and status word whose bit 31 is ownership and bit 30 marks
the ring's end, a VLAN word, and a 64-bit buffer address (OpenBSD `rtl81x9reg.h`, `struct rl_desc`,
`RL_TDESC_CMD_OWN` and `RL_TDESC_CMD_EOR`). The scope door below decides how many chip revisions
the crate claims.

## Prior art

| source | revision | file | lines | license |
|---|---|---|---|---|
| OpenBSD | `openbsd/src@d726961` | `sys/dev/ic/re.c`, `sys/dev/ic/rtl81x9reg.h` | 2,667 and 1,095 | BSD-4-Clause (Bill Paul) |
| OpenBSD | same | `sys/dev/pci/if_re_pci.c` | 251 | ISC |
| OpenBSD | same | `sys/dev/mii/rgephy.c` | 548 | BSD-4-Clause (Bill Paul) |
| FreeBSD | `freebsd/freebsd-src@5321904` | `sys/dev/re/if_re.c`, `sys/dev/rl/if_rlreg.h` | 4,295 and 1,174 | BSD-4-Clause (Bill Paul) |
| Redox | `redox-os/base@3f3e9c8` | `drivers/net/rtl8168d` | 463 | MIT |

OpenBSD's `rtl81x9reg.h` names 47 hardware revisions (`RL_HWREV_*`), the RTL8139 family's among
them. The `re_revisions` table in `re.c` names 40, and `re_attach` sets per-revision feature flags.
OpenBSD's `re` and `rgephy` load no firmware file. Redox's driver claims `0x8168` and `0x8169` and
carries no per-revision PHY setup. Linux is no source for this crate, as [milestone 1196's prior
art](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#prior-art) states.

## Datasheets and the source the crate would follow

Realtek does not publish the RTL8111 register reference; it gives datasheets to board makers under
agreement. This block did not find a public copy and did not search the web for one. The crate
therefore needs a source driver, and every complete one the crate may read carries a license it
cannot simply follow:

- OpenBSD's and FreeBSD's drivers carry Bill Paul's four-clause BSD license with its advertising
  clause. The record's `notes/bsd-source-crate-candidates.md` rejected `re.c` on this ground, and
  the template's `deny.toml` does not allow the license.
- Redox's `rtl8168d` is MIT and short. It brings a chip up without per-revision PHY fixes, so a
  crate that follows it would work on fewer revisions.

The permissive-source notice rule makes a crate carry the notice of each permissive file it follows
closely, and lets it cite a file it reads for facts. Register offsets and bit positions are facts;
the routines around them are expression. The license door below lists the routes.

## How it is tested without a board

QEMU 11.1.2 (`qemu/qemu@4fc49f4`, nife's `.qemu-version`) has no RTL8111 model. Its only Realtek
device, `hw/net/rtl8139.c`, emulates the RTL8139C+, whose C+ mode shares the ownership bit and
the 16-byte descriptor idea but not the RTL8111's registers or its gigabit PHY. Milestone 494 (a
driver for the network card a PC actually has) recorded the same gap. The simulator carries every
test until a bench machine with an RTL8111 runs the crate; the record names no such machine, and
one has to come from somewhere.

## Size, and what comes from `e1000e`

`e1000e` at `partsfoundry/e1000e_ethernet@825c823` holds 7,344 code lines. Its two largest files are the
Sunrise Point sequence (1,494 lines) and its simulator (1,145). An RTL8111 crate that claims one
or two late revisions (RTL8111H, say) needs 4,000 to 6,000 code lines. Each further revision may
add PHY setup that no BSD source carries: OpenBSD's `rgephy.c` (548 lines) loads DSP code only for
the early RTL8169S and branches by model only for the RTL8211F.
It borrows from `e1000e` what is not Intel's: region ownership, stop and leak, `link`, clause 22
PHY reads, and the layout of proofs and fuzz targets. Descriptors and bring-up start from nothing.

## Shared code instead of a per-crate copy

Each piece in [milestone 1196's shared
list](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#shared-code-instead-of-a-per-crate-copy)
waits on milestone 1129 (the combine review). What the RTL8111 brings to each:

- PHY registers: the chip reaches its PHY through `RL_PHYAR` (`0x60`), which OpenBSD's
  `re_gmii_readreg` and `re_gmii_writereg` use for every revision `re` claims but the RTL8139C+; the
  registers behind it are clause 22. Later revisions may also reach it through an indirect window at
  `0xb8`, a value this block keeps unsettled: no BSD `re` source names it, and OpenBSD's `rge`
  reaches the RTL8125's PHY through `RGE_PHYOCP` at that offset. A bench run settles whether the
  RTL8111 needs the window.
- Link vocabulary: the three ratified speeds, nothing new.
- DMA region and register access: one region, 8-bit, 16-bit and 32-bit registers.
- Frame interface: as for the other four.

Kept in this crate: the descriptor format, the rings, the per-revision bring-up and PHY setup
tables, the firmware loading, and the simulator.

## Open doors

The architect has ruled only the crate name; milestone 1196's [rule for
doors](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#open-doors) applies.

- D1, one crate or two with the RTL8125 (milestone 1198). OpenBSD and FreeBSD split them: `re` for
  the RTL8111 and `rge` for the RTL8125, RTL8126 and RTL8127. The descriptor ownership bits agree;
  the register map, the PHY access and the license of the available sources differ. Two crates
  follow the BSD split and let the RTL8125 crate start from a permissive source.
- D2, the crate name, as §333 (which convention should the partsfoundry Ethernet driver crates
  follow) ruled it on 2026-12-01 (UTC): `r8168_ethernet`, after Realtek's identifier for the RTL8111
  family. It names that family alone, so it assumes two crates under D1. The repository takes the
  crate's name.
- D3, the license route. (a) Follow Redox's MIT driver and carry its notice, citing the BSD
  drivers for facts only. (b) Write from register facts alone, with each fact cited. (c)
  Wait for a datasheet under terms that allow publishing what it says. (d) Do not build the crate.
- D4, the revisions claimed. One or two late revisions with a bench run each, or the whole family
  with per-revision tables the simulator alone checks.
- D5, firmware. Whether any RTL8111 revision needs a PHY patch file is unsettled: OpenBSD's `re`
  loads none, and its `rge` loads one for the RTL8125. The crate could take a patch as caller bytes,
  embed none, and claim only revisions that run without one.
- D6, the frame interface, as in 1196's D5.

## Recommended order among the five

Last of the five: 1196, 1199, 1200, 1198, then 1197. The RTL8111 is the most common chip of the
four hardware parts, which argues for it. Against it: no emulator, no public datasheet, and no
complete permissive source, so its license door has to rule before code starts. The RTL8125 crate
first gives this one a tested shape to follow if D1 makes two crates.

## Dependencies

- Milestone 1129, for the shared pieces above.
- Decision 329 (one error convention for the library crates), option A.
- D3, which gates the first line of code.

Effort: L, and a bench machine.

## Done when

1. D3 carries a ruling, and the crate's notices match the route it rules.
2. The architect clears the crate's review, and a partsfoundry repository holds it.
3. The simulator covers bring-up, traffic, stop and each failure path the RTL8111 can raise.
4. Kani proves the ring arithmetic, and each harness has its falsification patch.
5. A fuzz target covers each device-written word named above.
6. Each claimed revision sends and receives on a bench machine, and the run's log names the chip
   revision; a revision with no run stays unclaimed.
7. Doors D1 to D6 each carry a ruling or a provisional answer.

No tag and no publish: each needs its own go.

## Index row

A `no_std`, sans-I/O driver crate for the Realtek RTL8111 gigabit family. No QEMU model and no
public datasheet; every complete BSD source is four-clause BSD, so the license route rules first,
and a bench machine carries the runs.
