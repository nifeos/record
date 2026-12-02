---
status: PROPOSED
raised: 2026-12-02
milestone_dependencies: none
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# A narrowed direct map

Raised 2026-12-02 (UTC) by lane `lane/narrowed-direct-map-proposal`, from the architect's ruling of
that day that moved the x86_64 kernel half to OpenBSD's shape (nifeos/nife#4336). That ruling
placed the direct map at random; this milestone shrinks what it covers. It needs an architect for
the forks below before a lane builds it. Name: provisional.

Reuse: none exists; searched the BSDs and seL4 for the design, and the work edits the kernel's own
page tables, which no crate can do for it. The per-CPU slot is kernel page-table code, re-derived from OpenBSD i386's
`pmap_tmpmap_pa`.

## The problem

The direct map is a kernel alias of all physical memory. On x86_64 it is four PML4 slots drawn at
boot from a window below the image ([notes/x86-port/kernel-page-tables.md](../../../notes/x86-port/kernel-page-tables.md));
on aarch64 and riscv64 it is `phys | KERNEL_VA_BASE`. Every frame a user program owns therefore has
a second address, in the kernel half, that the kernel can read and write.

That second address is what a ret2dir attack uses (Kemerlis, Polychronakis and Keromytis, "ret2dir:
Rethinking Kernel Isolation", USENIX Security 2014; recalled, not reread for this file). A program
writes a payload, a fake object or a chain of addresses, into its own page. It cannot point the
kernel at its own user address, because SMEP and SMAP stop the kernel executing or reading user
addresses. It points the kernel at the page's direct-map alias instead, which is a kernel address,
and the protections do not apply. The direct map being non-executable stops the code form of the
attack; the data form, a fake object the kernel follows, survives it. The random placement from
nifeos/nife#4336 makes the alias harder to compute, with 7 bits, but one leaked kernel pointer gives
it back.

## The destination

The direct map covers only memory the kernel owns: its heap, its tables and the frames retyped into
kernel objects (rendezvous, notification and timer pages, page tables, thread stacks). A frame that
a user program can write has no permanent kernel alias. When the kernel must touch such a frame, it
maps the frame for the length of the touch at a per-CPU address, uses it and unmaps it.

A frame the kernel writes and user programs only read, such as the counter-frequency page that
`user/loader.rs` builds and maps read-only into every process, stays in the direct map, because a
user program cannot plant anything in it.

## Prior art

Read for this file, with the revision named.

- OpenBSD amd64 (`sys/arch/amd64/amd64/pmap.c` 1.192) does not narrow its direct map.
  `pmap_zero_page` is `pagezero(pmap_map_direct(pg))`, so user frames have a permanent alias. Its
  defense is placement: the random start this tree adopted in nifeos/nife#4336.
- OpenBSD i386 (`sys/arch/i386/i386/pmap.c` 1.234) has no direct map at all.
  `pmap_tmpmap_pa` maps a physical page at a per-CPU virtual address, one page table entry per CPU
  found by offsetting from the boot CPU's, and does no shootdown on unmap, with the comment that
  the entry is per-CPU. This is the temporary mapping this milestone needs.
- FreeBSD i386 (`sys/i386/i386/pmap.c`, stable/14, since i386 has left main) does the same in
  `quick_enter_page`: `critical_enter`, read the per-CPU `qmap_addr`, write its entry, `invlpg`, and
  `quick_remove_page` clears it and calls `critical_exit`. The thread cannot migrate or be
  preempted while it holds the slot.
- FreeBSD amd64 (`sys/amd64/amd64/pmap.c`, main) keeps a full direct map and its
  `pmap_quick_enter_page` returns the direct-map address for any page under `dmaplimit`. Only a page
  above it takes the slow path through one global `qframe` under a spin lock.
- FreeBSD sf_buf (`sys/kern/subr_sfbuf.c`, main) is the cached form: on a machine without a
  direct map, `sf_buf_alloc` keeps a hash of recent mappings so a page touched again reuses its
  address. Its `SFB_CPUPRIVATE` flag lets a caller skip the shootdown to other CPUs.
- seL4 x86_64 (`include/plat/pc99/plat/64/plat_mode/machine/hardware.h` and
  `src/arch/x86/64/kernel/vspace.c`, master) maps a fixed window of the first 512 GiB of physical
  memory at `PPTR_BASE`. Memory outside the window becomes device untyped, which `src/object/untyped.c`
  lets a program retype only into frames, never into kernel objects. So seL4 does split kernel-usable
  from user-only memory, but by address, not by ownership: a user frame inside the window
  still has an alias, and `lookupIPCBuffer` reads a thread's IPC buffer through it.
- XPFO, eXclusive Page Frame Ownership, was the paper's proposed defense: unmap a frame from the
  direct map when it goes to user space and map it back when it returns. Its authors posted it to Linux,
  which did not merge it, and the cost they cited was the TLB shootdown on each transition (recalled,
  not read).

None of the 64-bit systems above narrows its direct map to kernel-owned memory. The per-CPU
temporary mapping is old and well tested; the split of RAM by ownership is the new part.

## What this tree does today

`grep -rn phys_to_virt kernel/src` lists the sites. The ones that touch a frame a user program can
write are few:

- `sched/address_wait.rs` loads the user's 32-bit word through `phys_to_virt` after
  `translate_user` finds the frame.
- `system_call/address_space.rs` passes a just-mapped executable page's alias to `sync_icache`.
- the loader and the spawner write a child's image and stacks into frames that become the child's.
- `memory::zero_frames` zeroes every frame it allocates, user-bound ones included.

Everything else (`sched/rendezvous.rs`, `notification.rs`, `timer.rs`, `kmem.rs`, page tables)
touches frames the kernel owns, and keeps the direct map.

## A concrete example

`address_wait(space, va, expected)` today:

1. `translate_user(va)` returns the frame.
2. `phys_to_virt(frame)` gives the alias, and the kernel loads the word.

After this milestone, either of two ways, which is fork 3:

1. Through the user mapping. The space is the current one, so the kernel loads `va` itself inside a
   `stac`/`clac` pair, with a fault handler that turns a fault into `BadPointer`. No alias exists.
2. Through a per-CPU slot. The kernel disables preemption, writes the frame into this CPU's
   temporary entry, runs `invlpg` on it, loads the word, clears the entry and re-enables
   preemption.

The loader writing a child's stack is the case the first way cannot serve, because the child's
space is not current. It takes the per-CPU slot, one page at a time.

## The cost

Three costs, none measured yet; the milestone measures each before it ships.

- Each temporary touch. A page table entry write, an `invlpg` and a clear, against today's add.
  Only the sites listed above pay it. `script/fastpath-footprint` names the IPC fast-path closures,
  and a lane checks that none of them reaches a temporary mapping. If one does, the milestone stops
  and reports.
- Splitting RAM. The kernel must know, for each frame, whether a user program can write it. In
  the split-pool fork, that is a second allocator over a reserved range, with the sizing question
  that brings. In the unmap-on-transfer fork, each frame that moves between kernel and user use
  changes the direct map, which splits its 1 GiB and 2 MiB pages into 4 KiB ones and sends a TLB
  shootdown to every CPU.
- Page table memory. A direct map that covers a scattered set of frames needs 4 KiB entries
  where it now uses 1 GiB pages, up to 2 MiB of page tables per GiB covered.

## The forks for an architect

### Fork 1: how RAM is split

- A. Split pool: the kernel reserves a range at boot for its own objects. Only that range is in the
  direct map, and user frames come from the rest. This is seL4's split, made by ownership instead of
  by address. Nothing changes at run time, so there is no shootdown, but the pool has a size (fork
  2).
- B. Unmap on transfer, XPFO's way: one allocator, and the kernel removes a frame's direct-map entry
  when it maps the frame writable into a user space. This adapts to any workload but pays a shootdown and a
  page split on every transfer.
- Recommendation: A. It puts the cost at boot instead of on every map, and it is the restrictive
  choice: a later lane can let the pool grow, while nobody can take back B's run-time cost once
  programs depend on its flexibility. The recommendation would hold at equal implementation cost.

### Fork 2: the kernel pool's size, under fork 1 A

- A. A fixed share of RAM chosen at boot, with a floor, refusing a retype into a kernel object when
  it is full.
- B. A pool that grows in 1 GiB steps, adding direct-map entries but never removing them.
- Recommendation: B, with a refusal past a ceiling. A fixed share wastes memory on a small machine
  and starves a large one; growth that never shrinks needs no shootdown.

### Fork 3: how the kernel touches a user frame

- A. Per-CPU temporary slot, OpenBSD i386's `pmap_tmpmap_pa` and FreeBSD i386's
  `quick_enter_page`, for every touch.
- B. Through the user's own address with `stac`/`clac` when that space is current, and the per-CPU
  slot only when it is not (the loader, the spawner).
- Recommendation: B. The common touches happen in the current space, and a load through the user
  mapping costs no page table write and no `invlpg`. It needs SMAP-aware fault handling on x86_64
  and the equivalents on aarch64 (PAN) and riscv64 (`sstatus.SUM`).

**Fork 4: zeroing.** `zero_frames` zeroes a user-bound frame through the direct map today. Under
fork 1 A the frame is outside the map.

- A. Zero through the per-CPU slot when the allocator hands the frame out.
- B. Zero through the user mapping, after the kernel maps the frame into the user space.
- Recommendation: A. A frame must never reach a user mapping before it is zero, and B opens that
  window.

**Fork 5: which architectures.** aarch64 and riscv64 have a direct map of all RAM too.

- A. All three at once.
- B. x86_64 first, then the others as separate milestones.
- Recommendation: B, because each architecture's user-access gate (SMAP, PAN, SUM) is its own work,
  and the x86_64 one proves the split.

## The seven questions

1. What else the lane considered. Keeping the full map and relying on placement, OpenBSD amd64's
   choice: it lost because one leak undoes it. Narrowing by address, seL4's choice: it lost because
   a user frame inside the window still has an alias. XPFO is fork 1 B.
2. What this tree does today. The sites listed above; most direct-map users touch kernel-owned
   frames already, and the change reaches four sites.
3. Prior art. Listed above, read except where marked recalled.
4. Is the premise true. Yes for the alias: `phys_to_virt` reaches every RAM frame on all three
   architectures today. Nobody has shown the attack against nife; no exploit
   exists, and the milestone removes a class rather than fixing a found bug.
5. The cost. Stated above as structure; the milestone measures it on the QEMU benchmark suite,
   with the IPC and spawn benchmarks as the guard.
6. Reversibility. The split lives inside the kernel. No system call, wire format or published
   crate changes, so a later lane can widen the map again.
7. At equal cost. The recommendations above would hold if the options cost the same; none is
   about effort.

## Done when

On x86_64, the direct map maps no frame a user program can write, a test that reads such a
frame's old alias faults, and the IPC and spawn benchmarks move by no more than this file's
measured estimate.

## Index row

A narrowed direct map.
