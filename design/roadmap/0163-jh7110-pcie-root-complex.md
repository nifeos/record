---
status: PARTIAL
raised: 2026-08-25
milestone_dependencies: none
decision_dependencies: none
machine_requirements: JH7110 silicon
specific_machine: radon (the first run, with a drive in the M.2 slot)
needs_person: yes
---
# 163. The JH7110's PCIe root complex: a real driver for the PLDA XpressRICH controller

Milestone 53 (board peripherals), `notes/visionfive2.md`'s "PCIe" row and §86 (the NVMe driver
leaves the kernel) each name this as needing its own milestone. This block is that milestone.

## What it needs

Drive the JH7110's PCIe root complex, a PLDA XpressRICH controller wrapped in StarFive glue
(`starfive,jh7110-pcie` in mainline device trees), so that the kernel's existing PCI path
(`memory::pci_regions`, `mmu::map_everything` step 9, `kernel/src/pci.rs`) finds the devices behind
it. QEMU's `pci-host-ecam-generic` is a different device: firmware there leaves a working
Enhanced Configuration Access Mechanism (ECAM) window, and nothing on the JH7110 does until the
bridge is brought up and its address translation is programmed.

The JH7110 has two ports. On a VisionFive 2, port 1 (`pcie@9c0000000`) is the M.2 M-key slot and
port 0 (`pcie@940000000`) carries the VL805 USB 3 controller. The first target is port 1, because
the NVMe path behind it is already built (§86, option 2a) and polls, so it needs no interrupt to
give a first data point. Port 0 is what §260 (radon's block server serves a USB drive) waits for.

## Why it matters, and what it unblocks

- §86 asks for a second data point beyond QEMU, to tell which parts of the NVMe capability contract
  are QEMU artifacts. A real NVMe drive behind a real root complex is that data point.
- Milestone 53's storage half on the VisionFive 2 is NVMe over PCIe.
- §260's storage path runs through port 0 and the VL805.

## Sources

OpenBSD drives this controller (`starfive,jh7110-pcie`) with `stfpcie.c` for the bridge and the
StarFive glue and `stfpciephy.c` for the PHY's tuning writes (`sys/arch/riscv64/dev/` at
`openbsd/src@67bfa48`, ISC). NetBSD's `jh7110_pcie.c` and `jh7110_pciephy.c`
(`sys/arch/riscv/starfive/` at `NetBSD/src@9a62250`) and FreeBSD's
`sys/riscv/starfive/jh7110_pcie.c` (`freebsd/freebsd-src@f5f924ebd309`) are the cross-checks. The
crate takes its bring-up order from NetBSD's `jh7110_pcie_host_init` and then
`jh7110_pcie_atr_init`, with the two differences under steps 6 and 8.

Three more sources fill what the drivers leave unnamed. Microchip's PolarFire bare-metal library
(`pf_pcie_regs.h` and `pf_pcie_types.h` at `3b8e2574ff56`) drives the same PLDA bridge;
`pf_pcie_types.h` gives a translation size field `n` as 2^(n+1) bytes. The JH7110 manual
(`JH7110-TRMEN-001`) gives the memory map and the STG and SYS syscon fields. StarFive's U-Boot tree
(`starfive_visionfive2.dts` at `c4c67bb66ae6`) gives the PERST# pins, 26 for port 0 and 28 for
port 1.

nife's `crates/jh7110_pci_express` is re-derived from these sources, and its `doc(alias)` names
carry their spellings. Steps 2 and 3 below agree with OpenBSD's `stfpcie_attach` in order and
value. Where the other steps differ from OpenBSD, the list says what the crate does and, where one
exists, why; each item marked unsettled waits for a board run or a source:

- Step 1: OpenBSD and NetBSD write only the two PHY tuning words, `0x91` at `0x28` and `0x0c` at
  `0x80`, on either port. Every port-0 syscon value the crate writes is the manual's reset value.
  Unsettled: on port 0 only, the crate clears bit 4 of PHY word `0x7c`, which NetBSD names
  `PCIE_USB3_PHY_PLL_CTL` and neither BSD writes.
- Step 4: OpenBSD makes the PERST# pin an output, which also clears the pad's input, Schmitt
  trigger and pull bits, and then drives it. The crate writes the output value first, then the
  enable, and leaves the pad configuration as it was (BUGS in the note).
- Step 5: OpenBSD's AXI select masks are 19 bits wide (`0x7ffff`), and the write select's overlaps
  bit 18 of the clock source field. The crate's are 15 bits wide (`0x7fff`), as NetBSD's are.
- Step 6: OpenBSD does not zero the root port's BAR0 and BAR1; FreeBSD zeroes both, and so does
  the crate. FreeBSD also hides them from configuration reads, which the crate does not; its
  simulation answers zero there where FreeBSD answers all ones. OpenBSD writes the whole
  identifier word, which zeroes the revision the crate keeps. OpenBSD and NetBSD set the 64-bit
  prefetchable bit before they clear LTR; the crate clears LTR first, as FreeBSD does, and the two
  writes touch different words.
- Step 7: the crate polls up to 100 times 1 ms apart, as OpenBSD and NetBSD do. Unsettled: it also
  waits 100 ms after the release, which OpenBSD does not, cited to the PCI Express base
  specification, section 6.6.1. Unsettled: all three BSDs read bit 5 of the port's STG word (`0x1b8`
  for port 0) as data link active, and the manual lists the word only as a test output.
- Step 8: OpenBSD programs the translation windows before the wait and the release. NetBSD
  programs them after the link poll and skips them when the link stays down; the crate programs
  them after the poll in either case, as OpenBSD programs them whatever the link does. Per
  PolarFire, the crate's size field, log2 of the size less one, is right. OpenBSD's `flsl() - 1`
  and NetBSD's memory-window field, `ilog2` with its `- 1` commented out, are each one too large.
  OpenBSD maps range 0 into every memory entry, where the crate maps the prefetchable range in
  entry 2. The crate opens inbound entry 0 over all of memory, as NetBSD's `jh7110_pcie_atr_init`
  and FreeBSD's `jh7110_pcie_set_atr` do; OpenBSD's driver does not write the entry.
- Unsettled: inbound entry 0's size. At `c033dbd61c` the crate ORs its size field `0x25` into a
  word that reads `0x3b` on radon, and the result, `0x7b`, holds `0x3d`: 2^62 bytes by PolarFire's encoding, where
  `0x25` is 2^38. NetBSD and FreeBSD OR too. What the hardware does with `0x3d`, and whether it
  needs the write, is unknown; every boot made the write.
- Unsettled: the crate's `PortNumber::mainline` constants, which only its tests and simulation use,
  give 1 MiB and 16 MiB bridge and configuration windows, as the upstream device tree's `reg` does.
  The manual's memory map and StarFive's U-Boot tree give 16 MiB and 256 MiB. A kernel fallback to
  constants, which the first board step below may call for, settles which.

Before PERST#, OpenBSD also masks and acknowledges the bridge's interrupts and applies the pins'
`default` configuration; the crate does neither.

## The bring-up, in order

As the crate does it:

1. PHY into PCIe mode: tuning words at PHY `0x28` and `0x80`. Port 0 also clears the STG syscon's
   mode field and USB 3 PHY bit, sets its bus-width field to 2, clears the SYS syscon's split-reset
   bit and clears bit 4 of PHY word `0x7c`. Port 1's PHY has no syscon arguments in the tree, so
   only the tuning writes apply.
2. STG syscon: set `K_RP_NEP`, select the reference clock source (2), set `CLKREQ`.
3. Clocks on and resets released: `NOC_BUS_STG_AXI` in SYS, and the port's `TL`, `AXI_MST0` and
   `APB` clocks and six resets in STG.
4. Assert PERST# (the port's `perst-gpios`, active low).
5. Disable PHY functions 1 to 3 through the STG syscon's `AR` and `AW` selects and the bridge's
   `PCIE_PCI_IOV_DW0`, then clear both selects.
6. Bridge: enable the root port (`GEN_SETTINGS`), zero the root port's BAR0 and BAR1, set the class
   to PCI-to-PCI bridge, disable LTR messages, advertise 64-bit prefetchable windows.
7. Wait 100 ms, release PERST#, wait 100 ms, then poll the STG syscon's `DATA_LINK_ACTIVE` up to
   100 times 1 ms apart.
8. ATR window 0 maps the `cfg` window as the configuration interface, which makes it ECAM-shaped.
   Window 1 maps the 32-bit memory range one to one; window 2 the 64-bit prefetchable range.
   Inbound entry 0 opens over all of memory (size field `0x25`, 2^38 bytes), so a device's DMA
   reaches it.
9. Root port at `00:00.0`: primary bus 0, secondary 1, subordinate 1; memory base and limit
   covering the 32-bit window; memory decoding and bus mastering on. Nothing in the kernel assigns
   bridge buses today (`pci.rs` reads them), and the NVMe controller sits at bus 1.
10. Record `(cfg, mem32)` with `memory::record_pci_regions`, so `pci::survey` lists the drive and
    `pci::find_nvme_device` finds the controller. Step 6f of `map_everything` has already mapped
    both, because the record comes after the fine map.

## Steps that need no hardware

- [x] The register layout and the bring-up as a pure crate, `crates/jh7110_pci_express`
      (name provisional). It holds the offsets and bits, the ATR window encoder, the ordered
      sequence over an injected register bus, the link-up check, and root-port bus and window
      assignment.
- [x] A simulated root complex in that crate's tests. Its link comes up only after a correct
      sequence, and its `cfg` window decodes as ECAM only once ATR window 0 maps it. Its NVMe
      endpoint at `01:00.0` answers only once the root port forwards bus 1, and the tests run
      `pci_configuration_space::walk` over it.
- [x] Kani harnesses for the ATR window encoder (size field, alignment, enable bit) and the bridge
      bus-number word.
- [x] `machine_discovery::jh7110::pci_express`: each enabled `starfive,jh7110-pcie` node's `cfg` and
      `apb` windows by `reg-names`, its 32-bit and prefetchable ranges, its PERST# GPIO, and which
      port it is.
- [x] `jh7110_clock_and_reset`: the PCIe clocks and resets of each port as constants and plans.
- [x] Kernel wiring: `memory` records the port, `mmu::map_everything` maps its bridge, syscon, PHY
      and GPIO pages, a kernel driver walks the plan before the PCI survey, and records the regions.
      QEMU's `virt` names no such node, so every CI boot is unchanged.
- [x] `notes/jh7110-pci-express-bench.md`: the bench steps for a person.

## Steps that need the board

- [x] The vendor U-Boot's tree: whether it carries a `starfive,jh7110-pcie` node in mainline's shape
      (`reg-names`, `ranges`, `perst-gpios`). If not, the kernel needs a fallback to the constants,
      as the clock and reset discovery has. Radon's carries none: both its PCIe nodes say `disabled`
      with the compatible `plda,pci-xpressrich3-axi`.
- [ ] A bring-up from the firmware's own tree. The evidence below comes from a U-Boot script that
      adds a mainline-shaped node to a copy of the tree, so a stock boot still leaves the port off.
      "The ruling on the firmware's tree" below says which tree closes this.
- [x] Link up on port 1 with a drive fitted: the `DATA_LINK_ACTIVE` poll succeeds within its
      100 reads 1 ms apart. Up at the first read in six boots, five of them cold
      (`bench/radon-2026-12-03` in nifeos/nife).
- [x] Enumeration: `00:00.0` reads as a bridge and `01:00.0` as class `0x010802`.
- [ ] Enumeration without aliases: the bridge answers device numbers 1 to 31 on bus 1 with the
      same drive, so the walk lists 33 functions.
- [x] The NVMe path's identify and a read, through `pci::find_nvme_device`. The read is the
      first test of the inbound window. DMA lands and repeats; five boots agree.
- [ ] Compare the read's data with another machine's reading of the same blocks.
- [ ] Port 0 and the VL805, for §260.

## Open decisions

These are the lane's provisional choices. Each is a two-way door: nothing outside the tree depends
on it yet.

1. **Where the bring-up runs.** Recommended: in the kernel, beside `pci.rs`, on the boot thread
   before the PCI survey. Enumeration, BAR placement and the ECAM mapping are already kernel work,
   and the bring-up is one pass at boot. The alternative is a root-complex server under milestone
   1062's device control planes, which would also move enumeration out; that is a larger change
   than this milestone and can follow it.
2. **One port or two.** Recommended: port 1 only for now. `memory::pci_regions` holds one host, so
   two ports need `pci.rs` to carry two ECAM windows and two segment numbers. Port 0 follows with
   that change.
3. **Clocks and resets through the kernel's own walk.** Recommended: the kernel's
   `drivers::jh7110_clock_and_reset::bring_up`, as the watchdog uses it, rather than the clock and
   reset server, because the bring-up runs before any server is spawned. The single-writer argument
   that walk documents still holds: both run on the boot thread.
4. **PERST# through the GPIO controller's output registers directly.** The tree has no JH7110 GPIO
   driver. Recommended: the crate writes the one pin's output and output-enable fields, as
   OpenBSD's `stfpinctrl_jh7110_config_pin` and `stfpinctrl_jh7110_set_pin` do, rather than adding
   a GPIO driver for one pin.

## The ruling on the firmware's tree

Ruled 2026-12-03 (UTC): on radon (the VisionFive 2) the PCIe port is turned on by a firmware tree
that describes it, and not by an exception in nife that overrides a firmware `disabled`. The
alternative was an exception gated to this board. The ruling does not authorize flashing anything.
Writing the board's flash needs its own explicit go-ahead.

So the kernel keeps reading a `disabled` port as off, and the open item above waits for a tree
from the firmware in mainline's shape.

## Follow-on

- **Outstanding.** Each unticked item under "Steps that need the board". Radon has an NVMe drive in
  its M.2 slot. `notes/jh7110-pci-express-bench.md` is the runbook, and
  `notes/jh7110-pci-express-bench-results.md` holds the results and their limits.
- **Outstanding.** Port 0 and the VL805, which need `pci.rs` to carry two hosts.
- **Outstanding.** Settle the items marked unsettled under Sources: PHY word `0x7c` bit 4, the
  wait after PERST#, the meaning of the link status bit, inbound entry 0's size and the fallback
  window sizes.
- **Done.** The NVMe path on a board booted over the network. The NVMe server starts only for the
  disk tree, which starts only beside a file service, and the file service takes an NVMe disk only
  on a machine that booted from one (`memory::booted_from_nvme`, set on x86_64 only). So the
  identify and read under "Steps that need the board" run from a second boot, a bench boot built
  with the `disk_read_bench` feature, which starts the NVMe server alone and reads through the
  disk tree's window ([bench-boots.md](../../notes/bench-boots.md)).
- **Milestone 1179.** The way to `/disk/nvme0` at the prompt of a board booted over the network is
  milestone 1179 (a disk tree with no file service). It needs an architect's ruling first.

## Index row

The JH7110's PLDA XpressRICH root complex, brought up from the kernel so that the existing PCI path
finds the devices behind it: the M.2 NVMe slot first, then the VL805 USB 3 controller. It gives
§86 its real-hardware data point and milestone 53 and §260 their storage path on the VisionFive 2.
