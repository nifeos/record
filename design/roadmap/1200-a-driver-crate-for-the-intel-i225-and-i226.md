---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1129
decision_dependencies: 329
machine_requirements: a PCIe host with an Intel I225 or I226 and a wired 2.5-gigabit peer
specific_machine: none (the record names no machine of this project with an I225 or I226)
needs_person: yes
---
# 1200. A driver crate for the Intel I225 and I226

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1196-1200-network-driver-crates`.)*

Raised 2026-12-01 (UTC) among 1196 to 1200; this block is the Intel I225 and I226, the 2.5-gigabit
parts OpenBSD and FreeBSD drive with `igc`. Milestone 1196 (a virtio-net driver crate that lays out
its own queues) holds the shape all five share; nife's adoption is a later milestone.

Why a stranger would want it: the I225 and I226 sit on Intel-chipset desktop boards and on small
firewall appliances. Milestone 87 (the x86_64 bare-metal machine) recorded the Protectli VP2430,
whose ports are I226-Vs, as its alternative. Milestone 494 (a driver for the network card a PC
actually has) lost its I225 and I226 option for want of an emulator. crates.io has no driver for
either part.

Reuse: none exists on crates.io. A search on 2026-12-01 (UTC) found no crate for the I225 or I226;
the crate named `igc` parses flight recorder files. The nearest is this block's sibling, the I210
crate of milestone 1199 (a driver crate for the Intel I210).

## What the crate is

A `no_std`, sans-I/O driver for the I225's and I226's descriptor engine, with no allocation, in [the
shape the five crates
share](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#the-shape-the-five-crates-share).
What these parts add:

- `LinkSpeed` gains `TwoAndAHalfGigabitsPerSecond`, the variant milestone 1198 (a driver crate for
  the Realtek RTL8125) also needs; it stays provisional until a ruling.
- The stop waits on the GIO master status bit, the I210's way, and leaks the region if it stays set.
- The device-written words are each advanced descriptor's write-back words, the interrupt cause,
  and what the crate reads from flash.

OpenBSD's `igc_regs.h` puts the first four queues' `IGC_RDBAL` at `0x02800 + n * 0x100`, as the I210
does, and later queues at `0x0C000 + n * 0x40`; FreeBSD's agrees. Both reach the PHY through
`IGC_MDIC` at `0x00020`, and both advertise 2.5 gigabits in clause 45 register 7.32, the
multi-gigabit autonegotiation control register (OpenBSD `igc_phy.c`, `ANEG_MULTIGBT_AN_CTRL`).

## Prior art

| source | revision | file | lines | license |
|---|---|---|---|---|
| OpenBSD | `openbsd/src@d726961` | `sys/dev/pci/if_igc.c`, `igc_*` | 2,823 and 6,263 | BSD-2-Clause; `igc_*` BSD-3-Clause (Intel, Netgate) |
| FreeBSD | `freebsd/freebsd-src@5321904` | `sys/dev/igc/` | 13,140 | BSD-3-Clause (Intel, Netgate); `if_igc.c` BSD-2-Clause |
| Redox | `redox-os/base@3f3e9c8` | none | none | none |
| crates.io | none | none | none | none |

OpenBSD's `igc_devices` table in `if_igc.c` claims 16 ids: the I225 in LM, V, I, IT, LMVP and two K
parts, the I226 in LM, V, IT, K and LMVP parts, the I220-V, the I221-V and two blank-memory ids.
OpenBSD's `igc` ports FreeBSD's shared code. Linux is no source for this crate, as [milestone 1196's
prior art](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#prior-art) states.

## Datasheets and the source the crate would follow

Intel publishes datasheets for the I225 and I226. This block recalls that and did not fetch them.
The crate would follow the datasheet first and OpenBSD's `igc` second, with FreeBSD's shared code
as the cross-check. Under
the permissive-source notice rule it carries the Intel and Netgate BSD-3-Clause notice and, if it
follows `if_igc.c`, its BSD-2-Clause notice. Both licenses already sit in partsfoundry through
`e1000e`.

## How it is tested without a board

QEMU 11.1.2 (`qemu/qemu@4fc49f4`, nife's `.qemu-version`) has no I225 or I226 model; `hw/net`
holds `e1000`, `e1000e` and `igb`, and no `igc`. Milestone 87 found the same and no model in
flight. The simulator carries every test until a bench machine with an I225 or I226 runs the crate.

If milestone 1199's door D1 makes one crate, QEMU's igb model tests the shared rings through the
82576 path, and only the I225's own registers and PHY wait for a bench.

## Size, and what comes from `e1000e`

`e1000e` at `partsfoundry/e1000e_ethernet@825c823` holds 7,344 code lines. Its two largest files are the
Sunrise Point sequence (1,494 lines) and its simulator (1,145). OpenBSD's `igc` is 9,086 C lines.
A crate for the I225 and I226 alone needs 4,500 to 6,500 code lines; as a second chip inside
milestone 1199's crate, it adds 2,000 to 3,000. Like the I210 crate, it inherits
`e1000e`'s GIO master wait and `MDIC` PHY reads along with the region, `link`, proof and fuzz
patterns. From milestone 1199 it takes the advanced descriptor, if that crate
builds it first.

## Shared code instead of a per-crate copy

Set against [1196's shared
pieces](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#shared-code-instead-of-a-per-crate-copy),
which milestone 1129 (the combine review) holds open, the I225 and I226 change them so:

- PHY registers: clause 22 over `MDIC`, plus clause 45 register 7.32 for 2.5 gigabits, so a
  shared piece would need clause 45 too.
- Link vocabulary: the 2.5-gigabit variant, shared with the RTL8125.
- DMA region and register access: the queue registers at `0x0C000`, a new layout for a shared
  Intel shape to cover.
- Frame interface: unchanged from 1196's list.
- Intel ring code shared with `e1000e` and milestone 1199, through one crate or a shared Intel
  queue crate (1199's D5).

Kept in this crate: the I225's bring-up and reset, its flash reading, its PHY setup, and the
simulator.

## Open doors

The architect has ruled only the crate name; milestone 1196's [rule for
doors](1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md#open-doors) applies.

- D1, one crate or two with the I210. This is milestone 1199's D1, and one ruling covers both.
- D2, the crate name, as §333 (which convention should the partsfoundry Ethernet driver crates
  follow) ruled it on 2026-12-01 (UTC): `igc_ethernet`, after Intel's identifier for the I225 and
  I226 family. It assumes two crates under D1. The repository takes the crate's name.
- D3, the `LinkSpeed` variant. Provisional: `TwoAndAHalfGigabitsPerSecond`, the same as 1198's D4,
  and one ruling covers both.
- D4, the parts claimed. The I225 and I226 together, or one first. OpenBSD's `igc` claims both
  from one table and runs them through one path, and carries no time-sensitive networking, which
  the crate would not carry at first either.
- D5, the frame interface, as in 1196's D5.

## Recommended order among the five

Third of the five: 1196, 1199, 1200, 1198, then 1197. It follows the I210 because it descends from
it and inherits its rings; Intel's datasheet and permissive shared code put it ahead of the two
Realtek parts. No crate exists to measure demand against.

## Dependencies

- Milestone 1129, for the shared pieces in the list above.
- Milestone 1199, if D1 makes one crate; otherwise none.
- Decision 329 (one error convention for the library crates), option A.

Effort: M as a second chip in milestone 1199's crate; L alone. Either way, a bench machine.

## Done when

1. After the architect clears its review, a partsfoundry repository holds the crate, or milestone
   1199's crate claims these parts, with the Intel, Netgate and FreeBSD notices it follows.
2. The simulator tests bring-up, receive, transmit, stop and every failure path, and Kani proves
   the ring arithmetic with a falsification patch per harness.
3. Each device-written word named above gets a fuzz target.
4. Each claimed part sends and receives at 2.5 gigabits on a bench machine, and the run's log names
   the part and its id; an id with no run stays unclaimed.
5. Doors D1 to D5 each carry a ruling or a provisional answer.

No tag and no publish: each needs its own go.

## Index row

A `no_std`, sans-I/O driver crate for the Intel I225 and I226 at 2.5 gigabits, descended from the
I210's. No QEMU model; the simulator carries the tests until a bench machine runs it.
