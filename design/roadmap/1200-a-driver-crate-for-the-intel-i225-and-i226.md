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

Raised 2026-12-01 (UTC), one of five network driver crates the architect asked for that day
(1196 to 1200). This block is the Intel I225 and I226, the 2.5-gigabit parts Linux drives with
`igc`. The crate lands in partsfoundry first; nife's starter, grant and pin come after it, in a
later milestone of their own.

Why a stranger would want it: the I225 and I226 sit on Intel-chipset desktop boards and on small
firewall appliances. Milestone 87 (the x86_64 bare-metal machine) recorded the Protectli VP2430,
whose ports are I226-Vs, as its alternative. Milestone 494 (a driver for the network card a PC
actually has) lost its I225 and I226 option for want of an emulator. crates.io has no driver for
either part.

Reuse: none exists on crates.io. A search on 2026-12-01 (UTC) found no crate for the I225 or I226;
the crate named `igc` parses flight recorder files. The nearest is this block's sibling, the I210
crate of milestone 1199 (a driver crate for the Intel I210).

## What the crate is

A `no_std`, sans-I/O driver for the I225's and I226's descriptor engine, with no allocation. The
shape follows `partsfoundry/e1000e` and `partsfoundry/designware_ethernet`:

- a data plane that owns a caller's region by value, through
  `unsafe trait DirectMemoryAccessRegion`, whose `direct_memory_access_bus_address()` returns
  `memory_address_kinds::VirtualDeviceAddress`;
- a register-and-time trait like `Hardware`, so the crate never makes a volatile access;
- a `link` module with the ratified `LinkSpeed` variants and one more,
  `TwoAndAHalfGigabitsPerSecond`, provisional until a ruling names it;
- `StopError` with `into_inner`, and a stop that leaks the region with `mem::forget` when the
  device's GIO master status bit does not clear;
- a simulator under `#[cfg(test)]`, named `simulator` if the crate ever exports it (ruled
  2026-12-01 UTC);
- Kani harnesses over the ring arithmetic, each with a falsification patch;
- a fuzz target for every word the device writes: each advanced descriptor's write-back words, the
  interrupt cause, and the words the crate reads from the non-volatile memory;
- the crate-workflows template, and no mention of nife in crate text.

Linux's `igc_regs.h` puts queue n's `RDBAL` at `0x0C000 + n * 0x40`; FreeBSD's keeps the
`0x2800` alias for the first four queues, as the I210 does. Both reach the PHY through `MDIC` at
`0x20`, and both advertise 2.5 gigabits in clause 45 register 7.32 (Linux's `igc_phy.c`).

## Prior art

| source | revision | file | lines | licence |
|---|---|---|---|---|
| Linux | `torvalds/linux@19cc08c` (v7.4-rc5) | `drivers/net/ethernet/intel/igc/` | 18,798 | GPL-2.0 |
| FreeBSD | `freebsd/freebsd-src@5321904` | `sys/dev/igc/` | 13,140 | BSD-3-Clause (Intel, Netgate); `if_igc.c` BSD-2-Clause |
| OpenBSD | `openbsd/src@d726961` | `sys/dev/pci/if_igc.c`, `igc_*` | 2,823 and 6,263 | BSD-2-Clause; `igc_*` BSD-3-Clause (Intel, Netgate) |
| Redox | `redox-os/base@3f3e9c8` | none | none | none |
| crates.io | none | none | none | none |

Linux's `igc_hw.h` lists 16 ids: the I225 in LM, V, I, IT, LMVP and two K parts, the I226 in LM, V, IT,
K and LMVP parts, the I220-V, the I221-V and two blank-memory ids. OpenBSD's `igc` ports FreeBSD's
shared code.

## Datasheets and the source the crate would follow

Intel publishes datasheets for the I225 and I226. This block recalls that and did not fetch them.
The crate would follow the datasheet first and FreeBSD's or OpenBSD's shared code second. Under
the permissive-source notice rule it carries the Intel and Netgate BSD-3-Clause notice and, if it
follows `if_igc.c`, its BSD-2-Clause notice. Both licences already sit in partsfoundry through
`e1000e`.

## How it is tested without a board

QEMU 11.1.2 (`qemu/qemu@4fc49f4`, nife's `.qemu-version`) has no I225 or I226 model; `hw/net`
holds `e1000`, `e1000e` and `igb`, and no `igc`. Milestone 87 found the same and no model in
flight. The simulator carries every test until a bench machine with an I225 or I226 runs the crate.

If milestone 1199's door D1 makes one crate, QEMU's igb model tests the shared rings through the
82576 path, and only the I225's own registers and PHY wait for a bench.

## Size, and what comes from `e1000e`

`e1000e` at `partsfoundry/e1000e@825c823` holds 7,344 code lines. Its two largest files are the
Sunrise Point sequence (1,494 lines) and its simulator (1,145). OpenBSD's `igc` is 9,086 C lines.
A crate for the I225 and I226 alone needs 4,500 to 6,500 code lines; as a second chip inside
milestone 1199's crate, it adds 2,000 to 3,000. From `e1000e` it takes the data plane's ownership
shape, the stop and its GIO master wait, the clause 22 PHY reading over `MDIC`, the `link` module,
and the Kani and fuzz layout. From milestone 1199 it takes the advanced descriptor, if that crate
builds it first.

## Shared code instead of a per-crate copy

Each piece below would come from shared code rather than a copy in this crate. Each is an open
dependency on milestone 1129 (the combine review); none is decided here.

- The PHY's clause 22 registers and autonegotiation (IEEE 802.3). `e1000e`'s
  `physical_layer_device::registers` and `designware_ethernet`'s `management_data_io.rs` each
  define their own copy today. The I225 adds clause 45 register 7.32 for 2.5 gigabits, so a shared
  piece would need clause 45 too. 1129's table has no row for this yet; this block names it as a
  candidate.
- The link vocabulary: `LinkSpeed`, duplex and the link report. This crate adds
  `TwoAndAHalfGigabitsPerSecond`, as milestone 1198 (a driver crate for the Realtek RTL8125) does. No 1129 row yet.
- The DMA region trait and the register-and-time trait. 1129's table holds both open.
- The frame interface a network stack drives. Prior art is smoltcp's `phy::Device` and
  `embassy-net-driver`'s `Driver`, which has 1,000,432 recent downloads. nife's
  `components/src/nic_device.rs` wraps each transport into a smoltcp `Device` by hand. No 1129 row
  yet.
- Intel ring code shared with `e1000e` and milestone 1199, through one crate or a shared Intel
  queue crate (1199's D5).

Per chip, never shared: the I225's bring-up and reset, its flash reading, its PHY setup, and the
simulator.

## Open doors

None of these is decided. Each stays open until the architect rules it or, for a two-way door, the
maintainer records a provisional answer.

- D1, one crate or two with the I210. This is milestone 1199's D1, and one ruling covers both.
- D2, the crate name. Provisional: `intel_multi_gigabit_ethernet`. Alternatives: `igc`, after the
  Linux driver, as a repository name only, since crates.io has a crate by that name; and
  `intel_i225`. If D1 makes one crate, 1199's name covers both. The repository takes the crate's
  name.
- D3, the `LinkSpeed` variant. Provisional: `TwoAndAHalfGigabitsPerSecond`, the same as 1198's D4,
  and one ruling covers both.
- D4, the parts claimed. The I225 and I226 together, or one first. Linux's `igc` tells them apart
  (`igc_is_device_id_i225`, `igc_is_device_id_i226`) mostly for time-sensitive networking, which
  the crate would not carry at first.
- D5, the frame interface, as in 1196's D5.

## Recommended order among the five

Third of the five: 1196, 1199, 1200, 1198, then 1197. It follows the I210 because it descends from
it and inherits its rings; Intel's datasheet and permissive shared code put it ahead of the two
Realtek parts. No crate exists to measure demand against.

## Dependencies

- Milestone 1129's shared decisions for the PHY registers, link vocabulary, DMA region, register
  access and frame interface.
- Milestone 1199, if D1 makes one crate; otherwise none.
- Decision 329 (one error convention for the library crates), option A.

Effort: M as a second chip in milestone 1199's crate; L alone. Either way, a bench machine.

## Done when

1. A partsfoundry repository holds the crate, or milestone 1199's crate claims these parts, after
   the architect clears its review, with the Intel, Netgate and FreeBSD notices it follows.
2. The simulator tests bring-up, receive, transmit, stop and every failure path, and Kani proves
   the ring arithmetic with a falsification patch per harness.
3. A fuzz target covers every device-written word named above.
4. Each claimed part sends and receives at 2.5 gigabits on a bench machine, and the run's log names
   the part and its id; an id with no run stays unclaimed.
5. Doors D1 to D5 each carry a ruling or a provisional answer.

No tag and no publish: each needs its own go.

## Index row

A `no_std`, sans-I/O driver crate for the Intel I225 and I226 at 2.5 gigabits, descended from the
I210's. No QEMU model; the simulator carries the tests until a bench machine runs it.
