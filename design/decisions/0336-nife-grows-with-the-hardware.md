---
status: PROPOSED
raised: 2026-12-09
---

# 336. nife grows with the hardware

*The merge queue mints this section's number; 336 holds the place until then. The title and slug
are provisional.*

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`, from the architect's direction of that day:
nife's design targets large multi-socket servers and the hardware that follows them, with more
processors, more sockets, more memory and more storage. Development boards are cheap hardware to
test on, not the target. A two-socket server with 96 hardware threads is the first machine measured,
so far as a KVM guest; the bare-metal runs come with milestone 1233 (a contention census of every
kernel lock). It is not the ceiling.

[Journey 10 (nife grows with the hardware)](../journeys/10-nife-grows-with-the-hardware.md) is the
route. Three appendices hold what the prose budget has no room for:
[`bounds.md`](0336-nife-grows-with-the-hardware/bounds.md), every fixed bound in the kernel and its
interfaces; [`measurements.md`](0336-nife-grows-with-the-hardware/measurements.md), the numbers
taken for this section; and [`prior-art.md`](0336-nife-grows-with-the-hardware/prior-art.md).

## What is being decided

1. The destination. nife uses every processor, memory node, byte of RAM and drive a machine
   has, and its cost per operation stays near the one-processor cost as the machine grows.
2. The targets below, which say what "near" means and how to measure each.
3. The rule for bounds. No published interface fixes how many of a growing resource nife can
   use. A kernel table may keep a ceiling set at build time, provided the memory it costs follows
   the machine present and not the ceiling.
4. The order of the forks that the rule opens, listed under "Forks to come". Below and on the pull
   request, the first of them: the processor bound, ruled below.

Nothing builds on this yet. Milestone 1232 (nife boots every processor the firmware describes)
builds the ruling on the processor bound; the rest of journey 10 waits on 1232.

## Where nife stands

Measured 2026-12-09 on `nifeos/nife@1d9de7a573`:

- nife runs at most 8 processors on any machine. A guest with 96 virtual processors boots with 8
  online and parks the rest with an honest message. No count from 9 to 96 crashed.
- The 8 is `CPU_ID_BOUND`, part of the current-processor page's identity and so published. A
  program sizes its per-processor arrays by it.
- The kernel seats a processor at the slot its hardware id names. On a two-socket x86_64 server
  with SMT, socket 1's APIC ids begin at 64 or above, so 96 threads need a bound of at least 128
  unless ids become dense.
- Past 8, the next walls are 32 (the x86_64 MADT read, which also takes no x2APIC entries), 63 (the
  machine statistics page, one 4 KiB frame) and 64 (the online mask, one `usize`). 32 is the
  largest power of two the statistics page's one frame holds.
- Every seat costs 160,427 bytes of kernel image whether a processor sits in it or not; 151,552
  of that is stacks.
- The kernel reads no SRAT or SLIT. One frame bitmap under one lock spans all RAM, so the frames
  a processor gets land on either socket by chance.

## The targets

Proposed numbers. Each holds on the reference server at 96 busy processors, booted bare and as a
KVM guest with 96 virtual processors, and again on every larger machine the project reaches.

| target | proposed number | how it was chosen |
|---|---|---|
| null system call, cost per job | rises no more than 10% from 1 busy processor to 96 | radon's rise from one task to four after milestone 761 (capability lookup off the global lock) was 110 ticks to 120, 9%, with about 5 ticks of that from preemption. Holding that rise to 96 means no line on the path is shared |
| independent IPC pairs | 48 pairs reach at least 0.75 of 48 times one pair's throughput | reasoned, not measured: pairs that share nothing should add linearly, and 0.25 covers interrupt, timer and cache effects. seL4's big lock plateaued after 3 cores in its paper's worst case (prior art), so the number excludes a design that serializes the kernel |
| lock found held | at most 1% of acquisitions of any kernel lock, `IPC_TABLES` included, under the job mix | milestone 761 brought its lock to 0.05%. Boyd-Wickizer et al. show that a contended non-scalable lock collapses suddenly as processors are added, so a lock past 1% at 96 is a finding before it is a collapse |
| memory nodes | at least 95% of the frames the kernel takes for one processor's use come from that processor's node | FreeBSD's `DOMAINSET_PREF` policy, which falls back only when a node is empty |
| crossing a socket | an IPC round trip between sockets costs no more than one within a socket plus two cache-line transfers across sockets, measured on the same machine | the hardware's floor: the call and the reply each move at least one line. Barrelfish measured a one-line message at 180 cycles within a shared cache and 450 to 618 across sockets |
| as a guest | each number above within 10% of bare metal at the same processor count, and no collapse of the job mix when the host is loaded | a lock that spins behind a descheduled holder collapses under a loaded host ([measurements](0336-nife-grows-with-the-hardware/measurements.md)) |

The census of milestone 1233 (a contention census of every kernel lock) measures every target but
memory nodes for the first time; milestone 1234 (per-processor data and memory from the nearest
node) adds the counter that measures that one. A target it cannot measure stays in its report as unmeasured.

## Prior art

The full reading, with paths and lines, is in [`prior-art.md`](0336-nife-grows-with-the-hardware/prior-art.md).

FreeBSD, the model. SMPng took the Giant lock off one subsystem at a time. Its adaptive mutex
spins only while the owner runs on another processor, then blocks on a turnstile that lends the
owner the waiter's priority. Memory domains arrived with `vm_domain` and became `domainset` in
FreeBSD 12, with round robin, first touch, prefer and interleave policies.

FreeBSD's processor bound is the closest model for the bounds rule:

- `MAXCPU` grew from 16 (2005) to 32, 64, 256 and 1024 (2023) on amd64, and is a build option.
- The 2011 step replaced a one-word mask with a bitset, which nife's 64-bit online mask now needs.
- The 2023 step to 1024 widened processor indexes stored in one byte, made topology tables
  dynamic, and forced every module outside the tree to be rebuilt: the bound is part of the
  kernel's binary interface.
- Processor ids are dense. CPU 0 is the boot processor, the others take the next number as the
  firmware lists them, and `apic_cpuids[]`, sized at boot, maps a hardware id to its slot.
- FreeBSD allocates stacks and per-processor data for each present processor, from its own
  memory domain, so a large `MAXCPU` costs index arrays and reserved addresses, not memory.
- `MAXMEMDOM` is 8, reasoned as "a quad-socket board with dual-domain processors". A machine with
  more domains boots as one domain.

NetBSD and DragonFly where they are stronger. NetBSD can grow every processor's per-processor
area after boot, and it sizes its node array by the nodes the SRAT lists. DragonFly runs a
scheduler per processor and reaches another processor only by message, with one queue for each
pair, written by one side only. That is the shape of §11 (SMP: per-CPU run queues, message-based
migration), and DragonFly is its strongest prior art.

OpenBSD, the counterexample. One ticket lock guards the kernel, and a system call marked
`NOLOCK` skips it: 99 of 220 entries. `read` and `write` skip it; `link` and `unlink` do not. A
global lock removed one entry at a time leaves the slow paths behind it, and the slowest common
path sets the scaling.

Linux, the cross-check. `NR_CPUS` reaches 8,192 on x86_64, and the boot sets `nr_cpu_ids`.
Linux maps per-processor areas by node and backs them lazily. The queued spin lock packs an MCS queue
into four bytes.

The microkernel view. seL4 runs its kernel under one CLH queue lock and bounds processors at the
bits in a word. Peters et al. (APSys 2015) found the big lock fine on four cores, plateauing after
three in the worst case, and proposed a clustered multikernel past about eight. Barrelfish (SOSP
2009) replicates state and shares nothing between kernels, and found its distributed capability
system "unnecessarily complex" in hindsight.

## Where nife differs

nife is a microkernel whose servers are programs, so a system call and an IPC round trip are its
hot paths, where FreeBSD's are inside one kernel. Three differences follow.

Locks. FreeBSD blocks a waiter on a turnstile; nife's kernel locks spin with interrupts masked,
and nothing in the kernel sleeps. So nife takes FreeBSD's order of work (measure, split, then
improve the lock) and not its lock. A spinning lock has to queue (MCS as Linux does, CLH as seL4 does) and has
to stop spinning behind a holder the host has descheduled.

Where nife departs from seL4. seL4's paper finds a big lock fine on 4-core machines, and for Redis on 8 cores the lock did not
matter. The
reference machine has 96, past the paper's plateau, so nife keeps 761's direction: one lock for
each object that has one owner.

Where nife departs from Barrelfish. Barrelfish replicated its capability system across
kernels and regretted the complexity. nife keeps one shared kernel and splits its locks first. The
multikernel, milestone 17 (multikernel-leaning scheduler), stays the far option.

A concrete example. A program on socket 0 calls a file server on socket 1. Under FreeBSD the wakeup
takes the remote processor's run-queue lock, and the line holding that lock crosses the sockets.
Under nife today the call takes `IPC_TABLES`, which every processor in the machine shares, so the
caller waits on every other caller. Under the destination the call takes the server's rendezvous
lock and puts the server on socket 1's run queue by message, as DragonFly does. Two lines cross the
sockets, the call and the reply, and the target for crossing a socket holds the cost to exactly
that.

## The bounds

[`bounds.md`](0336-nife-grows-with-the-hardware/bounds.md) lists about 50 fixed bounds: their value,
where each lives, and whether a second program depends on it. A published one is a one-way door
after the first release, because programs built against it keep running; before that release the
project accepts an interface break (ruled 2026-12-09). A kernel bound changes with a rebuild.

The rule proposed above follows FreeBSD and Linux. Every system keeps a processor ceiling set at
build time: FreeBSD 1024, NetBSD and DragonFly 256, OpenBSD 255, Linux up to 8,192. What scales is
the memory. FreeBSD and Linux size real memory by what the machine has at boot, and spend only
index arrays and reserved addresses on the ceiling. When the machine passes a ceiling, both run with
what they can seat rather than stop, as nife already does with processors.

The kernel bounds a large server meets first are each work, not a fork. Milestones 1232 and 1234
take the processor and memory ones. A proposal takes the rest: the
[kernel bounds a large server meets](../roadmap/proposals/the-kernel-bounds-a-large-server-meets.md),
which covers one IO APIC, 63 MSI vectors, one PCI segment, eight IOMMU units, a 2 TiB direct map,
one GIC collection and one NVMe queue. The 255 live address spaces already have a proposal of
their own.

### Forks to come

The published bounds, in the order to bring them: first what every server workload meets, then the
ones that only a larger machine meets.

1. The processor bound, and whether a processor's id is its hardware id. Ruled; see below.
2. Threads in one process. Ruled; see below.
3. The user address space. Ruled; see below.
4. Capability slots in one thread: 64. A server with many clients meets it.
5. Clients of one server: 8 windows on a file server, 3 on an NVMe server.
6. One-page device and boot lists: 510 block devices on the roster, 102 boot information
   records, 4,080 bytes of program arguments.
7. Narrow fields in the file protocol: a 16-bit handle per server, a 32-bit node id in the
   extended attribute store.
8. Image sizes: a 256 MiB initial ramdisk and a 4 MiB spawnable image.

The machine statistics page's 8 processor lines follow fork 1: the page holds a line for each
present processor and grows past one frame when the count needs it. The boot archive's 32-bit file
sizes are not brought: the archive holds boot files only.

## The processor bound

Ruled 2026-12-10 (UTC), option A of the processor-bound fork. The rules in force:

- Processor ids are dense. CPU 0 is the boot processor and the others take the next number as the
  kernel brings them up, as FreeBSD numbers them. A processor's id is not its hardware id.
- The published ceiling is 1,024 processors, FreeBSD's on amd64 and arm64.
- Stacks and per-processor data are allocated for each present processor.
- The current-processor page carries a word that says how many processors the machine has.
- The bound leaves the page's identity. A later raise of the ceiling costs an old program its
  answer on the new processors and not its page. Decision A of milestone 1084
  (`current_cpu_contract`: what an outside maintainer would fix before it leaves) no longer holds:
  it put the bound in the identity.
- The machine statistics page holds a line for each present processor and grows past one 4 KiB
  frame when the count needs it.

The options not taken were three. One was dense ids with a ceiling of 256 and the bound kept in
the identity. One kept the hardware id as the slot, with a bound of 128. One had no ceiling, and
programs sized their arrays at run time from the page. The background, the measured costs and an example for each are the
`## What I need from you` comment on this section's pull request.

## The thread bound

Ruled 2026-12-10 (UTC), option C of the thread-bound fork. The rules in force:

- The thread pages leave the published `moho_abi` layout. The kernel places each thread's page and
  returns its address from CONFIGURE, which is how programs already learn it.
- `THREAD_PAGE_SLOTS` and `thread_page_virtual_address` leave `current_cpu_contract`.
- The ceiling on threads in one process is a kernel build setting, 1,024 to start. Slots are dense
  and the lowest free one is taken. A count word says how many threads exist, the same shape as the
  processor bound.
- The kernel keeps slot memory only for the threads that exist.
- A refused spawn gets its own error, as FreeBSD's `EPROCLIM` does.

The options not taken were three. One kept 16 and capped `available_parallelism` at 15. One grew the
area to 511 pages, which fixes 511 in the layout. One made the limit per process, set by the
spawner, which can be added later as a pure addition.

Prior art. FreeBSD bounds threads in one process by `max_threads_per_proc` (1,500 in
`sys/kern/kern_thr.c`), tunable at run time, and refuses with `EPROCLIM`. OpenBSD has only a
system-wide `maxthread`, with 5 held back for root. NetBSD has `maxlwp` and `RLIMIT_NTHR`
(`sys/kern/kern_proc.c`). Linux has `max_threads` and `RLIMIT_NPROC`.

One follow-up is open. The system-wide table of 1,024 threads (`kernel/src/sched/ipc_tables.rs`) is
one that a single process could now fill, so it either grows or keeps a reserve. The address-space
bound answers where the kernel places the pages.

## The address-space bound

Ruled 2026-12-10 (UTC), option C of the address-space fork. The rules in force:

- Below 2 GiB, everything stays fixed except the heap. That covers the startup page at
  `0x1800_0000`, the initial ramdisk window at `0x2000_0000`, the runtime and service windows, the
  pair pages, the image and the main stack. The heap's 256 MiB joins the runtime windows next to it.
  The image does not grow into it, because the service windows sit between them.
- From 2 GiB to 4 GiB is a kernel area. The kernel places each thread's page there and hands over
  the address through CONFIGURE. The kernel refuses a program's own mappings inside this area, with
  new checks in `kernel/src/system_call/memory_region.rs` and `page_frame.rs`, so the kernel starts
  enforcing part of the layout.
- From 4 GiB up to a ceiling, the program places everything itself. The ceiling is a `moho_abi`
  constant of 128 GiB, below the riscv64 Sv39 floor of 224 GiB where the counter page sits. The
  runtime reports the ceiling to each program in a word, never above the constant. Tests report a
  lower value, to catch programs that hard-code it. The heap lives in this area and grows until
  the spawner's memory budget is spent.
- The rest of the 64 KiB thread-page area is retired. Only slot 0, the current-processor page at
  `0x7FFF_F000`, stays. The main stack becomes 16 MiB less 4 KiB.
- A process with threads pays 8 KiB of page tables, or 12 KiB at 1,024 threads, from its own memory
  region (`map_at` in `kernel/src/user/address_space.rs`).

The options not taken were three. One kept 2 GiB and rebalanced the areas, but an 8 GiB cache still
fails and 1,024 threads with 2 MiB stacks do not fit. One fixed larger areas above 2 GiB, such as a
64 GiB heap, which fixes the number forever. One was a Linux-style opt-in above the ceiling, which
may follow later as a pure addition.

Prior art. FreeBSD on amd64 sets 32 GiB of data and 512 MiB of stack in `vmparam.h`, and its mmap
is not bounded by the data limit (`vm_mmap.c`). OpenBSD allows 128 GiB of data, 128 MiB by default,
and 32 MiB of stack. NetBSD allows 8 GiB of data and 128 MiB of stack. On all three BSDs these
limit the data segment and the stack, not the size of the address space. Linux keeps addresses
below 2^47 unless a program asks for more (`DEFAULT_MAP_WINDOW` in `page_64_types.h`).

One follow-up is open. Whether other map paths, such as MAP_INTO, need the same refusal in the
kernel area is still to be checked.

## What is blocked until this is answered

Milestones 1233 to 1236 wait on 1232. The later forks wait on nothing but their turn.
