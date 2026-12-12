# §86: a userspace DMA driver on a machine without an IOMMU

Ruled 2026-12-09 (UTC). An appendix to
[§86](../0086-el0-nvme-driver.md#without-an-iommu-the-same-terms-for-every-userspace-dma-driver).

Every userspace DMA driver (the GMAC on the JH7110, e1000e, NVMe and any later one) gets the terms
that [door 4 of the USB mass-storage milestone](../../roadmap/0859-usb-mass-storage/doors.md)
rules for the USB host server, on a machine without an IOMMU:

- The kernel refuses to start the driver by default.
- The driver runs only when the board has a bench-proof constant in the kernel and an opt-in that
  only the machine's owner sets. The distribution and the card writer never set it.
- When the driver runs, it logs that nothing confines the device.

## The opt-in is a kernel command-line word

Ruled 2026-12-09 (UTC). The opt-in is a word on the kernel command line, which the owner's boot
script writes (a U-Boot `bootargs`, for example). Facts the loader supplies already travel as
command-line words, as [milestone 999 (how the loader hands the kernel two digests)](../../roadmap/0999-how-the-loader-hands-the-kernel-two-digests.md#question-1-the-bytes-of-the-handoff)
rules for `nife.progenitor=`, so this adds no channel. The word is `nife.unconfined=`, read beside
`nife.progenitor=` by the kernel's `kernel/src/unconfined_device.rs`. The card writer refuses it
(`refuse_the_owners_word` in `xtask/src/board.rs`), so a card it makes boots with every unconfined
driver refused until the owner adds the word by hand.

Name: provisional, for `nife.unconfined`. It says what the owner accepts: a device that runs
unconfined.

Not taken: a build feature, which bakes the opt-in into an image anyone can share; and a U-Boot
environment variable read through the device tree, a second channel for the same kind of fact.

## The word lists the drivers it frees

Ruled 2026-12-09 (UTC). The word lists the drivers it frees, one kernel driver word each, as in
`nife.unconfined=designware_ethernet,usb_host`. The kernel's words are `usb_host`,
`designware_ethernet`, `e1000e`, `non_volatile_memory_express`, `designware_mobile_storage`,
`virtual_io_mmio` and `pulse_width_modulation_audio` (`Driver::word` in
`crates/machine_discovery/src/unconfined_direct_memory_access.rs`).
A driver the word does not list refuses to start, even when the board has a bench-proof constant
for it. One bare word that frees every driver with a constant is not taken.

## The first bench run of a driver

Ruled 2026-12-10 (UTC). A driver has no bench-proof entry until it has run on a board, and it
cannot run on a board without one. A bench build closes that circle, and nothing else does:

- A build flag adds one named driver, the driver under test, to the kernel's table of bench proofs.
  Only a bench build sets it. The owner's `nife.unconfined=<driver>` word must still list the
  driver, and the driver still logs that nothing confines the device.
- Release and distribution images never carry the flag. The distribution and the card writer
  cannot set it, and a release build of a kernel that carries it fails a check.
- The bench run is the proof. The driver's permanent entry in the table follows in an ordinary
  change that cites the run's log.
- Not taken: a runtime opt-in that admits a driver with no entry (a second, "unproven" word, or the
  owner's word alone in a probe build), and a permanent entry added before the run.

Prior art. FreeBSD's bhyve refuses PCI passthrough without VT-d or AMD-Vi. As a Linux cross-check,
VFIO's `enable_unsafe_noiommu_mode` is opt-in and taints the kernel.

Consequence: JH7110 boards have no network out of the box. A bench boot script sets the opt-in.
