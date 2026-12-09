---
status: PROPOSED
raised: 2026-12-09
---
# 10. nife grows with the hardware

*The number, the slug and every milestone number here are provisional.*

A person installs nife on a two-socket server with 96 hardware threads, on bare metal or as a KVM
guest. Every processor comes online. A null system call costs about what it costs on one
processor, and independent pairs of programs exchanging messages add throughput with each
processor added. Memory the kernel takes for one processor comes from that processor's socket.
When the same person moves to a machine with twice the sockets, twice the memory and twice the
drives, nife uses all of it without a new interface, because no bound in a published interface
stood in the way.

[§336 (nife grows with the hardware)](../decisions/0336-nife-grows-with-the-hardware.md) states the
destination and its targets. The 96-thread server is the first machine measured against them, not
the largest machine nife is for.

## Why the order is this one

Nobody can measure anything on 96 processors until nife runs on them, so the bound comes first. The
census comes before any change to a lock, because milestone 761 (capability lookup off the global
lock) showed that the lock costing the most was one nobody suspected until the count named it. Memory
nodes come before the lock work, because a lock whose line lives on the far socket costs more for
reasons a lock change cannot fix. Taking work off the global lock comes before a better lock,
because a lock nobody contends needs no queue. The multikernel stays last and optional: it is the
answer if the shared-memory kernel cannot meet the targets after the first five steps.

| step | milestone | decision | what this step needs |
|---|---|---|---|
| 1 | 1232 | 336 | every processor the firmware describes comes online: the processor bound ruled, the online set and statistics page widened, x2APIC entries read, stacks allocated at start |
| 2 | 1233 | 336 | the contention census of every kernel lock, `IPC_TABLES` included as a ticket lock, at 1 to 96 processors, bare and as a guest |
| 3 | 1234 | 336 | per-processor data, and frames from the nearest memory node: the SRAT and SLIT read, a free list per node |
| 4 | 1235 | 336 | each path the census finds on `IPC_TABLES` for one object takes that object's lock, in milestone 761's style |
| 5 | 1236 | 336 | a queue lock for what stays shared, which also tolerates a descheduled holder in a guest |
| 6 | 17 | | the multikernel scheduler, if the targets are still missed: a kernel per socket, sharing by message |

Step 2 waits on step 1. Steps 3 and 4 wait on step 2 and do not wait on each other. Step 5 waits
on step 4, since the locks it converts are the ones step 4 could not split. Step 6 is optional, and
only a census after step 5 that still misses a target opens it.

The other bounds §336's audit found published, such as 16 threads in a process and 2 GiB of address
space, are forks of their own. §336 lists them in the order the project brought them, and every
one is ruled. What each ruling produced:

| fork | ruling in §336 | carried by |
|---|---|---|
| 1 | [the processor bound](../decisions/0336-nife-grows-with-the-hardware.md#the-processor-bound) | milestone 1232 (nife boots every processor the firmware describes), step 1 above |
| 2 | [the thread bound](../decisions/0336-nife-grows-with-the-hardware.md#the-thread-bound) | [the kernel places thread pages](../roadmap/proposals/the-kernel-places-thread-pages.md), after fork 3's |
| 3 | [the address-space bound](../decisions/0336-nife-grows-with-the-hardware.md#the-address-space-bound) | [a program places its memory above 4 GiB](../roadmap/proposals/a-program-places-its-memory-above-4-gib.md) |
| 4 | [the capability-slot bound](../decisions/0336-nife-grows-with-the-hardware.md#the-capability-slot-bound) | milestone 778 (capability tables sized per process) measures growth first, then [capability tables grow on demand](../roadmap/proposals/capability-tables-grow-on-demand.md) |
| 5 | [the client bound](../decisions/0336-nife-grows-with-the-hardware.md#the-client-bound) | [a window for each client of a server](../roadmap/proposals/a-window-for-each-client-of-a-server.md), after nifeos/nife#4599 |
| 6 | [the one-page lists](../decisions/0336-nife-grows-with-the-hardware.md#the-one-page-lists) | three proposals in order: [the roster](../roadmap/proposals/the-block-roster-is-a-run-of-frames.md), [boot information version 2](../roadmap/proposals/boot-information-version-2-is-a-run-of-frames.md), [program arguments](../roadmap/proposals/program-arguments-are-a-run-of-frames.md) |
| 7 | [the file handle](../decisions/0336-nife-grows-with-the-hardware.md#the-file-handle) | nifeos/moho_abi#54, then nifeos/nife#4657 after nifeos/nife#4563; interface 15 version 4.0 |
| 8, image | [the spawnable image](../decisions/0336-nife-grows-with-the-hardware.md#the-spawnable-image) | nifeos/nife#4663, with partsfoundry/static_elf#16 |
| 8, ramdisk | [the initial ramdisk](../decisions/0336-nife-grows-with-the-hardware.md#the-initial-ramdisk) | nifeos/nife#4667 |

## What "done" looks like

On a two-socket x86_64 server with 96 hardware threads, booted bare and again as a KVM guest with
96 virtual processors:

1. All 96 processors come online.
2. The null system call's cost per job rises no more than 10% from 1 busy processor to 96.
3. 48 independent IPC pairs reach at least 0.75 of 48 times one pair's throughput.
4. The census finds no kernel lock held in more than 1% of its acquisitions under the job mix.
5. At least 95% of the frames the kernel takes for one processor's use come from that processor's
   node, counted against the memory nodes the machine describes, the guest's own included.
6. An IPC round trip between sockets costs no more than one within a socket plus two cache-line
   transfers across sockets.
7. As a guest, each number is within 10% of bare metal, and a loaded host causes no collapse.

The same seven are rerun on each larger machine the project reaches, and a miss there reopens this
journey.
