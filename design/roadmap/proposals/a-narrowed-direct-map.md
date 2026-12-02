---
status: PROPOSED
raised: 2026-12-02
milestone_dependencies: 424
decision_dependencies: unwritten
machine_requirements: x86_64 silicon
specific_machine: none
needs_person: no
---
# A narrowed direct map

Raised 2026-12-02 (UTC) by lane `lane/narrowed-direct-map-proposal`, from the architect's ruling of
that day that moves the x86_64 kernel half to OpenBSD's shape (nifeos/nife#4336, open). That
ruling places the direct map at random; this milestone shrinks what it covers. It needs an
architect for the forks below before a lane builds it. Name: provisional.

Reuse: none exists. The lane looked for the design in OpenBSD, FreeBSD and seL4, and the work
edits the kernel's own page tables, which no crate can do for it. The per-CPU slot would follow
OpenBSD i386's `pmap_tmpmap_pa`.

## The problem

The direct map is a kernel alias of all physical memory. On x86_64 it is four PML4 slots drawn at
boot from a window below the image
([notes/x86-port/kernel-page-tables.md](../../../notes/x86-port/kernel-page-tables.md)). On
aarch64 and riscv64 it is `phys | KERNEL_VA_BASE`. Every frame a user program owns therefore has a
second address, in the kernel half, that the kernel can read and write.

That second address is what a ret2dir attack uses (Kemerlis, Polychronakis and Keromytis, "ret2dir:
Rethinking Kernel Isolation", USENIX Security 2014; recalled, not reread for this file). A program
writes a payload, a fake object or a chain of addresses, into its own page. On a kernel with SMAP
on, the program cannot point the kernel at that user address, because the processor faults the
access. It points the kernel at the page's direct-map alias instead, a kernel address that SMAP
does not cover. A non-executable direct map stops the code form of the attack; the data form, a
fake object the kernel follows, survives it.

nife has SMAP off today. Milestone 424 (a ring 0 that provably cannot execute ring-3 pages, and
SMAP with a number) turns it on, with `PSTATE.PAN` on aarch64. Until then a kernel bug can follow
the user address itself, and removing the alias removes nothing. This milestone therefore waits on
424.

The random placement from nifeos/nife#4336 makes the alias harder to find. It holds 7 bits, a
1-in-128 guess, and a leaked direct-map pointer gives the base back. An image or stack pointer
does not.

## The destination

The direct map covers only memory the kernel owns: its heap, its tables and the frames retyped into
kernel objects (rendezvous, notification and timer pages, page tables, thread stacks). A frame that
any user program can write has no permanent kernel alias. When the kernel must touch such a frame,
it maps the frame for the length of the touch at a per-CPU address, uses it and unmaps it.

A frame the kernel writes and user programs only read, such as the counter-frequency page that
`user/loader.rs` builds and maps read-only into every process, stays in the direct map, because a
user program cannot plant anything in it.

## Prior art

Read for this file, at the revision named (the file's last change as of 2026-12-02), except where
marked recalled.

- OpenBSD amd64 (`sys/arch/amd64/amd64/pmap.c` 1.192) does not narrow its direct map.
  `pmap_zero_page` is `pagezero(pmap_map_direct(pg))`, so user frames have a permanent alias. Its
  defense is placement, which nifeos/nife#4336 brings to nife.
- OpenBSD i386 (`sys/arch/i386/i386/pmap.c` 1.234) has no direct map at all. `pmap_tmpmap_pa`
  maps a physical page at a per-CPU virtual address, one page table entry per CPU found by
  offsetting from the boot CPU's. Its unmap clears the entry and flushes it on that CPU
  (`pmap_update_pg`), with no shootdown, because the entry is per-CPU. This is the temporary
  mapping this milestone needs.
- FreeBSD i386 (`sys/i386/i386/pmap.c`, stable/14 at 8b07da3ba41d; i386 has left main) does the
  same in `quick_enter_page`: `critical_enter`, read the per-CPU `qmap_addr`, write its entry,
  `invlpg`. `quick_remove_page` clears it and calls `critical_exit`. The thread cannot migrate or
  be preempted while it holds the slot.
- FreeBSD amd64 (`sys/amd64/amd64/pmap.c`, main at 03ca8ea0cc9f) keeps a full direct map. Its
  `pmap_quick_enter_page` returns the direct-map address for any page under `dmaplimit`. Only a
  page above it takes the slow path through one global `qframe` under a spin lock.
- FreeBSD sf_buf (`sys/kern/subr_sfbuf.c`, main at 2d0634d2e74b) is the cached form. On a machine
  without a direct map, `sf_buf_alloc` keeps a hash of recent mappings, so a page touched again
  reuses its address. A caller can skip the shootdown to other CPUs with `SFB_CPUPRIVATE`
  (recalled; the saved source passes the flag on but does not show its effect).
- seL4 x86_64 (`include/plat/pc99/plat/64/plat_mode/machine/hardware.h` at 65a1b457a4ba and
  `src/arch/x86/64/kernel/vspace.c` at 7a852638f502) maps a fixed window of the first 510 GiB of
  physical memory, `PPTR_TOP - PPTR_BASE`, at `PPTR_BASE`. `lookupIPCBuffer` reads a thread's IPC
  buffer through that window, so a user frame inside it keeps its alias. seL4 retypes kernel
  objects and user frames out of the same untyped, so it cannot split them by ownership.
  `src/object/untyped.c` (57e246370903) lets device untyped become frames only, never kernel
  objects. Memory outside the window becomes device untyped (recalled; not in the saved files).
- XPFO, eXclusive Page Frame Ownership, was the paper's proposed defense: unmap a frame from the
  direct map when it goes to user space and map it back when it returns. The paper measured its
  cost as the TLB work on each transition (recalled, not read).

None of the 64-bit systems above narrows its direct map to kernel-owned memory. The per-CPU
temporary mapping is old and well tested; the split of RAM by ownership is the new part.

## What this tree does today

`grep -rn phys_to_virt kernel/src` lists 267 uses. The lane read the non-architecture files'
comments for this proposal, which is a first pass and not an audit; the milestone's first step is
the full audit. The uses that touch a frame a user program can write fall into five groups:

- Wait words: `sched/address_wait.rs` loads the user's 32-bit word through `phys_to_virt` after
  `translate_user` finds the frame, and `clear_and_wake` stores zero to one.
- Instruction-cache sync: `system_call/address_space.rs` and `user/address_space_registry.rs` pass
  a just-written executable page's alias to `sync_icache`.
- Zeroing: `memory::zero_frames` zeroes every frame it allocates, and `memory_region.rs`'s
  `retype_run` zeroes a run a process retypes into frames it will map.
- Pages the kernel shares with a program: the compositor's client surfaces and input ring
  (`user/compositor_service.rs`), the file service's channel and client windows
  (`user/fs_service/`), the boot information and progenitor pages
  (`user/boot_information.rs`, `user/progenitor_boot.rs`, `user/supervised_child.rs`), and the
  DMA regions `user/virtual_io_grant.rs` zeroes on reset.
- Building a child: the loader and the spawner (`user/loader.rs`, `user/fs_service/std_start.rs`,
  `user/fs_service/std_spawn.rs`) write a child's image and stacks into frames that become the
  child's.

The drivers' DMA buffers (`virtual_io.rs`, `e1000e.rs`, the NVMe service) need the audit to sort
them. The rest (`sched/rendezvous.rs`, `notification.rs`, `timer.rs`, `kmem.rs`, page tables)
touches frames the kernel owns, and keeps the direct map.

## A concrete example

`address_wait(space, va, expected)` today:

1. `translate_user(va)` returns the frame.
2. `phys_to_virt(frame)` gives the alias, and the kernel loads the word.

After this milestone, either of two ways, which is fork 2:

1. Through the user mapping. The space is the current one, so the kernel loads `va` itself inside a
   `stac`/`clac` pair, with a fault handler that turns a fault into `BadPointer`. No alias exists.
2. Through a per-CPU slot. The kernel disables preemption, writes the frame into this CPU's
   temporary entry, loads the word, clears the entry, runs `invlpg` on it and re-enables
   preemption. The flush on unmap leaves no stale translation of the user frame behind.

The loader writing a child's stack is the case the first way cannot serve, because the child's
space is not current. It takes the per-CPU slot, one page at a time.

## The cost

Nobody has measured any of it yet. TCG's instruction count cannot see a TLB miss, so the QEMU suite
checks only that the IPC paths stay clear; the real cost needs x86_64 silicon.

- Each temporary touch: a page table entry write, a clear and an `invlpg`, against today's load
  and add, for each page. `script/fastpath-footprint` names the IPC fast-path closures, and a lane
  checks that none of them reaches a temporary mapping. If one does, the milestone stops and
  reports.
- Allocation: zeroing through the slot puts that touch on every user frame allocation, one page at
  a time even for a multi-frame run. That lands on `map_new` and `spawn_reap`, the benchmarks most
  likely to move.
- SMAP: fork 2's option B puts a `stac`/`clac` pair around each user access. Milestone 424 owes
  that number before it turns SMAP on.
- Under fork 1's option C only, each frame that moves between kernel and user use changes the
  direct map. That splits its 1 GiB and 2 MiB pages into 4 KiB ones, up to 2 MiB of page tables
  per GiB covered, and sends a TLB shootdown to every CPU.

## The forks for an architect

### Fork 1: where kernel objects come from

Today a process retypes kernel objects and user frames out of the same memory region, by one
watermark (`memory_region.rs`: `retype_run`, `retype_object_page`). One contiguous region yields
both. A direct map that covers only kernel objects needs to know, for each page, which one it is.

- A. Typed regions. A region holds either kernel-object memory or user-frame memory, fixed when
  the kernel creates it. The kernel-object kind comes from a direct-mapped pool. A process holds two
  budgets, and `MemoryRegion::RETYPE` refuses the wrong kind. This changes the system call
  surface.
- B. One region kind, a kernel pool behind it. A process's region still pays for each kernel
  object, so its budget stays one number, but the page comes from a direct-mapped kernel pool.
  The pool can run out while the region has budget, which is a new `OutOfMemory` cause.
- C. Unmap on transfer, XPFO's way. Keep one allocator; remove a frame's direct-map entry when it
  enters a user space writable, and restore it when it comes back.
- Recommendation: B. It keeps the region model and the system call surface programs see, and a
  pool refusal is the kernel out of memory, which `kmem` already reports. A changes a published
  interface for a split the kernel can make alone. C pays a page split and a shootdown on every
  transfer. The recommendation would hold at equal implementation cost.

### Fork 2: how the kernel touches a user frame

- A. A per-CPU temporary slot, as OpenBSD i386's `pmap_tmpmap_pa` and FreeBSD i386's
  `quick_enter_page`, for every touch.
- B. Through the user's own address inside `stac`/`clac` when that space is current, and the
  per-CPU slot only when it is not (the loader, the spawner, zeroing).
- Recommendation: B. The common touches happen in the current space, and a load through the user
  mapping costs no page table write and no `invlpg`. It builds on the SMAP-aware fault handling
  that milestone 424 brings, and the equivalents on aarch64 (PAN) and riscv64 (`sstatus.SUM`).

### Fork 3: what "a frame a user program can write" covers

Both a program and the kernel write some frames: the compositor's surfaces and input
ring, the file service's channel pages, DMA regions a program maps.

- A. All of them leave the direct map. The kernel reaches each through fork 2's path.
- B. Pages the kernel itself builds and shares stay in the direct map, as kernel memory a program
  may also write.
- Recommendation: A. A page a program can write is a page it can plant a fake object in, whoever
  built it, and B keeps exactly the alias this milestone removes. It is also the restrictive
  choice: a later lane can exempt a page that proves hot, but cannot take an exemption back once
  code relies on it.

### Choices the maintainer makes provisionally

These can change later without anyone outside the kernel noticing, so the maintainer records them
here and does not bring them to the architect.

- The kernel pool's size, under fork 1 B: it grows in 1 GiB steps, adds direct-map entries and
  never removes them, up to a ceiling. A fixed share wastes memory on a small machine and starves
  a large one, and growth that never shrinks needs no shootdown.
- Zeroing: through the per-CPU slot when the allocator hands the frame out, so a frame never
  reaches a user mapping before it is zero.
- Order: x86_64 first, then aarch64 and riscv64 as separate milestones, because each
  architecture's user-access gate (SMAP, PAN, SUM) is its own work.

## The seven questions

1. What else the lane considered. Keeping the full map and relying on placement, OpenBSD amd64's
   choice: it lost because 7 bits and one leaked direct-map pointer undo it. Narrowing by
   address, seL4's choice: it lost because a user frame inside the window still has an alias.
   XPFO is fork 1 C.
2. What this tree does today. The five groups above. The change reaches each of them, and the
   audit, not this file, gives the count.
3. Prior art. Listed above, with the revisions, read except where marked recalled.
4. Is the premise true. Yes for the alias: `phys_to_virt` reaches every RAM frame on all three
   architectures today. The attack needs SMAP on to matter, which is why this waits on milestone
   424. Nobody has shown the attack against nife; the milestone removes a class rather than
   fixing a found bug.
5. The cost. The section above names each part, and nobody has measured any of them. The QEMU
   suite guards the IPC paths; `map_new` and `spawn_reap` need x86_64 silicon.
6. Reversibility. Under fork 1 B, no system call, wire format or published crate changes, so a
   later lane can widen the map again. Fork 1 A changes the system call surface and is the
   one-way door here.
7. At equal cost. The recommendations above would hold if the options cost the same; none is
   about effort.

## Done when

On x86_64, the direct map maps no frame a user program can write, and a test that reads such a
frame's old alias faults. The IPC benchmarks do not grow under TCG's instruction count, and the
pull request states how much `map_new` and `spawn_reap` grow on x86_64 silicon.

## Index row

A narrowed direct map.
