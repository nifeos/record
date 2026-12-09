# The fixed bounds nife carries, read 2026-12-09

Every fixed number in nife and moho_abi that caps how much of a machine nife can use, for
[§336 (nife grows with the hardware)](../0336-nife-grows-with-the-hardware.md). Read at
`nifeos/nife@1d9de7a573` and `nifeos/moho_abi@17d3e89`. The main page is complete without it.

A bound is **published** when a second program depends on its value. That covers moho_abi, a
`*_contract` crate, a page with a magic and a version, an on-disk format and the system call surface.
A published bound is a one-way door after the first release, because programs built against it
keep running. Before that release an interface break is accepted. A bound marked **kernel** is
internal to the kernel or to one program, so a rebuild changes it.

Hardware and format limits are left out: GICv2's eight processors, MBR's 32-bit block address, and
the spec maxima of APLIC and virtio.

## Processors

| bound | value | where | published |
|---|---|---|---|
| `CPU_ID_BOUND` | 8 | `crates/current_cpu_contract/src/lib.rs:137`; a second copy at `moho_abi/src/current_cpu.rs:118` | yes, in the current-processor page's identity |
| `PROCESSOR_LINES` | 8, asserted equal to `CPU_ID_BOUND`; the page fits at most 63 | `crates/machine_statistics_contract/src/lib.rs:55` | yes, the machine statistics page |
| `MAXIMUM_CPUS` | `CPU_ID_BOUND` | `kernel/src/cpu.rs:28` | kernel, but tied to the page |
| online mask and `cpu_set::Cpus` | one `usize`, so 64 | `kernel/src/smp.rs:59`, `crates/cpu_set/src/lib.rs:30` | kernel |
| `lock_wait` core index | a power of two | `kernel/src/lock_wait.rs:57` | kernel |
| `MAXIMUM_ACPI_CPUS` | 32 | `kernel/src/arch/x86_64/machine.rs:274` | kernel |
| `MAXIMUM_MADT_ENTRIES` | 256 | `kernel/src/arch/x86_64/machine.rs:267` | kernel |
| MADT entry kinds | local APIC (type 0, 8-bit id) only; no x2APIC (type 9) | `kernel/src/arch/x86_64/machine.rs` | kernel |
| `MAXIMUM_CPU_NODES` | 16 | `crates/machine_discovery/src/cpu_list.rs:26` | kernel |
| `uefi_loader` processors and RAM ranges | 16 and 16 | `uefi_loader/src/device_tree_from_acpi.rs:43`, `:49` | kernel |
| riscv64 harts read | 16 | `crates/machine_discovery/src/riscv64.rs:25` | kernel |
| GICv3 redistributor slots, regions | 8 slots, one region | `kernel/src/drivers/gicv3.rs:189`, `:195` | kernel |
| a thread's `last_cpu` and `placement` | `u8`, so 255 | `kernel/src/thread.rs:334`, `:344` | kernel |

## Threads, processes and kernel objects

| bound | value | where | published |
|---|---|---|---|
| threads per process | 16, from `PROCESS_PAGES` (64 KiB of thread pages) | `moho_abi/src/layout.rs:432`; `THREAD_PAGE_SLOTS` at `crates/current_cpu_contract/src/lib.rs:174` | yes |
| capability slots per thread | 64 | `moho_abi/src/lib.rs:173` | yes |
| address space ids | 256, 255 usable; the 256th process is refused | `crates/address_space_id/src/lib.rs:22` | kernel |
| threads, processes | 1,024 each, system-wide | `kernel/src/sched/ipc_tables.rs:48`, `kernel/src/sched/process.rs:26` | kernel |
| rendezvous points | 2,048 | `kernel/src/sched/ipc_tables.rs:88` | kernel |
| notifications, timers, memory regions | 1,024 each | `kernel/src/sched/notification.rs:14`, `kernel/src/sched/timer.rs:11`, `kernel/src/memory_region.rs:30` | kernel |
| address-wait buckets | 64 | `kernel/src/sched/ipc_tables.rs:84` | kernel; contention only |

## Memory

| bound | value | where | published |
|---|---|---|---|
| user address space | the bands tile `[0, 2 GiB)` | `moho_abi/src/layout.rs:6` | yes |
| heap | 256 MiB | `moho_abi/src/layout.rs:414`; `crates/std_runtime_contract/src/lib.rs:180` | yes |
| program image, main stack | 496 MiB; 16 MiB less 64 KiB | `moho_abi/src/layout.rs:423`, `:428` | yes |
| initial ramdisk | 256 MiB | `moho_abi/src/layout.rs:483` | yes |
| spawnable image | 4 MiB | `crates/program_table/src/spawn_protocol.rs:733` | yes, between programs |
| x86_64 direct map | 2 TiB (four top-level slots); RAM above it is dropped and device registers above it are out of reach | `kernel/src/arch/x86_64/mmu/layout.rs:62`; `machine.rs:839` | kernel |
| x86_64 early ACPI reach | 4 GiB | `kernel/src/arch/x86_64/machine.rs:369` | kernel |
| riscv64 direct map | 255 GiB (Sv39) | `kernel/src/arch/riscv64/mmu.rs:99` | kernel |
| aarch64 physical address | 48 bits, no 52-bit addressing | `crates/page_tables/src/aarch64.rs:65` | kernel |
| RAM ranges kept | 16; the rest are dropped | `kernel/src/arch/x86_64/machine.rs:780`, `kernel/src/memory.rs:36` | kernel |
| memory-map entries walked | 64 | `kernel/src/arch/x86_64/machine.rs:23` | kernel |
| memory nodes | none: the kernel reads no SRAT or SLIT, and one frame bitmap under one lock spans all RAM | `kernel/src/memory.rs:406`, `crates/page_frames/src/lib.rs:147` | kernel |

## Storage and files

| bound | value | where | published |
|---|---|---|---|
| file server clients | 8 windows | `moho_abi/src/file_system.rs:551` | yes; a change bumps the version |
| open handles per file server | 16-bit handle | `moho_abi/src/file_system.rs:575` | yes |
| node id in the extended attribute store | `u32` | `moho_abi/src/file_system/extended_attribute.rs:256` | yes |
| block devices on the roster | 510, one page of 8-byte entries | `moho_abi/src/block_roster.rs:92` | yes |
| NVMe server clients | 3 windows | `crates/driver_process_contract/src/non_volatile_memory_express.rs:332` | yes, between programs |
| NVMe namespaces and queues | namespace 1, one queue pair | `components/src/non_volatile_memory_express.rs:53` | kernel (driver) |
| open files: ext4 server, disk tree | 256, 32 | `crates/ext4_server/src/server.rs:51`, `crates/disk_tree/src/lib.rs:46` | kernel (server) |
| partitions scanned | 16 | `uefi_loader/src/chooser.rs:67`, `components/src/system_installer.rs:253` | kernel |
| boot archive | 178 files, 4 GiB a file | `crates/nifefs/src/lib.rs:117`, `:357` | yes, on disk; boot only |

The 64-bit words are clean. File offsets, sizes, block indexes, a disk's size and volume statistics
are full words in every system call and protocol. The narrow fields are packed request words: a
40-bit request length and an 8-bit block count, both capped lower by the 64 KiB transfer.

## Devices and interrupts

| bound | value | where | published |
|---|---|---|---|
| boot information records | 102, one page | `crates/boot_information_contract/src/lib.rs:81` | yes |
| program argument page | 4,080 bytes | `moho_abi/src/program_argument.rs:92` | yes |
| PCI segments | the first MCFG entry only | `kernel/src/arch/x86_64/machine.rs:536`, `kernel/src/pci.rs:45` | kernel |
| kernel-placed BAR space | 2 MiB | `kernel/src/arch/x86_64/mmu/device_windows.rs:62` and the other two architectures | kernel |
| IO APICs driven | one | `kernel/src/arch/x86_64/interrupt_controller.rs:510` | kernel |
| wired interrupt lines | 144 | `kernel/src/arch/x86_64/interrupt_controller.rs:321`, `:339` | kernel |
| MSI vectors | 63, system-wide, never reused, no per-processor vector space | `kernel/src/arch/x86_64/interrupt_controller.rs:332`, `:394` | kernel |
| routable interrupt ids | 256 | `kernel/src/sched/interrupt_route.rs:32` | kernel |
| GIC ITS devices, events, collections | 64, one event per device, one collection | `kernel/src/drivers/interrupt_translation_service.rs:119`, `:124`, `:127` | kernel |
| PLIC sources | 128 | `kernel/src/arch/riscv64/interrupt_controller.rs:88` | kernel |
| IOMMU units (DMAR, IVRS) | 8 each | `crates/machine_discovery/src/acpi/dmar.rs:196`, `ivrs.rs:32` | kernel |
| remapped interrupts per VT-d unit | 256 | `kernel/src/arch/x86_64/iommu.rs:158` | kernel |
| virtio devices | 12 | `kernel/src/virtual_io.rs:611` | kernel |

## What a two-socket server hits first

In the order a boot or a workload meets them:

1. 8 processors, then 32 in the MADT read, then 64 in the online mask, then 63 in the statistics
   page.
2. One IO APIC. Every two-socket x86_64 server has more than one.
3. 16 threads in one process, then 255 processes on the whole machine.
4. 63 MSI vectors, which one multi-queue NVMe drive and one network card can spend between them.
5. 2 GiB of address space and 256 MiB of heap for any one program.
6. 2 TiB of RAM on x86_64, and any device register placed above it.
7. One PCI segment, eight IOMMU units.

*Name: provisional. calef names files.*
