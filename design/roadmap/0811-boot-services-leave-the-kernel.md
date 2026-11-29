---
status: PARTIAL
raised: 2026-10-07
milestone_dependencies: 22, 23, 166, 600, 1190
decision_dependencies: 19, 26, 32, 86, 102, 121, 130, 159
machine_requirements: none
specific_machine: none
needs_person: no
---
# 811. The boot services leave the kernel: the kernel starts only the progenitor

*(Title and slug are drafts.)*

calef, 2026-10-07 (UTC): *"'move the boot service starters from the kernel to the progenitor' seems
like a milestone that's part of making nife ready for customers."*

The purpose: on a real boot the kernel builds one process, the progenitor, and hands it the device
capabilities. Every driver and server after that is built by userspace and has a supervisor. A
process the kernel starts has no parent that can restart it. §159 (lab machines upgrade like user
machines, and only a new kernel needs a reboot) was amended on 2026-10-07 by PR #1805: upgrading a
userspace component does not reboot the machine. A kernel-started process cannot meet that, because
nothing can restart or update it short of a reboot. Today that includes the file server.

On principle 1 this sits on the customer path. A customer's machine whose file server dies has to be
rebooted, and so does one taking a package update to its disk driver. That is the gap between "runs"
and "runs it" for any first customer, whoever it turns out to be.

## What exists, checked 2026-10-07 (UTC)

Read from `main` at PR #1804's merge; line numbers are from that commit. "Real boot" means a
build with none of `test`, `system_tests`, `bench` or the bench boots' features. A "tour" entry
runs only on the default build, which has no `shell` feature, before the hand-over on that
architecture.

### Started by the kernel on a real boot, inside `boot_progenitor`

| starter | call site | spawns | arch | what the process is handed |
|---|---|---|---|---|
| `fs_service::root_directory` | `boot_progenitor` (`user/progenitor_boot.rs`) | `block_driver` (`spawn_block_server`, `fs_service/wiring.rs`), `redoxfs_server` (`spawn_fs_server`, `fs_service/wiring.rs`) | all | virtio: a `VirtualIo` cap, an `Interrupt`, DMA pages as spawn-time mappings; the FS server gets a `MemoryRegion` budget and the channel pages |
| the NVMe arm of the above | `nvme_disk` (`fs_service/wiring.rs`), only when booted from NVMe | `non_volatile_memory_express` (§86's data plane) | all (exercised on `x86_64`) | BAR0's doorbell page and a DMA run, as mappings; the kernel keeps the admin plane |
| `boot_clock_page` | `boot_progenitor`; starter in `user/device_starters.rs` | `clock` (`start` in `clock_service.rs`) | all | the clock page, and the RTC page as a mapping on aarch64 and riscv64; on `x86_64` a `PortRange` over the CMOS ports 0x70 and 0x71 (§130 (how the userspace clock service reads the x86 CMOS RTC)) |
| `boot_instruction_entropy` | `boot_progenitor`; starter in `user/device_starters.rs` | `entropy` in instruction mode | `x86_64`, aarch64 with `FEAT_RNG`; riscv64 answers `None` | two endpoints; no device |
| `boot_usb_keyboard` | `boot_progenitor`; starter in `user/device_starters.rs` | `usb_keyboard_driver` | all | an `Interrupt`, about a dozen xHCI register pages and eleven DMA pages as mappings |
| `boot_screen_terminal` | `boot_progenitor`; starter in `user/device_starters.rs` | `framebuffer_driver`, `display_terminal` | all, UEFI boots only | the firmware screen's aperture |
| `boot_e1000e_network` | `boot_progenitor`; starter in `user/device_starters.rs` | `net_stack` over an `e1000e` | all (a PCIe part; exercised on `x86_64`) | BAR0's two queue pages and an 18-page DMA region as mappings |
| `boot_designware_network` | `boot_progenitor`; starter in `user/device_starters.rs` | `net_stack` over radon's GMAC | riscv64 | nothing; `PROVEN_ON_SILICON` is `true` |
| `install_service::confirm` | `boot_progenitor`; in `user/install_service.rs` | `system_installer` (confirm role) | `x86_64` | one disk's NVMe endpoint |

### Started by the kernel on a real boot, outside `boot_progenitor`

| starter | call site | spawns | arch |
|---|---|---|---|
| `install_service::offer` | `hand_over` in `kernel/src/boot.rs` | `non_volatile_memory_express`, `entropy`, `system_installer`, `mkfs` | `x86_64`, a boot from a file only |
| `x86_userspace_demo` | the x86_64 boot path in `kernel/src/lib.rs`; the demo is in `user/boot_demos.rs` | two hand-assembled children | `x86_64`, every boot |
| tour: `console_service::start` | the aarch64 tour in `kernel/src/lib.rs` | `console` | aarch64 |
| tour: `virtual_io_service::start`, `start_pci` | `blockdev` in `kernel/src/self_test.rs` | the virtio and PCIe block demos | aarch64 |
| tour: `kernel_test_subject` | `userspace` in `kernel/src/self_test.rs` | `kernel_test_subject` | aarch64, riscv64 |
| tour: `memory_region_service::start` | `budget` in `kernel/src/self_test.rs` | `memory_region_depleter` | aarch64 |
| tour: `riscv_least_authority_demo`, `riscv_uart_driver_demo` | the riscv64 tour in `kernel/src/lib.rs` | demo programs | riscv64 |
| tour: `entropy_service::ensure` (MMIO, JH7110) | `entropy` and `jh7110_on_riscv64` in `kernel/src/self_test.rs` | `entropy`, `jh7110_entropy` | riscv64 |

### Already granted, not started

The kernel already hands the progenitor raw device authority for the UART (slots 1-2), virtio-rng
(7-9) and virtio-net (13-15, milestone 590 (the booted system starts its network stack)). It does
the same for virtio-gpu and the virtio keyboard (12, 17-22, milestone 600 (the graphical terminal
stack is built in userspace)). The progenitor builds those services itself. That is the shape every
row above moves to.

### Test and bench only

`credential_service`, `compositor_service`, `disk_service`, `identity_provisioner_service`,
`login_service`, `ntp_service`, `raw_mode_service`, `keyboard_service::start`, the
rest of `display_service` and `fs_service`, and `holding`. Their module declarations in
`kernel/src/user.rs`, which is the index now, carry `allow(dead_code)` outside `system_tests`. The bench boots
reach `e1000e_service` (the `use` in `network_bench.rs`), `designware_ethernet_service`
(`mod radon` in `network_bench.rs`), `designware_mobile_storage_service` (`through_el0` in `storage_bench.rs`),
`non_volatile_memory_express_service` (the `use` in `disk_throughput.rs`) and `fs_service` (`bench/filesystem.rs`). This milestone leaves them where they are: a harness that wires a driver by hand is measuring
the driver, not the boot.

## Can the progenitor receive what each one needs?

| device authority | capability kind | exists? | needed by |
|---|---|---|---|
| virtio transport, interrupt, DMA run | `VirtualIo`, `Interrupt`, `PageFrame` run (§102) | yes, granted today for rng, net, gpu, keyboard | `block_driver` |
| file-service channel pages, a budget | `PageFrame` run, `MemoryRegion` | yes | `redoxfs_server` |
| one MMIO page | `DeviceFrame` | yes | RTC for `clock`, NVMe doorbell, e1000e's two queue pages |
| a DMA run for a PCIe device | `PageFrame` run | yes (unverified that the IOMMU binding survives a grant rather than a kernel-built mapping) | NVMe, e1000e, xHCI |
| several contiguous MMIO pages | `DeviceFrame` names one page | no | xHCI's register window |
| a firmware aperture | `PageFrame` run (`grant_run` in `display_service.rs`) | yes | `framebuffer_driver` |
| "the CPU has a seed instruction" | none; a fact, not an object | no slot for a fact (`boot_instruction_entropy`'s doc, in `user/device_starters.rs`); milestone 1190's page carries it | `entropy` in instruction mode |
| CMOS wall clock on `x86_64` | `PortRange` over ports 0x70 and 0x71 (§121 (what a device capability is when the device has no page: x86 port I/O), §130 (how the userspace clock service reads the x86 CMOS RTC)) | yes | `clock` |

Two gaps are real. A multi-page device window has no capability, and the progenitor's capability
table is full: all 32 slots are named in `components/src/progenitor.rs`'s `GRANTS`. Moving the rows
frees seven (5, 10, 11, 16, 27, 29, 30) and needs about eleven. Fork 2's ruling answers both: a
`DeviceFrame` page count and a 64-slot table.

The progenitor can already map a capability into a child without the child holding it. So the
confinement each kernel starter argues for (the driver holds no name for its window, so it cannot
delegate it) survives the move. The driver's spawner holds the name, which is also what lets it
re-map the window into a restarted driver (fork 5).

## The work, in order

1. Supervision on a real boot, by `root_supervisor`'s tree (fork 3). Today nothing starts
   `root_supervisor`, `spawner` or `sub_server_supervisor` on any boot; only
   `system_tests/src/user/authority_tests.rs` does (recorded by PR #1796's proposal, the init
   package holds only what init does). Without this, moving a starter changes who built it and not
   whether it can restart.
2. `block_driver` and `redoxfs_server` on the virtio path. Every capability exists. The
   progenitor creates the file endpoint and `redoxfs_server`'s spawner holds it (fork 5), so a
   client's capability outlives a restart (milestone 23 (live replacement)'s "a supervisor restores
   the service with no authority it did not already hold"). `fs_service::start_crash` and
   `recover_crash` (both in `fs_service/crash.rs`) already prove a respawned server recovers the
   same disk. The disk's virtio transport, interrupt and DMA run reach the progenitor at slots 42
   to 44 and the file service's pool at slot 6; on this path the kernel grants no slot 5.
3. The NVMe arm and the disk tree's server, then `install_service::confirm`. The disk tree's server
   reads the same controller, which has one driver, so it leaves the kernel with the driver (fork 7).
   Moving confirm into the progenitor retires the foot gun that the header of `offer` in
   `install_service.rs` names: the single-user window now holds because one process sequences
   both, not because the kernel is single-threaded.
4. `clock`: the RTC page as a `DeviceFrame`; on `x86_64` a `PortRange` over the CMOS ports (§130
   (how the userspace clock service reads the x86 CMOS RTC)), which milestone 1062
   (the device control planes leave the kernel) builds.
5. `entropy` in instruction mode: the fact travels in milestone 1190 (the progenitor reads its
   devices from a boot-information page)'s page, as its first fact, and the kernel stops building
   the service.
6. `net_stack` over `e1000e`, then over the GMAC, whose `PROVEN_ON_SILICON` is `true`.
7. The screen terminal.
8. The xHCI keyboard, last, because it needs the multi-page device window.
9. `install_service::offer` into the progenitor, and the tour behind a non-default `tour` feature
   (fork 1).

Drivers and the file server go first because they are what §159 and #1805 need restartable. A
display or a keyboard that dies is visible to the person at the machine. A file server that dies
takes every program with it.

## Parity

All three architectures move together, per §19 (architectural parity), and the slot layout stays
identical (milestone 166 (one boot loader, reached two inconsistent ways)). aarch64 and riscv64 take
the virtio file-service path under QEMU. `x86_64` takes it under QEMU and the NVMe path on xenon.
riscv64's GMAC row is inert until radon proves it. aarch64 has no silicon here until argon, so its
exit is QEMU's. The tour rows differ per architecture today; by fork 1's ruling
none of them is on a default build afterwards.

## Dependencies

- PR #1796's finding: no real boot starts the supervision tree. Work item 1 closes it.
- Milestone 23 (a capability-routed component OS with live replacement), BUILT. Restart is this milestone; live swap of a driver is 23's
  and is not required for the exit.
- PR #1805's proposal (lab machines update themselves) lists "the kernel still starts `block_driver`
  and `redoxfs_server` itself" as a gap. This milestone is that gap.
- The kernel's capability minting: a `DeviceFrame` page count and a 64-slot table (fork 2).
- Milestone 1190 (the progenitor reads its devices from a boot-information page) blocks steps 5
  to 9.
- §26 (the fault endpoint: thread death becomes a message) is how a supervisor learns of a death.
  §32 (a supervisor may collect a corpse without being able to build one) is how it collects one.
  §26 also says the kernel never relaunches anything, which is why the kernel cannot be the
  restarter.

## Rulings

Forks 1 to 7 are ruled. Each ruling, with what it refused, is in
[`0811-boot-services-leave-the-kernel/rulings.md`](0811-boot-services-leave-the-kernel/rulings.md).

Fork 2's deferral of the boot-information page ended on 2026-11-29 (UTC), because the device count
has nearly reached dozens. The page is milestone 1190 (the progenitor reads its devices from
a boot-information page), and steps 5 to 9 wait on it.

## Exit

A test proves both, on aarch64, riscv64 and `x86_64` under QEMU, on the default build and the
`shell` build:

1. The kernel spawns only the progenitor. The kernel counts every user process it builds (the
   `run`/`run_with` path, `user/entry.rs`) and prints the count at the hand-over;
   `script/swish-check` requires it to read 1 at the prompt.
2. `redoxfs_server` dies and its supervisor restarts it. The test arms the server to fault (the
   arming `fs_service::start_crash` uses, carried by the progenitor's spawn). The transcript shows
   the death and the restart, and a `cat` at the prompt afterwards succeeds through the shell's
   original capability.

Reuse: the supervision tree is `root_supervisor`, `spawner` and `sub_server_supervisor`, in the
roles milestone 22 gave them and with fork 4's inputs. The restart test reuses `fs_service`'s crash arming and its recovery proof.
Nothing is written that the tree already has.

## Follow-on

- **Done.** Steps 1 and 2, the tree on a real boot and the virtio file service under it:
  nifeos/nife#4186.
- **Done.** Step 3, the NVMe arm, the disk tree and the install confirm: nifeos/nife#4207 and
  nifeos/nife#4217.
- **Done.** Step 4, the clock under the tree: nifeos/nife#4227.
- **Outstanding.** Steps 5 to 9, which wait on milestone 1190 (the progenitor reads its devices
  from a boot-information page), and both exit tests. Checked on nifeos/nife's `main` at
  `c88f244289`: `boot_progenitor` in `kernel/src/user/progenitor_boot.rs` still calls the
  entropy, network, screen and keyboard starters.

## BUGS

- A controller that stops answering admin commands stays dead: the admin process refuses the data
  plane's request for a fresh queue pair and nothing resets the controller. Proposed as
  `design/roadmap/proposals/the-nvme-admin-process-recovers-a-controller-that-stops-answering.md`.
- A restart loses requests in flight. A client sees an error, not a retry; that is milestone 23's
  contract to settle, not this one's.

## Index row

The kernel stops starting the file server, the disk driver and a dozen other services on a real
boot, and hands the device capabilities to the progenitor instead. Everything userspace runs then
has a supervisor, so the file server can die and come back without a reboot, which is what §159's
updates without a reboot need first. It is on the customer path.