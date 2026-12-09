---
status: DECIDED
raised: 2026-12-09
decided: 2026-12-09
ratified_by: calef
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

Accepted 2026-12-09 (UTC) as a whole, with every fork below ruled the same day. Acceptance does not
ratify the section, journey or milestone numbers, the slugs or the appendix names: they stay
provisional.

[Journey 10 (nife grows with the hardware)](../journeys/10-nife-grows-with-the-hardware.md) is the
route. Three appendices hold what the prose budget has no room for:
[`bounds.md`](0336-nife-grows-with-the-hardware/bounds.md), every fixed bound in the kernel and its
interfaces; [`measurements.md`](0336-nife-grows-with-the-hardware/measurements.md), the numbers
taken for this section; and [`prior-art.md`](0336-nife-grows-with-the-hardware/prior-art.md).

## What is decided

1. The destination. nife uses every processor, memory node, byte of RAM and drive a machine
   has, and its cost per operation stays near the one-processor cost as the machine grows.
2. The targets below, which say what "near" means and how to measure each.
3. The rule for bounds. No published interface fixes how many of a growing resource nife can
   use. The one published form allowed is a ceiling that can be raised without breaking an old
   program, because the program reads at run time what the machine it runs on has: the 1,024
   processors of the processor bound, with the page's count word, and the 128 GiB constant of the
   address-space bound, with the ceiling word the runtime reports. A kernel table may keep a
   ceiling set at build time, provided the memory it costs follows the machine present and not the
   ceiling.
4. The forks that the rule opens, in the order they were brought, listed under "The forks".

Work builds on the rulings already: nifeos/moho_abi#54 for fork 7, and nifeos/nife#4657,
nifeos/nife#4663 and nifeos/nife#4667. Milestone 1232 (nife boots every processor the firmware
describes) builds the ruling on the processor bound; the rest of journey 10 waits on 1232.

## Where nife stands

Measured 2026-12-09 on `nifeos/nife@1d9de7a573`: nife runs at most 8 processors on any machine, and
a guest with 96 virtual processors parks the rest. The 8 is published in the current-processor
page's identity, and the kernel seats a processor at the slot its hardware id names. The walls
past 8 are in [`measurements.md`](0336-nife-grows-with-the-hardware/measurements.md#where-nife-stands).

## The targets

Each holds on the reference server at 96 busy processors, booted bare and as a
KVM guest with 96 virtual processors, and again on every larger machine the project reaches. How
each was chosen is in [`measurements.md`](0336-nife-grows-with-the-hardware/measurements.md#how-the-targets-were-chosen).

| target | number |
|---|---|
| null system call, cost per job | rises no more than 10% from 1 busy processor to 96 |
| independent IPC pairs | 48 pairs reach at least 0.75 of 48 times one pair's throughput |
| lock found held | at most 1% of acquisitions of any kernel lock, `IPC_TABLES` included, under the job mix |
| memory nodes | at least 95% of the frames the kernel takes for one processor's use come from that processor's node |
| crossing a socket | an IPC round trip between sockets costs no more than one within a socket plus two cache-line transfers across sockets, measured on the same machine |
| as a guest | each number above within 10% of bare metal at the same processor count, and no collapse of the job mix when the host is loaded |

The census of milestone 1233 (a contention census of every kernel lock) measures every target but
memory nodes for the first time; milestone 1234 (per-processor data and memory from the nearest
node) adds the counter that measures that one. A target it cannot measure stays in its report as unmeasured.

## Prior art

The full reading, with paths and lines, is in [`prior-art.md`](0336-nife-grows-with-the-hardware/prior-art.md).

FreeBSD, the model. SMPng took the Giant lock off one subsystem at a time, an adaptive mutex blocks
on a turnstile, and `MAXCPU`, a build option, grew from 16 in 2005 to 1024 in 2023.

NetBSD grows each processor's per-processor area after boot and sizes its node array from the SRAT.

DragonFly runs a scheduler per processor and reaches another only by message, the shape of §11
(SMP: per-CPU run queues, message-based migration).

OpenBSD, the counterexample. One ticket lock guards the kernel, and 99 of 220 system calls skip it.

Linux, the cross-check. `NR_CPUS` reaches 8,192 on x86_64, and the queued spin lock packs an MCS
queue into four bytes.

seL4 runs its kernel under one CLH queue lock, and found the big lock fine on four cores.

Barrelfish shares nothing between kernels, and in hindsight judged its distributed capability
system too complex.

## Where nife differs

nife is a microkernel whose servers are programs, so a system call and an IPC round trip are its
hot paths, where FreeBSD's are inside one kernel. Three differences follow.

Locks. FreeBSD blocks a waiter on a turnstile; nife's kernel locks spin with interrupts masked,
and nothing in the kernel sleeps. So nife takes FreeBSD's order of work (measure, split, then
improve the lock) and not its lock. A spinning lock has to queue (MCS as Linux does, CLH as seL4 does) and has
to stop spinning behind a holder the host has descheduled.

Where nife departs from seL4 and Barrelfish. The reference machine has 96 hardware threads on 48 cores, past the plateau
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

The rule above follows FreeBSD and Linux. Every system keeps a processor ceiling set at
build time, and what scales is the memory. FreeBSD and Linux size real memory by what the machine has at boot, and spend only
index arrays and reserved addresses on the ceiling. When the machine passes a ceiling, both run with
what they can seat rather than stop, as nife already does with processors.

The kernel bounds a large server meets first are each work, not a fork. Milestones 1232 and 1234
take the processor and memory ones. A proposal takes the rest, the
[kernel bounds a large server meets](../roadmap/proposals/the-kernel-bounds-a-large-server-meets.md):
one IO APIC, 63 MSI vectors, one PCI segment, eight IOMMU units, a 2 TiB direct map, one GIC
collection, one NVMe queue and 3 NVMe client windows. The 255 live address spaces have a proposal of their own.

### The forks

The published bounds, in the order they were brought: what every server workload meets, then what
only a larger machine meets. Every one is ruled.

1. The processor bound, and whether a processor's id is its hardware id. Ruled; see below.
2. Threads in one process. Ruled; see below.
3. The user address space. Ruled; see below.
4. Capability slots in one thread. Ruled; see below.
5. Clients of one server. Ruled; see below.
6. One-page device and boot lists: 510 block devices on the roster, 102 boot information
   records, 4,080 bytes of program arguments. Ruled; see below.
7. Narrow fields in the file protocol: a 16-bit handle per server, a 32-bit node id in the
   extended attribute store. Ruled; see below.
8. Image sizes: a 4 MiB spawnable image and a 256 MiB initial ramdisk, two decisions. Ruled; see
   below.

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
(a later addition). [The kernel places thread pages](../roadmap/proposals/the-kernel-places-thread-pages.md)
carries the work.

## The address-space bound

Ruled 2026-12-09 (UTC), option C of the address-space fork. The rules in force:

- Below 2 GiB, everything stays fixed except the heap. That covers the startup page at
  `0x1800_0000`, the initial ramdisk window at `0x2000_0000` (which holds at most the 256 MiB that
  [the ramdisk ruling](#the-initial-ramdisk) keeps and enforces), the runtime and service windows,
  the pair pages, the image and the main stack. The heap's 256 MiB joins the runtime windows next
  to it.
- From 2 GiB to 4 GiB is a kernel area. The kernel places each thread's page there and hands over
  the address through CONFIGURE. New checks refuse a program's own mappings inside this area, in `kernel/src/system_call/memory_region.rs` and `page_frame.rs`, so the kernel starts
  enforcing part of the layout.
- From 4 GiB up to a ceiling is the program's area. The program places its own memory there, and
  the kernel and the spawner place only inside the bands that [placement above 4
  GiB](#placement-above-4-gib) gives them. A `moho_abi`
  constant of 128 GiB sets the ceiling, below the riscv64 Sv39 floor of 224 GiB where the counter page sits. The
  runtime reports the ceiling to each program in a word, never above the constant. Tests report a
  lower value, to catch programs that hard-code it. The heap lives in this area and grows until
  the spawner's memory budget is spent.
- The rest of the 64 KiB thread-page area goes. Only slot 0, the current-processor page at
  `0x7FFF_F000`, stays. The main stack becomes 16 MiB less 4 KiB.
- A process with threads pays 8 KiB of page tables, or 12 KiB at 1,024 threads, from its own
  memory region.

The options not taken kept 2 GiB with rebalanced areas, fixed a 64 GiB heap, or added an opt-in
above the ceiling (a later addition). [A program places its memory above 4
GiB](../roadmap/proposals/a-program-places-its-memory-above-4-gib.md) carries the work.

### Placement above 4 GiB

A maintainer rule, provisional. Nothing in it is published, so it can change without a ruling.
Three later rulings put things above 4 GiB that a program does not place itself: the client
windows of the client bound, the runs of the one-page lists, and the progenitor's scratch window of
the spawnable image. The rule keeps two placers from colliding:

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
- Milestone 778 (capability tables sized per process) measures the cost of growth first, because growth runs inside the global IPC lock
  and can fail. If B proves too costly on the call path, C applies without a second ruling: the
  spawner fixes the size at spawn.

The options not taken were a fixed 256, and B with a limit set by the spawner, which may follow as a
pure addition. [Capability tables grow on demand](../roadmap/proposals/capability-tables-grow-on-demand.md)
carries the work.

The full-table dropped reply is a related fix in nife under its own ruling, and does not depend on
this bound.

## The client bound

Ruled 2026-12-09 (UTC), option C' of the client fork. The rules in force:

- The spawner allocates one 64 KiB window per client when it hands out the client's badge. The
  job's budget pays for the window, which the spawner maps above 4 GiB into the server and into the
  client, inside the band it reports to each ([placement above 4 GiB](#placement-above-4-gib)).
  The request size stays 64 KiB.
- Teardown stays reap, unbind, unmap. Badges and windows are separate things.
- Nothing is published: `CLIENT_WINDOWS` leaves both copies of the contract.
- The NVMe server's 3 windows are a kernel bound, since they size the IOMMU-confined DMA run. They
  join the kernel-bounds proposal, not this fork.

The options not taken raised the fixed number, put a capability on every call, had the client
register its buffer (a later addition), or shared one pool, which breaks confinement claim 24. The
prior art is in the appendix. [A window for each client of a
server](../roadmap/proposals/a-window-for-each-client-of-a-server.md) carries the work, after
nifeos/nife#4599.

## The one-page lists

Ruled 2026-12-09 (UTC), fork 6. The rules in force:

- The block roster, the boot information page and the program argument page take one shape: a
  size word, then a run of frames of any length. No published layout fixes how many entries a run
  holds.
- A run that can grow sits above 4 GiB, inside the band its placer, the kernel or the spawner,
  reports through the startup page ([placement above 4 GiB](#placement-above-4-gib)). The program
  learns the run's address as it learns a thread page's under the address-space bound. It never
  takes a fixed gap below 4 GiB: the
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

The options not taken kept the 16-bit handle, which holds 65,535 per server for good, or numbered
handles per client in 16 bits, which holds 65,535 per client against the 1,048,576 Linux allows by
default. A 64-bit handle would need a third request word, since READ and WRITE already carry the
offset in word 2: a large change for room no server needs. A 24-bit length lost under
restrictive-first, since widening the length later costs clients nothing and taking bits back
breaks them. FreeBSD, OpenBSD, Linux and seL4 all publish a handle of 32 bits or more with no count
in the interface; [the appendix](0336-nife-grows-with-the-hardware/prior-art.md#the-bound-rulings)
has the detail.

The RedoxFS server's extended attribute store names its records by a 32-bit node id
(`store::file_name(node_id: u32)`). The maintainer holds this provisionally as a limit inherited
from RedoxFS, which goes when RedoxFS goes. nifeos/moho_abi#54 carries the work, then
nifeos/nife#4657 after nifeos/nife#4563 (nife takes the file system and block protocols from
moho_abi).

## The spawnable image

Ruled 2026-12-09 (UTC), option I4 of fork 8's first decision. The rules in force:

- `IMAGE_MAXIMUM_PAGES` (4 MiB) leaves the contract the shell, `jig` and the progenitor share.
  The published limit becomes `moho_abi`'s 496 MiB image band.
- The progenitor keeps an unpublished build ceiling, 64 MiB to start (maintainer provisional).
- The caller pays. The shell's budget is half the memory free at boot (maintainer provisional).
  Staging comes from the sender's budget while an image is in flight, and the child's pages from
  the job region that budget pays.
- The progenitor copies each page once, into the child, hashing in file order. It hashes bytes
  outside every loadable segment and drops them, so the sender cannot change what it hashed (§219
  (how the shell names an installed program to the spawner)). It refuses a segment whose file
  offset and address differ modulo the page size. The boot image pool goes.
- Size refusals get their own answers: too large, and no memory.
- The progenitor's scratch window moves above 4 GiB, into its own area ([placement above 4
  GiB](#placement-above-4-gib)).

The options not taken were I1, keeping 4 MiB with a refusal of its own, which still refuses a
compiler; I2, a fixed 64 MiB, which reserves about 200 MiB at boot on every machine; and I3, the
image band alone with no build ceiling, which I4 extends. No system publishes a small fixed ceiling
on an executable. FreeBSD checks text against `maxtsiz` (32 GiB on amd64), data against
`RLIMIT_DATA` and the whole against `RLIMIT_VMEM` at exec, and refuses with `ENOMEM`. OpenBSD's
`MAXTSIZ` is 512 MiB and NetBSD's 8 GiB on amd64, each with `RLIMIT_DATA` beside it. Linux has no
text cap, and `RLIMIT_AS` and `RLIMIT_DATA` apply as the segments are mapped. nife follows
FreeBSD: a build ceiling the program never reads, and a budget the caller pays. [The
appendix](0336-nife-grows-with-the-hardware/prior-art.md#the-bound-rulings) has the paths.
nifeos/nife#4663 carries the work, with partsfoundry/static_elf#16 for the layout check.

## The initial ramdisk

Ruled 2026-12-09 (UTC), option R1 of fork 8's second decision. The rules in force:

- `moho_abi` keeps `INITIAL_RAMDISK_MAXIMUM_BYTES`, 256 MiB, published, and the window at
  `0x2000_0000` holds it.
- The archive writer refuses an archive larger than the bound when the archive is built, as
  OpenBSD's `rdsetroot` refuses a file system larger than the space its kernel holds.
- The kernel halts at boot when the loader reports a larger archive, with a message naming the
  archive's size and the bound.
- `supervision_contract`'s `IMAGES_SPAN_MAXIMUM`, how far the supervised programs' images may span
  from `0x3010_0000`, is unchanged.

A ramdisk does not grow with the machine, since programs past boot load from disk, so §336's rule
does not reach it. Option R2, in which the kernel places an oversized archive elsewhere and reports
its address through the startup page, stays open as a later addition if a distribution needs more.
Option R3, mapping whatever the loader gives, was not taken: an archive past the bound runs into
the windows at `0x3000_0000`, and the boot fails without naming the cause.

Every BSD bounds its memory root at build time. OpenBSD sizes it by `MINIROOTSIZE`, and
`rdsetroot` refuses a larger file system. NetBSD sizes it by `MEMORY_DISK_ROOT_SIZE`, and
`mdsetimage` refuses a larger image; with `MEMORY_DISK_DYNAMIC` the loader passes the size. FreeBSD
sizes an embedded root by `MD_ROOT_SIZE`, and a preloaded one by the loader alone. Linux bounds the
initramfs by memory only. [The appendix](0336-nife-grows-with-the-hardware/prior-art.md#the-bound-rulings)
has the paths. nifeos/nife#4667 carries the work.

## What is blocked until this is answered

Milestones 1233 to 1236 wait on 1232. No fork waits.
