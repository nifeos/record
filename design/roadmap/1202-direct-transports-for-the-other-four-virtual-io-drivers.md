---
status: BUILT
built: 2026-12-05
raised: 2026-12-01
---
# 1202. Direct transports for the other four virtio drivers

*(The number, title and slug are provisional.)*

Raised 2026-12-01 (UTC) by lane `lane/virtio-off-kernel-mediation`. It is step 2 of [journey 7](../journeys/07-every-virtual-io-driver-confined-by-an-iommu.md),
the step that gives four drivers a direct path, which orders the work of §332 (whether the virtio drivers leave kernel mediation).

Reuse: the block driver's `direct` module (`components/src/block_driver_roles.rs`, 242 lines at
nife main 7a5013d41), the `driver_process_contract::virtual_io` handoff, and the starter's
carve-out in `kernel/src/user/virtual_io_grant.rs`, all built under milestone 1062 (the device
control planes leave the kernel) step 7. Milestone 1196 (a virtio-net driver crate that lays out its
own queues) is a candidate for the network driver's transport once it lands; this milestone does
not wait for it.

## Why it stands on its own

Milestone 1062 step 7 built the direct grant and one driver that uses it. A driver needs a direct
transport before a starter can grant it a PCI function directly. 1062's done-when 5 (each starter
grants as the default states) waits on this milestone.

## The work, in order

1. Move the block driver's `direct` transport where the other four drivers can use it, with its
   tests, so the five share one copy.
2. A direct transport in each of `components/src/keyboard_driver.rs`, `gpu_driver.rs`,
   `entropy.rs` and `virtual_io_net_transport.rs`. Each keeps its mediated path until milestone
   1205 (the `VirtualIo` object kind leaves the kernel and `moho_abi`) removes it.
3. The starters under `kernel/src/user/` call `choose` for a PCI function and grant direct where
   it answers so: `keyboard_service.rs`, `display_service.rs`, `entropy_service.rs`, and
   `start_net_pci` and `start_net_server_pci` in `virtual_io_service.rs`.
4. A system test per driver on each architecture that attaches its PCI function behind an IOMMU,
   run on the direct grant.
5. `spawn_block_server` in `kernel/src/user/fs_service/wiring.rs` calls `choose`, with a system test
   that asserts the grant.
6. The four starters that build no driver themselves, and hand a PCI function on as capabilities,
   grant it direct: `grant_file_system_disk` in `kernel/src/user/progenitor_boot.rs`,
   `wire_disk_zero` in `kernel/src/user/self_test_hand_over.rs`, and `wire_device` in both
   `display_service.rs` and `keyboard_service.rs`, which `wire_graphics` calls for the progenitor.
   This step first settles how a hand-over carries the register pages, the DMA region and the device
   handoff record, and a system test of each asserts the grant.

Effort: about 1,000 user-side lines, an estimate from the block driver's 242-line `direct`
module times four, less what step 1 shares, for steps 1 to 4. M, a guess. Step 5 is small, and
step 6 has no estimate.

## What is built

Step 1 is at `nifeos/nife@28e15544d` (nifeos/nife#4308). The direct transport lives in
`components/src/virtual_io_direct_transport.rs`, with its tests. The block driver uses it from
there. `EitherGrant` in the same module reaches a driver's registers, queues and doorbell through
either grant. Each driver keeps one code path.

The four drivers have steps 2 to 4, at the commits the follow-on lists. The device handoff record
is `crates/driver_process_contract/src/device_hand_off.rs`. The PCI starters of the disk roles,
entropy source, network driver and network server call `choose`, and so do the starters that build
the keyboard and display drivers for the kernel. A system test of the disk's read role and of each
other driver asserts the direct grant wherever an IOMMU confines the function.

Step 5 is at `nifeos/nife@09692799e` (nifeos/nife#4454). `spawn_block_server` calls `choose`, and
the block driver serves on either grant. `the_disk_surveyor_reads_a_table_gptfdisk_wrote` asserts
that the GPT (GUID Partition Table) disk's server is not mediated on a PCI function while the IOMMU
is active. On the runner that requires the x86_64 fixtures, it asserts that the server is direct
exactly when the IOMMU is active. `choose` also answers mediated for a function the carve-out table
does not remember once its 16 slots are full. Its three earlier conditions are no confining IOMMU,
no `VIRTIO_F_ACCESS_PLATFORM`, and no register window.

Step 6 is at the commits the follow-on lists. A hand-over carries a direct grant as a `DeviceFrame`
run over the function's register window, its DMA run, and a version 2 device handoff record. The
record also holds the three packed handoff words, so a starter passes a direct driver no spawn words. The
progenitor receives them on a boot page of kind 14, `DEVICE_HAND_OFF`, and its builder resets the
device before each build of the driver. Every starter that reaches a virtio PCI function calls `choose`
or `choose_for_hand_over` first, except the feature-gated doorbell bench. It grants the function
mediated only when that answers so or a direct carve is refused.

## Done when

1. On x86_64, every virtio function the runner attaches runs on the direct grant.
2. On aarch64 and riscv64, every virtio-pci function the runners attach runs on the direct grant,
   and every virtio-mmio device stays mediated.
3. The existing virtio gates pass on every architecture, with no test weakened.

## Follow-on

- **Done.** The entropy service at `nifeos/nife@a8fd7918e` (nifeos/nife#4310), the keyboard at
  `nifeos/nife@a7fab7035` (nifeos/nife#4311) and the display at `nifeos/nife@c033dbd61`
  (nifeos/nife#4315). The starter that builds each driver calls `choose`, and a test asserts the
  direct grant.
- **Done.** The GPU's DMA region holds the scanout surface, past the 16 pages a direct grant maps
  one by one. Its starter maps the region as one spawn-time run instead (nifeos/nife#4315).
- **Done.** The device handoff record, ruled 2026-12-02 (UTC). What a direct handoff
  cannot carry goes on a read-only page the starter writes and lists as a startup-page window
  kind, not in the DMA region the device can write. Its header holds a version, the virtio device
  type and the role. Role numbers repeat across drivers, so the type and the role together name a
  role. One typed block for that role follows, or nothing for a role with no arguments. The
  starter and the driver share one definition of each block, and a driver refuses any other
  version, type or role and any byte past the block. The format is provisional and in-image. It
  needs a second ruling before the first driver package is built outside nife's repository. Every
  direct driver (entropy, keyboard, display, disk and network) checks the record before it touches
  the device. The network driver and server go direct, the server's block being its port grant,
  and so does the GPU's backing-escape role, whose block is its victim frame. At
  `nifeos/nife@070fb6bd6` (nifeos/nife#4349).
- **Done.** The four starters step 6 names grant direct through `choose_for_hand_over` and
  `stage_direct` in `kernel/src/user/progenitor_boot.rs`. The device handoff record's version 2 is
  at `nifeos/nife@2255bc15f4` (nifeos/nife#4513). `grant_file_system_disk` grants the disk whose
  driver the progenitor restarts, at `nifeos/nife@f1b0c94ba7` (nifeos/nife#4514). `grant_display`
  and `grant_keyboard` grant the GPU and keyboard whose drivers a `graphical_terminal` launch
  builds, at `nifeos/nife@e9eb65fc70` (nifeos/nife#4516); `wire_device` in `display_service.rs`
  and `keyboard_service.rs` is their mediated fallback. `wire_disk_zero` grants the self-test its
  disk, at `nifeos/nife@68792d981f` (nifeos/nife#4520). On aarch64 and riscv64 the two disk
  starters reach a PCI disk only after the virtio-mmio ones, `wire_disk_zero` only when there are
  none, so those boots keep the virtio-mmio disk mediated. `script/swish-check` asserts the
  filesystem disk direct where it is a PCI function, the self-test's disk 0 direct on x86_64, and
  the display direct on its graphical probes. Its `--direct-carve-refused` probe asserts the
  mediated fallback.
- **Recorded.** The wait for a direct GPU driver's `UP` has no time limit, and a graphical session
  with a keyboard does not come back when it ends. Both are `BUGS` entries in
  `crates/system_initializer/src/children.rs`.

## Index row

Every kernel starter grants a virtio PCI function behind the IOMMU direct. That covers the entropy,
network, keyboard and display drivers, the disk roles, the kernel-spawned block server, and the
disk, GPU and keyboard the kernel hands on as capabilities.
