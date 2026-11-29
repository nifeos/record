---
status: NOT-STARTED
raised: 2026-11-29
milestone_dependencies: 1181, 1129
decision_dependencies: none
machine_requirements: an 82574L, which QEMU's e1000e model emulates; an x86_64 PC with an I219 for the unchanged path
specific_machine: xenon (its I219 must run as before)
needs_person: no
---
# 1185. The `e1000e` driver spreads receive across the 82574L's two queues

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1185-1190-e1000e-feature-milestones`.)*

Raised 2026-11-29 (UTC). `partsfoundry/e1000e` at `db87eec` (0.1.0-pre.5) runs one receive and one
transmit queue, and its README's BUGS says so.

Why a stranger would want it: on an 82574L, receive-side scaling hashes each flow to one of two
queues, so two harts can each drain a queue. The hash itself, written into each receive descriptor,
also lets a stack pick a socket without hashing the headers again.

Reuse: the crate's `DataPlane`, its layout and its register map. A search of the roadmap for
`RSS`, `receive-side scaling`, `queue` and `MRQC` found milestones 30, 35 and 215, which are about
virtio and the x86_64 interrupt route, and no `e1000e` milestone.

## What the hardware has

- The 82574L has two receive and two transmit queues. FreeBSD `sys/dev/e1000/if_em.c`
  (`freebsd/freebsd-src` main at `7dac8828428d`), `em_set_num_queues`, gives it two and every other
  em(4) part one. `em_initialize_rss_mapping` writes the key (RSSRK), spreads the redirection table
  (RETA) over the queues and sets `E1000_MRQC_RSS_ENABLE_2Q`. FreeBSD takes MSI-X on the 82574L
  only.
- Linux `drivers/net/ethernet/intel/e1000e` (`torvalds/linux` v7.0, commit `028ef9c96e96`) sets
  `FLAG_HAS_MSIX` only for the 82574 (`82571.c`) and gives it three vectors through IVAR: receive,
  transmit, and other. Its `e1000e_setup_rss_hash` (`netdev.c`) writes RETA all zero, "Direct all
  traffic to queue 0", so Linux runs one queue and keeps RSS for the hash alone.
- Both use extended receive descriptors for the hash; the crate uses legacy ones.
- The I219: neither driver runs a second queue on any PCH part, and neither gives the I219 MSI-X.
  This lane read the drivers and not the I219 datasheet, so whether the silicon has a second queue
  is the milestone's first finding to write down.
- QEMU's e1000e model (`hw/net/e1000e_core.h`, v11.1.4) has `E1000E_NUM_QUEUES` 2, MRQC and RSS,
  so the 82574L half can run in a gate without hardware.

## The interface it changes

Recommended: one `DataPlane` per queue pair, each over its own region and its own `Tails`. Beside
it come new public constants for queue 1's registers (`0x2900` and `0x3900` pages in Linux's
`regs.h`), an RSS set-up function, and an extended-descriptor receive that returns the hash. Each is an addition,
so the door is two-way, and the 0.1.0 tag does not wait on it. It is one-way only if milestone
1129's doorbells-and-tails decision, or 1145's D5, gives `Tails` a queue index instead; this
milestone then follows that ruling.

## Dependencies

- Milestone 1181 (receive by interrupt), since a queue a hart sleeps on needs its own wake.
- A vector per queue. Milestone 215 (a PCI function's interrupt reaches nothing on x86_64) gave
  the kernel `function_interrupt`, which hands a function one MSI or MSI-X vector. A second vector
  is kernel work this milestone does or raises.
- Milestone 1129 (the combine review)'s shared decisions on DMA regions and on doorbells and tails.

Effort: M for the crate and the QEMU gate, M for the second vector in the kernel.

## Done when

Under QEMU's e1000e, two flows whose hashes land on different queues arrive on both queues, the
hash in each descriptor matches the Toeplitz hash of its headers under the key written, and
`net_stack` serves both. On xenon the I219 runs one queue, and the network bench's receive rate
is no lower than 1181's.

## Index row

`e1000e` runs one receive queue. The 82574L has two, which FreeBSD spreads by receive-side scaling
and Linux uses for the hash alone; the I219 runs one in both. One data plane per queue pair keeps
the change additive, with a second vector per function in the kernel.
