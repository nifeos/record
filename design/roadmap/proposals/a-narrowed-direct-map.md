---
status: PROPOSED
raised: 2026-12-02
milestone_dependencies: 424
decision_dependencies: none
machine_requirements: x86_64 silicon
specific_machine: xenon (the architect sees its numbers before the prototype merges)
needs_person: yes
---
# A narrowed direct map

Raised 2026-12-02 (UTC) by lane `lane/narrowed-direct-map-proposal`, from the architect's ruling of
that day that moves the x86_64 kernel half to OpenBSD's shape (nifeos/nife#4336). That
ruling places the direct map at random; this milestone shrinks what it covers. The architect ruled
on 2026-12-02 (UTC) that nife builds it, behind the two gates under "What is ruled". Name:
provisional.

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
the user address itself, and taking the alias away protects nothing. This milestone therefore waits
on 424.

Without the alias, ret2dir is narrower and not gone. The kernel stores values a program chooses
inside its own objects: saved registers, message words and the arguments of a call. Those objects
stay in the direct map, so a program can still place a few words of its choosing at a kernel
address. What it loses is a whole page at a kernel address that it can write at will, at any moment,
including while the kernel reads it.

The random placement from nifeos/nife#4336 makes the alias harder to find. It holds 7 bits, a
1-in-128 guess, and a leaked direct-map pointer gives the base back. An image or stack pointer
does not.

## The destination

The direct map covers only memory the kernel owns: its heap, its tables and the frames retyped into
kernel objects (rendezvous, notification and timer pages, page tables, thread stacks). A frame that
any user program can write has no permanent kernel alias. When the kernel must touch such a frame,
it maps the frame for the length of the touch at a per-CPU address, uses it and unmaps it.

A frame the kernel writes and user programs only read, such as the counter-frequency page that
`user/loader.rs` builds and maps read-only into every process, stays in the direct map, because no
user program can write it.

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
- FreeBSD i386 (`sys/i386/i386/pmap.c`, stable/14 at 8b07da3ba41d; the file is gone from main) does
  the same in `quick_enter_page`: `critical_enter`, read the per-CPU `qmap_addr`, write its entry,
  `invlpg`. `quick_remove_page` clears it and calls `critical_exit`. The thread cannot migrate or be
  preempted while it holds the slot.
- FreeBSD amd64 (`sys/amd64/amd64/pmap.c`, main at 03ca8ea0cc9f) keeps a full direct map. Its
  `pmap_quick_enter_page` returns the direct-map address for any page under `dmaplimit`. Only a
  page above it takes the slow path through one global `qframe` under a spin lock.
- FreeBSD sf_buf (`sys/kern/subr_sfbuf.c`, main at 2d0634d2e74b) is the cached form. On a machine
  without a direct map, `sf_buf_alloc` keeps a hash of recent mappings, so a page touched again
  reuses its address. A caller can skip the shootdown to other CPUs with `SFB_CPUPRIVATE`
  (`sys/i386/i386/vm_machdep.c` at the same commit: `sf_buf_map` sends the other CPUs an `invlpg`
  only when `SFB_CPUPRIVATE` is clear).
- seL4 x86_64 (`include/plat/pc99/plat/64/plat_mode/machine/hardware.h` at 65a1b457a4ba and
  `src/arch/x86/64/kernel/vspace.c` at 7a852638f502) maps a fixed window of the first 510 GiB of
  physical memory, `PPTR_TOP - PPTR_BASE`, at `PPTR_BASE`. `lookupIPCBuffer`
  (`src/arch/x86/kernel/vspace.c` at 736bfd6a2ef3) returns the IPC buffer frame's kernel pointer
  plus an offset, which this file reads as an address in that window, so a user frame inside it
  keeps its alias. seL4 retypes kernel objects and user frames out of the same untyped, so it cannot
  split them by ownership. `src/object/untyped.c` (57e246370903) lets device untyped become only
  frames or further untyped, never kernel objects. Memory outside the window becomes device untyped
  (`add_mem_p_regs` in `src/arch/x86/kernel/boot_sys.c` at 65a1b457a4ba).
- XPFO, eXclusive Page Frame Ownership, was the paper's proposed defense: unmap a frame from the
  direct map when it goes to user space and map it back when it returns. The paper measured its
  cost as the TLB work on each transition (recalled, not read).

None of the 64-bit systems above narrows its direct map to kernel-owned memory. The per-CPU
temporary mapping is old and well tested; the split of RAM by ownership is the new part.

## What this tree does today

`grep -rn phys_to_virt kernel/src` lists about 270 lines. The lane read the non-architecture
files' comments for this proposal, which is a first pass and not an audit; the milestone's first
step is the full audit. The uses that touch a frame a user program can write fall into five groups:

- Wait words: `sched/address_wait.rs` loads the user's 32-bit word through `phys_to_virt` after
  `translate_user` finds the frame, and `clear_and_wake` stores zero to one.
- Instruction-cache sync: `system_call/address_space.rs` and `user/address_space_registry.rs` pass
  a just-written executable page's alias to `sync_icache`.
- Zeroing: `memory::zero_frames` zeroes the frames `alloc_zeroed` and `alloc_contiguous_zeroed`
  hand out, and `memory_region.rs`'s `retype_run` zeroes a run a process retypes into frames it
  will map.
- Pages the kernel shares with a program. The compositor's client surfaces and input ring
  (`user/compositor_service.rs`); the file service's channel and client windows
  (`user/fs_service/`); the boot information and progenitor pages (`user/boot_information.rs`,
  `user/progenitor_boot.rs`, `user/supervised_child.rs`). The typed ring
  (`user/keyboard_service.rs`), the scanout surface (`user/display_service.rs`) and the output page
  (`user/terminal_print.rs`). The request page handed to a spawned process
  (`user/identity_provisioner_service.rs`) and the log ring and cursor (`kernel_log.rs`). The DMA
  regions that `user/virtual_io_grant.rs` zeroes on reset and that
  `user/virtual_io_direct_memory_access.rs` maps.
- Building a child: the loader and the spawner (`user/loader.rs`, `user/fs_service/std_start.rs`,
  `user/fs_service/std_spawn.rs`) write a child's image and stacks into frames that become the
  child's.

The drivers' DMA buffers (`virtual_io.rs`, `e1000e.rs`, the NVMe service) need the audit to sort
them. Some uses touch only frames the kernel owns (`sched/rendezvous.rs`, `sched/notification.rs`,
`sched/timer.rs`, `kmem.rs`, page tables) and keep the direct map; the audit sorts every remaining
file.

## A concrete example

`address_wait(space, va, expected)` today:

1. `translate_user(va)` returns the frame.
2. `phys_to_virt(frame)` gives the alias, and the kernel loads the word.

After this milestone, step 2 goes through a per-CPU slot (the provisional choice below): the
kernel disables preemption, writes the frame into this CPU's temporary entry, loads the word,
clears the entry, runs `invlpg` on it and re-enables preemption. The flush on unmap leaves no stale
translation of the user frame behind.

The loader writing a child's stack takes the same slot, one page at a time, since the child's space
is not current and no user mapping could serve it.

## The cost

Nobody has measured any of it yet. TCG's instruction count cannot see a TLB miss, so the QEMU suite
checks only that the IPC paths stay clear; the real cost needs x86_64 silicon.

- Each temporary touch: a page table entry write, a clear and an `invlpg`, against today's load
  and add, for each page. `script/fastpath-footprint` names the IPC fast-path closures, and a lane
  checks that none of them reaches a temporary mapping. If one does, the milestone stops and
  reports.
- Allocation: zeroing through the slot puts that touch on every zeroed user frame, one page at a
  time even for a multi-frame run. That lands on `map_new` and `spawn_reap`, the benchmarks most
  likely to move.
- Large shared pages: a compositor surface of several megabytes, reached one 4 KiB slot at a time,
  pays the touch once per page on every kernel access. Today the kernel writes those surfaces only
  when it builds or resets them, and the audit must confirm that.
- Touches outside IPC: in `sched/address_wait.rs`, `address_wait` loads a user word on every wait,
  under `IPC_TABLES`, and `clear_and_wake` stores zero to one at a thread's exit. Each pays the
  slot's entry write and `invlpg`. `kernel_log.rs` keeps `'static` direct-map pointers to its ring
  and to the cursor a drainer writes, and `map_new` returns a `&'static mut [u8]` into the direct
  map. Those pointers need restructuring, not a new address.
- Fork 1's option B: boot builds the direct map's table pages for all of RAM at 4 KiB
  granularity, 2 MiB of page tables per GiB of RAM (0.2 per cent), so adding an entry never
  allocates. Every page then sits in 4 KiB entries, so a kernel touch of direct-mapped memory
  misses the TLB more often than with today's 1 GiB and 2 MiB leaves. On x86_64, taking a page for
  kernel use writes one entry and needs no shootdown, since a missing entry is never cached.
  Giving a page back removes the entry and sends a TLB shootdown to every CPU. That happens at
  every process reap, which returns the process's page tables, root and thread objects, so it lands
  on `spawn_reap` too. A reap can batch its returns into one shootdown, and every page in the batch
  stays out of circulation until that shootdown completes.
- Fork 1's option D: each frame that moves between kernel and user use changes the direct map,
  and each move into user space sends a shootdown.

## What is ruled

### The commitment, and its two gates

Ruled by the architect on 2026-12-02 (UTC): nife narrows its direct map, behind two gates, in order.

1. Milestone 424 lands, with SMAP on. Until then the alias is not the route an attack needs.
2. A prototype measures `map_new`, `spawn_reap` and the TLB cost on xenon, and the architect sees
   the numbers before the prototype merges.

A kernel that does not allocate on a process's behalf and runs with SMAP on leaves the direct-map
alias as the main route from a page a program writes to a kernel pointer. The program-chosen words
in kernel objects remain, as "The problem" says.

### Fork 1, the mechanism: how the direct map tells kernel memory from user memory

Ruled provisionally by the maintainer: fork 1 B, map by use. It changes no system call, and a later
lane can undo it. Fork 1 A, typed regions, changes the system call surface, and the choice of it
stays the architect's.

Milestone 14 (kernel objects from untyped: remove the kernel heap), which nife has built, made the
kernel unable to allocate on a process's behalf; design/kernel-objects-from-untyped.md gives the
reasons. A process retypes kernel objects and user frames out of its own memory region, by one
watermark (`memory_region.rs`: `retype_run`, `retype_object_page`). The region's budget is the whole
of what the process can make the kernel hold. Page-table pages come through the same call as user
frames (`retype_page` in `user/address_space.rs` and `revoke.rs`). Most pages the kernel shares with
a program come from the kernel's own frame allocator (`memory::alloc_zeroed` and its siblings), not
from a region. A direct map that covers only kernel memory needs to know, for each page from either
source, which use it has, without undoing milestone 14.

- A. Typed regions. A region holds either kernel-object memory or user-frame memory, fixed when
  the kernel creates it. A process holds two budgets, and `MemoryRegion::RETYPE` refuses the wrong
  kind. This changes the system call surface, and it still leaves the allocator's shared pages to
  one of the other options.
- B. Map by use. Boot builds the direct map's table pages for all of RAM and fills no entry for RAM
  a process or the allocator can hand out. Every kernel call that hands out a page names the use.
  Kernel use is a page no program can write. It covers `retype_object_page`, the callers of
  `retype_page` that keep the page for the kernel (page tables and the revoke log's chain in
  `revoke.rs`), and allocator pages a program only reads, such as the counter-frequency page.
  Writable use is a page some program can write: every other caller of `retype_page` and
  `retype_run` (`map_new`, `MemoryRegion` mapping, stack pages), and allocator pages shared
  writable. The audit sorts each caller by the definition, not by this list. The frame allocator
  gains a kernel-use and a writable-use entry point, and each caller picks one. A kernel-use page
  gains its entry when the kernel hands it out, and loses it, with a shootdown, when the kernel
  frees it or returns it to its region. The shootdown completes on every CPU before the page can
  be handed out for writable use. Otherwise a CPU that still caches the entry reaches a page a
  program can write, through the alias this milestone takes away. A writable-use page never has one; the kernel reaches it
  through the per-CPU slot. The kernel image, the boot structures, the frame bitmap and the direct
  map's own table pages stay mapped.
- C. A kernel pool behind each region. The region pays for each kernel object, but the page comes
  from a direct-mapped kernel pool. This is the kernel spending its own pool on a user's behalf,
  which milestone 14 removed. The pool can run out while a region has budget, and one process can
  starve another through it. It also adds an `OutOfMemory` cause, which decision 119 (splitting
  `OutOfMemory`'s three causes is declined for want of a customer) declined to split.
- D. Unmap on transfer, XPFO's way. Keep today's map; remove a frame's direct-map entry when it
  enters a user space writable, and restore it when it comes back.
- Why B. It keeps milestone 14's model and the system call surface. The kernel names the use at each
  place it hands out a page, and the direct map's tables exist from boot, so taking a page never
  allocates. B pays a shootdown each time a kernel-use page returns, which includes every process
  reap; a reap can batch those into one. D pays one each time a page enters a user space writable,
  which every `map_new`, spawn and shared buffer does, and by construction those outnumber reaps. A
  changes a published interface and still needs B or D for the allocator's pages. C reverses
  milestone 14. The choice would hold at equal implementation cost.

### Other choices the maintainer makes provisionally

These change nothing outside the kernel, so a later lane can revise them; the maintainer records
them here and does not bring them to the architect.

- How the kernel touches a user frame: through a per-CPU temporary slot, as OpenBSD i386's
  `pmap_tmpmap_pa` and FreeBSD i386's `quick_enter_page`, for every touch. The alternative, a load
  through the user's own address inside `stac`/`clac` when that space is current, costs no page
  table write, but needs production recovery from a kernel fault on a user address. Milestone 424
  builds a per-CPU expected-fault slot that only a test can arm, not that recovery, and in
  `address_wait` the load happens under `IPC_TABLES`. A later milestone can add the faster path
  once it designs that recovery.
- What a frame a user program can write covers: every one of them, including the pages the kernel
  builds and shares (the compositor's surfaces and input ring, the file service's channel pages,
  DMA regions a program maps). A page a program can write is a page it can plant a fake object in,
  whoever built it. This is the restrictive choice: a later lane can exempt a page that proves hot,
  but cannot take an exemption back once code relies on it.
- Zeroing: the allocator, or `retype_run` (`memory_region.rs`), zeroes a writable-use frame
  through the per-CPU slot as it hands the frame out, so the frame never reaches a user mapping
  before it is zero. A kernel-use page gains its entry first and is then zeroed through it, as
  `retype_object_page` zeroes today.
- Order: x86_64 first, then aarch64 and riscv64 as separate milestones, because each
  architecture's user-access gate (SMAP, PAN, SUM) is its own work.

## The seven questions

1. What else the lane considered. Keeping the full map and relying on placement, OpenBSD amd64's
   choice: it lost because 7 bits and one leaked direct-map pointer undo it. Narrowing by
   address, seL4's choice: it lost because a user frame inside the window still has an alias.
   XPFO is fork 1 D.
2. What this tree does today. The five groups above, and milestone 14's rule that the kernel does
   not allocate on a process's behalf, which fork 1 C would break. The change reaches each group,
   and the audit, not this file, gives the count.
3. Prior art. Listed above, with the revisions, read except where marked recalled.
4. Is the premise true. Yes for the alias: `phys_to_virt` reaches every RAM frame on all three
   architectures today. The attack needs SMAP on to matter, which is why this waits on milestone
   424. Nobody has shown the attack against nife; the milestone narrows a class of attack and
   fixes no found bug.
5. The cost. The section above names each part, and nobody has measured any of them. The QEMU
   suite guards the IPC paths; the prototype measures `map_new`, `spawn_reap` and the TLB cost on
   xenon.
6. Reversibility. Under fork 1 B, no system call, wire format or published crate changes, and the
   retype contract keeps its meaning: a region's budget still guarantees what it buys. A later
   lane can widen the map again. Fork 1 A changes the system call surface and is the one-way door
   here.
7. At equal cost. The choices would hold if the options cost the same; they are not about
   effort.

## Done when

Milestone 424 is built. On x86_64, the direct map maps no frame a user program can write. One test
reads such a frame's old alias and faults. Another returns a kernel-use page, hands it out for
writable use, and reads its old alias from a second CPU that had used it; that read faults too.

The IPC benchmarks do not grow under TCG's instruction count. The pull request states how much
`map_new` and `spawn_reap` grow on xenon, and what the 4 KiB entries and the shootdowns cost in TLB
misses and time there. The architect has seen those numbers before it merges.

## Index row

A narrowed direct map.
