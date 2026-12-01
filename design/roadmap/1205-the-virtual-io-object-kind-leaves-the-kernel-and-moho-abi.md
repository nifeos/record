---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1202, 1203, 1204
decision_dependencies: 332
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1205. The `VirtualIo` object kind leaves the kernel and `moho_abi`

*(The number, title and slug are provisional.)*

Raised 2026-12-01 (UTC) by lane `lane/virtio-off-kernel-mediation`, writing journey 7 (every virtio
driver is confined by an IOMMU, and the kernel mediates none) for §332 (whether the virtio drivers
leave kernel mediation).

Reuse: none needed; this milestone removes code. The direct grant it leaves in place is milestone
1062 (the device control planes leave the kernel) step 7's.

## Why it stands on its own

§332 removes the mediated grant from the kernel. When milestones 1202, 1203 and 1204 are built, no
starter registers a `VirtualIo` object, no runner attaches a device that needs one, and no test
asserts its refusals. What is left is dead code in the trusted base and four methods in the binary
interface.

## The work, in order

Counts are at nife main 7a5013d41.

1. In `nifeos/moho_abi`, through its own pull request: the methods `READ_REGISTER` (0x0B00),
   `WRITE_REGISTER` (0x0B01), `SETUP_QUEUE` (0x0B02) and `NOTIFY` (0x0B03), and the fixed ring
   layout in `moho_abi::virtual_io`, leave. Their numbers stay reserved and are never reused.
2. In nife, in a separate pull request that moves the `moho_abi` pin to the landed commit:
   - the kernel side, about 1,190 lines: `kernel/src/virtual_io.rs` from its "DMA confinement"
     banner on (1,011 lines), `virtual_io_direct_memory_access.rs` (33), `virtual_io_invoke` (27),
     the `VirtualIo` object variant (about 25), and the two attacker starters if 1204 left them;
   - the eleven `virtual_io::register` calls in nine files, each starter keeping only its direct
     path;
   - `user_mode_runtime::virtual_io` (165 lines), and the mediated path in the five drivers (21
     call sites: block_driver_roles 4, entropy 4, gpu_driver 4, keyboard_driver 5,
     virtual_io_net_transport 4).
3. The virtio-mmio enumeration (214 lines) and the PCI virtio finders in `pci.rs` (323 lines) stay
   until milestone 1064 moves enumeration out. The virtio-mmio enumeration now only reports a device
   and starts no driver for it.
4. `notes/dma.md` and §18 (the PCIe transport)'s transport seam are updated to say no kernel path
   validates a virtio descriptor.

Effort: M, a guess. The lines removed are measured above, and nothing new is written.

## Done when

1. `grep -rn VirtualIo kernel/` in nife finds nothing, and `moho_abi` has no `virtual_io` module.
2. Methods 0x0B00 to 0x0B03 are reserved in `moho_abi` and documented as never reused.
3. Every gate passes on aarch64, riscv64 and x86_64.

## Index row

The kernel still carries the `VirtualIo` object, its shadow ring and descriptor check, and four
binary-interface methods, after no driver uses them. This removes them, first from `moho_abi` and
then from nife with its pin moved, about 1,190 kernel lines and 165 runtime lines. It is the last
step of journey 7.
