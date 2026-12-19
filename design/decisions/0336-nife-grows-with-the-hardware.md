---
status: DECIDED
raised: 2026-12-09
decided: 2026-12-09
ratified_by: calef
---

# 336. nife grows with the hardware

*The merge queue mints this section's number; 336 holds the place until then. The title and slug
are provisional.*

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`: nife's design targets large multi-socket
servers and the hardware that follows them. Development boards are cheap hardware to test on, not
the target. A two-socket server with 96 hardware threads is the first machine measured, so far as a
KVM guest. It is not the ceiling.

Accepted 2026-12-09 (UTC) as a whole, with every fork below ruled the same day. Acceptance does not
ratify the section, journey or milestone numbers, the slugs or the appendix names: they stay
provisional.

[Journey 10 (nife grows with the hardware)](../journeys/10-nife-grows-with-the-hardware.md) is the
route. Three appendices hold the detail:
[`bounds.md`](0336-nife-grows-with-the-hardware/bounds.md),
[`measurements.md`](0336-nife-grows-with-the-hardware/measurements.md) and
[`prior-art.md`](0336-nife-grows-with-the-hardware/prior-art.md).

## What is decided

1. The destination. nife uses every processor, memory node, byte of RAM and drive a machine
   has, and its cost per operation stays near the one-processor cost as the machine grows.
2. The targets below, which say what "near" means and how to measure each.
3. The rule for bounds. No published interface fixes how many of a growing resource nife can
   use. The one published form allowed is a ceiling that a later release raises without breaking
   an old program, because the program reads at run time what its machine has. The 1,024
   processors with the page's count word are one; the 128 GiB constant with the runtime's ceiling
   word is another. A kernel table may keep a ceiling set at build time, provided the memory it
   costs follows the machine present and not the ceiling.
4. The forks that the rule opens, listed under "The forks".

Work builds on the rulings already, each section naming its own. Milestone 1232 (nife boots every
processor the firmware describes) builds the processor bound; the rest of journey 10 waits on it.

## Where nife stands

Measured 2026-12-09 on `nifeos/nife@1d9de7a573`: nife runs at most 8 processors on any machine, and
a guest with 96 virtual processors parks the rest. The current-processor page's identity publishes
the 8, and the kernel seats a processor at the slot its hardware id names. The walls past 8 are in [`measurements.md`](0336-nife-grows-with-the-hardware/measurements.md#where-nife-stands).

## The targets

Each holds on the reference server at 96 busy processors, bare and as a KVM guest, and on every
larger machine the project reaches. [`measurements.md`](0336-nife-grows-with-the-hardware/measurements.md#how-the-targets-were-chosen)
gives the reason for each.

| target | number |
|---|---|
| null system call, cost per job | rises no more than 10% from 1 busy processor to 96 |
| independent IPC pairs | 48 pairs reach at least 0.75 of 48 times one pair's throughput |
| lock found held | at most 1% of acquisitions of any kernel lock, `IPC_TABLES` included, under the job mix |
| memory nodes | at least 95% of the frames the kernel takes for one processor's use come from that processor's node |
| crossing a socket | an IPC round trip between sockets costs no more than one within a socket plus two cache-line transfers across sockets, measured on the same machine |
| as a guest | each number above within 10% of bare metal at the same processor count, and no collapse of the job mix when the host is loaded |

Milestone 1233 (a contention census of every kernel lock) measures every target but memory nodes,
which milestone 1234 (per-processor data and memory from the nearest node) adds.

## Prior art

The full reading, with paths and lines, is in [`prior-art.md`](0336-nife-grows-with-the-hardware/prior-art.md).

FreeBSD, the model, took the Giant lock off one subsystem at a time, and its `MAXCPU` grew from 16
in 2005 to 1024 in 2023. NetBSD sizes its node array from the SRAT. DragonFly runs a scheduler per
processor and reaches another only by message, the shape of §11 (SMP: per-CPU run queues,
message-based migration). OpenBSD, the counterexample, guards the kernel with one ticket lock.
Linux, the cross-check, reaches 8,192 processors. seL4 runs under one CLH queue lock. Barrelfish
shares nothing between kernels, and judged its distributed capability system too complex.

## Where nife differs

nife is a microkernel whose servers are programs, so a system call and an IPC round trip are its
hot paths, where FreeBSD's are inside one kernel. Three differences follow.

Locks. FreeBSD blocks a waiter on a turnstile; nife's kernel locks spin with interrupts masked.
So nife takes FreeBSD's order of work (measure, split, then improve the lock) and not its lock. A
spinning lock has to queue, as MCS and CLH do, and stop spinning behind a descheduled holder.

seL4 and Barrelfish. The reference machine has 96 hardware threads on 48 cores, past the plateau of
seL4's big lock, so nife keeps 761's direction: one lock for each object that has one owner. Unlike
Barrelfish, nife keeps one shared kernel. The multikernel, milestone 17 (multikernel-leaning scheduler), stays the far
option.

A concrete example. A program on socket 0 calls a file server on socket 1. Under nife today the
call takes `IPC_TABLES`, which every processor shares, so the caller waits on every other caller.
Under the destination the call takes the server's rendezvous lock and puts the server on socket 1's
run queue by message, as DragonFly does. Two lines cross the sockets, the call and the reply.

## The bounds

[`bounds.md`](0336-nife-grows-with-the-hardware/bounds.md) lists about 50 fixed bounds. A
published one is a one-way door after the first release; before that release the project accepts
an interface break (ruled 2026-12-09). A kernel bound changes with a rebuild.

The rule above follows FreeBSD and Linux: each keeps a processor ceiling set at build time, sizes
memory by what the machine has at boot, and runs with what it can seat when the machine passes the
ceiling.

The kernel bounds a large server meets are work, not forks. Milestones 1232 and 1234 take the
processor and memory ones, and [a proposal](../roadmap/1317-the-kernel-bounds-a-large-server-meets.md)
takes the rest: IO APICs, MSI vectors, PCI segments, IOMMU units, the direct map, GIC collections
and NVMe queues and windows. The 255 live address spaces have a proposal of their own.

### The forks

The published bounds: what every server workload meets, then what only a larger machine meets.
Each has its ruling below.

1. The processor bound, and whether a processor's id is its hardware id.
2. Threads in one process.
3. The user address space.
4. Capability slots in one thread.
5. Clients of one server.
6. One-page device and boot lists.
7. Narrow fields in the file protocol.
8. Image sizes: a 4 MiB spawnable image and a 256 MiB initial ramdisk, two decisions.

The machine statistics page's 8 processor lines follow fork 1. The boot archive's 32-bit file
sizes stay: the archive holds boot files only.

## The processor bound

Ruled 2026-12-09 (UTC), option A of the processor-bound fork. The rules in force:

- Processor ids are dense. CPU 0 is the boot processor and the others take the next number as the
  kernel brings them up, as FreeBSD numbers them. A processor's id is not its hardware id.
- The published ceiling is 1,024 processors, FreeBSD's on amd64 and arm64.
- The kernel allocates stacks and per-processor data for each present processor.
- The current-processor page carries a word that says how many processors the machine has.
- The bound leaves the page's identity, so a later raise costs an old program its answer on the
  new processors and not its page. This overrules Decision A of milestone 1084
  (`current_cpu_contract`: what an outside maintainer would fix before it leaves).
- The machine statistics page holds a line for each present processor and grows past one 4 KiB
  frame when the count needs it.

The options not taken were a ceiling of 256 kept in the identity, the hardware id as the slot
with a bound of 128, and no ceiling at all.

## The thread bound

Ruled 2026-12-09 (UTC), option C of the thread-bound fork. The rules in force:

- The thread pages leave the published `moho_abi` layout. The kernel places each thread's page and
  returns its address from CONFIGURE.
- `THREAD_PAGE_SLOTS` and `thread_page_virtual_address` leave `current_cpu_contract`.
- The ceiling on threads in one process is a kernel build setting, 1,024 to start. Slots are dense
  and a new thread takes the lowest free one. A count word says how many threads exist, the same shape as the
  processor bound.
- The kernel keeps slot memory only for the threads that exist.
- A refused spawn gets its own error, as FreeBSD's `EPROCLIM` does.

The options not taken kept 16, grew the area to 511 pages, or let the spawner set the limit. [The kernel places thread pages](../roadmap/1318-the-kernel-places-thread-pages.md)
carries the work.

## The address-space bound

Ruled 2026-12-09 (UTC), option C of the address-space fork. The rules in force:

- Below 2 GiB, everything stays fixed except the heap: the startup page at `0x1800_0000`, the
  initial ramdisk window at `0x2000_0000` (256 MiB, [the ramdisk ruling](#the-initial-ramdisk)),
  the runtime and service windows, the pair pages, the image and the main stack. The heap's 256 MiB
  joins the runtime windows next to it.
- From 2 GiB to 4 GiB is a kernel area, holding each thread's page. New checks refuse a program's
  own mappings inside it, so the kernel starts enforcing part of the layout.
- The program's area runs from 4 GiB up to a ceiling, shared under [placement above 4
  GiB](#placement-above-4-gib). A `moho_abi` constant of 128 GiB sets the ceiling, below the
  riscv64 Sv39 floor of 224 GiB where the counter page sits. The runtime reports the ceiling to
  each program in a word, never above the constant, and tests report a lower value to catch
  programs that hard-code it. The heap grows here within the spawner's budget.
- Of the 64 KiB thread-page area, only the current-processor page at `0x7FFF_F000` stays. The main
  stack becomes 16 MiB less 4 KiB.
- A process with threads pays 8 KiB of page tables, or 12 KiB at 1,024 threads, from its own
  memory region.

The options not taken kept 2 GiB, fixed a 64 GiB heap, or added an opt-in above the ceiling. [A program places its memory above 4
GiB](../roadmap/1309-a-program-places-its-memory-above-4-gib.md) carries the work.

### Placement above 4 GiB

A maintainer rule, provisional; it publishes nothing, so it changes without a ruling. Three
rulings put memory above 4 GiB that a program does not place itself: the client windows, the runs
of the one-page lists and the progenitor's scratch window. The rule keeps two placers apart:

- The program places its own memory, the heap included, anywhere in its area outside the bands
  below.
- The kernel and the spawner place only inside a band each reports to the program through the
  startup page, as a start and a length. The program places nothing inside a band.
- The progenitor's scratch window is its own memory: the progenitor places it as any program places
  its memory.

## The capability-slot bound

Ruled 2026-12-09 (UTC), option B of the capability-slot fork, with C as the fallback. The rules in
force:

- A thread's table starts at 64 slots and doubles on demand, paid from the process's own budget.
  It stops at a kernel build ceiling of at most 65,535, which is not published.
  `CAPABILITY_TABLE_SLOTS` leaves the published `moho_abi` interface.
- The fault slot stops being the last slot (63). The spawn call passes the fault endpoint instead,
  under B or C.
- Milestone 778 (capability tables sized per process) measures the cost of growth first, since it
  runs inside the global IPC lock. If B costs too much on the call path, C applies without a
  second ruling: the spawner fixes the size at spawn.

The options not taken were a fixed 256, and B with a limit set by the spawner. [Capability tables grow on demand](../roadmap/1312-capability-tables-grow-on-demand.md)
carries the work.

## The client bound

Ruled 2026-12-09 (UTC), option C' of the client fork. The rules in force:

- The spawner allocates one 64 KiB window per client, paid by the job's budget, when it hands out
  the client's badge. It maps the window into the server and the client inside the band it reports
  to each ([placement above 4 GiB](#placement-above-4-gib)). Requests stay 64 KiB.
- Teardown stays reap, unbind, unmap. Badges and windows are separate things.
- The contract publishes nothing: `CLIENT_WINDOWS` leaves both of its copies.
- The NVMe server's 3 windows are a kernel bound, since they size the IOMMU-confined DMA run. They
  join the kernel-bounds proposal, not this fork.

The options not taken raised the fixed number, put a capability on every call, had the client
register its buffer, or shared one pool, which breaks confinement claim 24. [A window for each client of a
server](../roadmap/1310-a-window-for-each-client-of-a-server.md) carries the work, after
nifeos/nife#4599.

## The one-page lists

Ruled 2026-12-09 (UTC), fork 6. The rules in force:

- The block roster, the boot information page and the program argument page take one shape: a
  size word, then a run of frames of any length. No published layout fixes how many entries a run
  holds.
- A run that can grow sits above 4 GiB, inside the band its placer, the kernel or the spawner,
  reports through the startup page ([placement above 4 GiB](#placement-above-4-gib)). The program
  learns the run's address as it learns a thread page's. A fixed gap below 4 GiB would become a
  hidden ceiling.
- The limit on program arguments is not published. The maintainer set it provisionally at 256 KiB,
  charged to the job's budget.

The options not taken kept one page, chained pages, or a query by index, which may follow for
hot-plug.

The work is three proposals, in order: [the roster as a
run](../roadmap/1315-the-block-roster-is-a-run-of-frames.md), [boot information version
2](../roadmap/1311-boot-information-version-2-is-a-run-of-frames.md), and [program arguments
as a run](../roadmap/1314-program-arguments-are-a-run-of-frames.md). A nife lane of its
own, nifeos/nife#4652, fixes the roster writer's silent drop.

## The file handle

Ruled 2026-12-09 (UTC), fork 7. The rules in force:

- Interface 15's file handle is a 32-bit opaque value. Handle 0 is `ROOT`, and the contract names
  one more value that no server mints.
- `MAXIMUM_HANDLE` leaves the contract. How many handles a server holds open is its own limit.
- A server may spend some of the 32 bits on generation bits, so a stale handle never names a newer
  file.
- The request word's length field narrows to 17 bits, exactly 64 KiB. The 7 bits above it stay
  reserved and must hold zero.
- Interface 15 goes to the next major version (4.0).

The options not taken kept the 16-bit handle per server or per client, or widened it to 64 bits,
which needs a third request word. A 24-bit length lost under restrictive-first: widening it later
costs clients nothing. FreeBSD, OpenBSD, Linux and seL4 all publish a handle of 32 bits or more
with no count ([the appendix](0336-nife-grows-with-the-hardware/prior-art.md#the-bound-rulings)).

The RedoxFS server's extended attribute store keeps its 32-bit node id, provisionally, as a limit
that goes when RedoxFS goes. nifeos/moho_abi#54 carries the work, then
nifeos/nife#4657 after nifeos/nife#4563 (nife takes the file system and block protocols from
moho_abi).

## The spawnable image

Ruled 2026-12-09 (UTC), option I4 of fork 8's first decision. The rules in force:

- `IMAGE_MAXIMUM_PAGES` (4 MiB) leaves the contract the shell, `jig` and the progenitor share.
  The published limit becomes `moho_abi`'s 496 MiB image band.
- The progenitor keeps an unpublished build ceiling, 64 MiB to start (maintainer provisional).
- The caller pays: staging, the child's pages and a held job's region from its session arena or
  slice; a non-held job's from the job pool.
- The console session's ceiling and arena are half what is free after kept pools, never less than
  `SHELL_BUDGET_PAGES`; `swish -c` defaults to a 448-page slice of its parent's (`--pass
  memory=<pages>` sets it), and none raises its ceiling (maintainer provisional, 2026-12-12).
- The progenitor copies each page once into the child, hashing in file order and dropping bytes
  outside loadable segments after hashing (§219 (how the shell names an installed
  program to the spawner)). It refuses a segment whose file offset and address differ modulo the
  page size. The boot image pool goes.
- Size refusals get their own answers: too large, no memory.
- The progenitor's scratch window moves into its area above 4 GiB.

The options not taken: I1 kept 4 MiB, which refuses a compiler; I2 fixed 64 MiB, reserving 200
MiB every boot; I3, which I4 extends, had no build ceiling. Executable caps are large: FreeBSD
32 GiB, OpenBSD 512 MiB, NetBSD 8 GiB, Linux none. nife follows FreeBSD: a build ceiling never
read, a budget the caller pays
([the appendix](0336-nife-grows-with-the-hardware/prior-art.md#the-bound-rulings)).
nifeos/nife#4663 carries the work, with partsfoundry/static_elf#16.

## The initial ramdisk

Ruled 2026-12-09 (UTC), option R1 of fork 8's second decision. The rules in force:

- `moho_abi` keeps `INITIAL_RAMDISK_MAXIMUM_BYTES`, 256 MiB, published, and the window at
  `0x2000_0000` holds it.
- The archive writer refuses an archive larger than the bound at build time, as OpenBSD's
  `rdsetroot` refuses a file system larger than its kernel's space.
- The kernel halts at boot on a larger archive, naming its size and the bound.
- `supervision_contract`'s `IMAGES_SPAN_MAXIMUM`, the span of the supervised programs' images
  from `0x3010_0000`, keeps its value.

A ramdisk does not grow with the machine, since programs past boot load from disk, so §336's rule
does not reach it. Option R2, in which the kernel places an oversized archive elsewhere and reports
its address through the startup page, stays open as a later addition. Option R3, mapping whatever
the loader gives, lost: an archive past the bound runs into the windows at `0x3000_0000`, and the
boot fails without naming the cause.

Every BSD bounds its memory root at build time: OpenBSD by `MINIROOTSIZE`, NetBSD by
`MEMORY_DISK_ROOT_SIZE`, FreeBSD by `MD_ROOT_SIZE` for an embedded root. Linux bounds the initramfs
by memory only ([the appendix](0336-nife-grows-with-the-hardware/prior-art.md#the-bound-rulings)).
nifeos/nife#4667 carries the work.

## What is blocked until this is answered

Milestones 1233 to 1236 wait on 1232. No fork waits.
