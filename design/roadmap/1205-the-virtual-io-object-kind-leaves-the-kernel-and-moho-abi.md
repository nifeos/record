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

Raised 2026-12-01 (UTC) by lane `lane/virtio-off-kernel-mediation`. It is step 11 of [journey 7](../journeys/07-every-virtual-io-driver-confined-by-an-iommu.md),
its last step, which orders the work of §332 (whether the virtio drivers leave kernel mediation).

Reuse: considered the direct grant of milestone 1062 (the device control planes leave the kernel)
step 7, which stays and is what every driver uses afterwards; no outside code applies, since this
milestone removes code.

## Why it stands on its own

§332 removes the mediated grant from the kernel. Once milestones 1202, 1203 and 1204 reach `BUILT`,
no starter registers a `VirtualIo` object, no runner attaches a device that needs one, and no test
asserts its refusals. What remains is dead code in the trusted base and four methods in the binary
interface.

## The work, in order

Counts are at nife main 7a5013d41.

1. In `nifeos/moho_abi`, through its own pull request: the methods `READ_REGISTER` (0x0B00),
   `WRITE_REGISTER` (0x0B01), `SETUP_QUEUE` (0x0B02) and `NOTIFY` (0x0B03), and the fixed ring
   layout in `moho_abi::virtual_io`, leave. Their numbers stay reserved and are never reused.
2. In nife, a separate pull request moves the `moho_abi` pin to the release tag that carries step 1
   and removes the kernel side, about 1,190 lines. That is `kernel/src/virtual_io.rs` from its "DMA confinement"
   banner on (1,011 lines), `virtual_io_direct_memory_access.rs` (33), `virtual_io_invoke` (27),
   and the `VirtualIo` object variant (about 25), with the two attacker starters if 1204 left them.
3. The same pull request turns the eleven `virtual_io::register` calls in nine files into direct
   grants alone. It removes `user_mode_runtime::virtual_io` (165 lines) and the mediated path in
   the five drivers: 21 call sites, four each in block_driver_roles, entropy, gpu_driver and
   virtual_io_net_transport, and five in keyboard_driver.
4. The virtio-mmio enumeration (214 lines) and the PCI virtio finders in `pci.rs` (323 lines) stay
   until milestone 1064 (PCI enumeration leaves the kernel) moves enumeration out. The virtio-mmio enumeration now only reports a device
   and starts no driver for it.
5. A lane updates `notes/dma.md` and §18 (the PCIe transport)'s transport seam to say no kernel
   path validates a virtio descriptor.

Effort: M, a guess. The counts above measure what leaves, and the milestone writes nothing new.

## Done when

1. `grep -rn VirtualIo kernel/` in nife finds nothing, and `moho_abi` has no `virtual_io` module.
2. `moho_abi` reserves methods 0x0B00 to 0x0B03 and documents that no method reuses them.
3. Every gate passes on aarch64, riscv64 and x86_64.

## Index row

The kernel still carries the `VirtualIo` object, its shadow ring and descriptor check, and four
binary-interface methods, after no driver uses them. This removes them, first from `moho_abi` and
then from nife with its pin moved, about 1,190 kernel lines and 165 runtime lines.
