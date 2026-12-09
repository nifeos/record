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
4. The order of the forks that the rule opens, listed under "Forks to come".

Nothing builds on this yet. Milestone 1232 (nife boots every processor the firmware describes)
builds the ruling on the processor bound; the rest of journey 10 waits on 1232.

## Where nife stands

Measured 2026-12-09 on `nifeos/nife@1d9de7a573`: nife runs at most 8 processors on any machine, and
a guest with 96 virtual processors parks the rest. The 8 is published in the current-processor
page's identity, and the kernel seats a processor at the slot its hardware id names. The walls
past 8 are in [`measurements.md`](0336-nife-grows-with-the-hardware/measurements.md#where-nife-stands).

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

FreeBSD's processor bound is the closest model for the bounds rule. `MAXCPU` is a build option
that grew from 16 in 2005 to 1024 in 2023, and each step forced modules outside the tree to be
rebuilt.

NetBSD and DragonFly where they are stronger. NetBSD can grow every processor's per-processor
area after boot, and it sizes its node array by the nodes the SRAT lists. DragonFly runs a
scheduler per processor and reaches another processor only by message, with one queue for each
pair, written by one side only. That is the shape of §11 (SMP: per-CPU run queues, message-based
migration), and DragonFly is its strongest prior art.

OpenBSD, the counterexample. One ticket lock guards the kernel, and 99 of 220 system calls
skip it. The slowest common path that still takes it sets the scaling.

Linux, the cross-check. `NR_CPUS` reaches 8,192 on x86_64, per-processor areas are mapped by node, and
the queued spin lock packs an MCS queue into four bytes.

The microkernel view. seL4 runs its kernel under one CLH queue lock and found the big lock fine on
four cores. Barrelfish replicates state and shares nothing between kernels, and found its
distributed capability system "unnecessarily complex" in hindsight.

## Where nife differs

nife is a microkernel whose servers are programs, so a system call and an IPC round trip are its
hot paths, where FreeBSD's are inside one kernel. Three differences follow.

Locks. FreeBSD blocks a waiter on a turnstile; nife's kernel locks spin with interrupts masked,
and nothing in the kernel sleeps. So nife takes FreeBSD's order of work (measure, split, then
improve the lock) and not its lock. A spinning lock has to queue (MCS as Linux does, CLH as seL4 does) and has
to stop spinning behind a holder the host has descheduled.

Where nife departs from seL4 and Barrelfish. The reference machine has 96 cores, past the plateau
of seL4's big lock, so nife keeps 761's direction: one lock for each object
that has one owner. Barrelfish replicated its capability system and regretted the complexity, so
nife keeps one shared kernel and splits its locks first. The multikernel, milestone 17
(multikernel-leaning scheduler), stays the far option.

A concrete example. A program on socket 0 calls a file server on socket 1. Under FreeBSD the wakeup
takes the remote processor's run-queue lock, and the line holding that lock crosses the sockets.
Under nife today the call takes `IPC_TABLES`, which every processor shares, so the caller waits on
every other caller. Under the destination the call takes the server's rendezvous lock and puts the
server on socket 1's run queue by message, as DragonFly does. Two lines cross the sockets, the call
and the reply.

## The bounds

[`bounds.md`](0336-nife-grows-with-the-hardware/bounds.md) lists about 50 fixed bounds: their value,
where each lives, and whether a second program depends on it. A published one is a one-way door
after the first release, because programs built against it keep running; before that release the
project accepts an interface break (ruled 2026-12-09). A kernel bound changes with a rebuild.

The rule proposed above follows FreeBSD and Linux. Every system keeps a processor ceiling set at
build time, and what scales is the memory. FreeBSD and Linux size real memory by what the machine has at boot, and spend only
index arrays and reserved addresses on the ceiling. When the machine passes a ceiling, both run with
what they can seat rather than stop, as nife already does with processors.

The kernel bounds a large server meets first are each work, not a fork. Milestones 1232 and 1234
take the processor and memory ones. A proposal takes the rest, the
[kernel bounds a large server meets](../roadmap/proposals/the-kernel-bounds-a-large-server-meets.md):
one IO APIC, 63 MSI vectors, one PCI segment, eight IOMMU units, a 2 TiB direct map, one GIC
collection, one NVMe queue and 3 NVMe client windows. The 255 live address spaces have a proposal of their own.

### Forks to come

The published bounds, in the order to bring them: what every server workload meets, then what only
a larger machine meets.

1. The processor bound, and whether a processor's id is its hardware id. Ruled; see below.
2. Threads in one process. Ruled; see below.
3. The user address space. Ruled; see below.
4. Capability slots in one thread. Ruled; see below.
5. Clients of one server. Ruled; see below.
6. One-page device and boot lists: 510 block devices on the roster, 102 boot information
   records, 4,080 bytes of program arguments. Ruled; see below.
7. Narrow fields in the file protocol: a 16-bit handle per server, a 32-bit node id in the
   extended attribute store.
8. Image sizes: a 256 MiB initial ramdisk and a 4 MiB spawnable image.

The machine statistics page's 8 processor lines follow fork 1. The boot archive's 32-bit file
sizes are not brought: the archive holds boot files only.

## The processor bound

Ruled 2026-12-09 (UTC), option A of the processor-bound fork. The rules in force:

- Processor ids are dense. CPU 0 is the boot processor and the others take the next number as the
  kernel brings them up, as FreeBSD numbers them. A processor's id is not its hardware id.
- The published ceiling is 1,024 processors, FreeBSD's on amd64 and arm64.
- The kernel allocates stacks and per-processor data for each present processor.
- The current-processor page carries a word that says how many processors the machine has.
- The bound leaves the page's identity. A later raise of the ceiling costs an old program its
  answer on the new processors and not its page. Decision A of milestone 1084
  (`current_cpu_contract`: what an outside maintainer would fix before it leaves) no longer holds: it put the bound in the identity.
- The machine statistics page holds a line for each present processor and grows past one 4 KiB
  frame when the count needs it.

The options not taken were a ceiling of 256 kept in the identity, the hardware id as the slot
with a bound of 128, and no ceiling at all.

## The thread bound

Ruled 2026-12-09 (UTC), option C of the thread-bound fork. The rules in force:

- The thread pages leave the published `moho_abi` layout. The kernel places each thread's page and
  returns its address from CONFIGURE, which is how programs already learn it.
- `THREAD_PAGE_SLOTS` and `thread_page_virtual_address` leave `current_cpu_contract`.
- The ceiling on threads in one process is a kernel build setting, 1,024 to start. Slots are dense
  and a new thread takes the lowest free one. A count word says how many threads exist, the same shape as the
  processor bound.
- The kernel keeps slot memory only for the threads that exist.
- A refused spawn gets its own error, as FreeBSD's `EPROCLIM` does.

The options not taken kept 16, grew the area to 511 pages, or let the spawner set the limit
(a later addition).

One follow-up is open. The system-wide table of 1,024 threads (`kernel/src/sched/ipc_tables.rs`) is
one that a single process could now fill, so it either grows or keeps a reserve.

## The address-space bound

Ruled 2026-12-09 (UTC), option C of the address-space fork. The rules in force:

- Below 2 GiB, everything stays fixed except the heap. That covers the startup page at
  `0x1800_0000`, the initial ramdisk window at `0x2000_0000`, the runtime and service windows, the
  pair pages, the image and the main stack. The heap's 256 MiB joins the runtime windows next to it.
- From 2 GiB to 4 GiB is a kernel area. The kernel places each thread's page there and hands over
  the address through CONFIGURE. New checks refuse a program's own mappings inside this area, in `kernel/src/system_call/memory_region.rs` and `page_frame.rs`, so the kernel starts
  enforcing part of the layout.
- From 4 GiB up to a ceiling, the program places everything itself. A `moho_abi`
  constant of 128 GiB sets the ceiling, below the riscv64 Sv39 floor of 224 GiB where the counter page sits. The
  runtime reports the ceiling to each program in a word, never above the constant. Tests report a
  lower value, to catch programs that hard-code it. The heap lives in this area and grows until
  the spawner's memory budget is spent.
- The rest of the 64 KiB thread-page area goes. Only slot 0, the current-processor page at
  `0x7FFF_F000`, stays. The main stack becomes 16 MiB less 4 KiB.
- A process with threads pays 8 KiB of page tables, or 12 KiB at 1,024 threads, from its own
  memory region.

The options not taken kept 2 GiB with rebalanced areas, fixed a 64 GiB heap, or added an opt-in
above the ceiling (a later addition).


One follow-up is open. Whether other map paths, such as MAP_INTO, need the same refusal in the
kernel area needs a check.

## The capability-slot bound

Ruled 2026-12-09 (UTC), option B of the capability-slot fork, with C as the fallback. The rules in
force:

- A thread's table starts at 64 slots and doubles on demand, paid from the process's own budget.
  It stops at a kernel build ceiling of at most 65,535, which is not published.
  `CAPABILITY_TABLE_SLOTS` leaves the published `moho_abi` interface.
- The fault slot stops being the last slot (63). The spawn call passes the fault endpoint instead,
  under B or C.
- This needs a growable table type in `capability_table` with new proofs, and a way to keep old
  tables valid for readers through `CURRENT_CAPABILITIES`. The places that assume 64 go: the join
  bitmask word, the kernel-stack array and the child table in the thread page.
- Milestone 778 (capability tables sized per process) measures the cost of growth first, because growth runs inside the global IPC lock
  and can fail. If B proves too costly on the call path, C applies without a second ruling: the
  spawner fixes the size at spawn.

The options not taken were a fixed 256, and B with a limit set by the spawner, which may follow as a
pure addition.

The full-table dropped reply is a related fix in nife under its own ruling, and does not depend on
this bound.

## The client bound

Ruled 2026-12-09 (UTC), option C' of the client fork. The rules in force:

- The spawner allocates one 64 KiB window per client when it hands out the client's badge. The
  job's budget pays for the window, which is mapped into the server's area above 4 GiB and into the
  client. The request size stays 64 KiB.
- Teardown stays reap, unbind, unmap. Badges and windows are separate things.
- Nothing is published: `CLIENT_WINDOWS` leaves both copies of the contract.
- The work is one 16-page run per window in place of the kernel's contiguous pool, and growable
  window bitmaps and `MAXIMUM_WINDOWS`. It is also a fixed low badge for the durable login window,
  and a `subtree_scope` `Bindings` sized at run time with an index for the grant-root check.
  Last, the progenitor's 1 MiB pool-view gaps move above 4 GiB. It builds after nife#4599, each
  badge's share of the server's 256 handles.
- The NVMe server's 3 windows are a kernel bound, since they size the IOMMU-confined DMA run. They
  join the kernel-bounds proposal, not this fork.

The options not taken raised the fixed number, put a capability on every call, had the client
register its buffer (a later addition), or shared one pool, which breaks confinement claim 24. The
prior art is in the appendix.

Two follow-ups are open. std's single locked file page is a bottleneck with many threads. The
contract's "serves exactly this many" text and the ext4 server's fold onto window 0 are already false.

## The one-page lists

Ruled 2026-12-09 (UTC), fork 6. The rules in force:

- The block roster, the boot information page and the program argument page take one shape: a
  size word, then a run of frames of any length. No published layout fixes how many entries a run
  holds.
- A run that can grow sits in the program-placed area above 4 GiB, and the program learns its
  address as it learns a thread page's under the address-space bound. It never takes a fixed gap below 4 GiB: the
  gap between the argument page at `0x1400_0000` and the resolver page would become a hidden
  ceiling.
- The limit on program arguments is not published. The maintainer set it provisionally at 256 KiB,
  charged to the job's budget.

The options not taken kept one page, chained pages, or a query by index. A query by index may
follow as an addition for hot-plug. The prior art is in [the appendix](0336-nife-grows-with-the-hardware/prior-art.md#the-bound-rulings).

The work is three proposals, in order: [the roster as a
run](../roadmap/proposals/the-block-roster-is-a-run-of-frames.md), [boot information version
2](../roadmap/proposals/boot-information-version-2-is-a-run-of-frames.md), and [program arguments
as a run](../roadmap/proposals/program-arguments-are-a-run-of-frames.md). A nife lane of its
own, nifeos/nife#4652, fixes the roster writer's silent drop.

## What is blocked until this is answered

Milestones 1233 to 1236 wait on 1232. The later forks wait on nothing but their turn.
