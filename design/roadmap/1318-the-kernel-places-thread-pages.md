---
status: NOT-STARTED
raised: 2026-12-09
promoted_from: the-kernel-places-thread-pages
milestone_dependencies: none
decision_dependencies: 336
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1318. The kernel places thread pages

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`. It builds [§336 (nife grows with the
hardware)](../../decisions/0336-nife-grows-with-the-hardware.md#the-thread-bound)'s thread ruling,
after [a program places its memory above 4 GiB](1309-a-program-places-its-memory-above-4-gib.md) opens
the kernel area these pages go in. Name: provisional.

Reuse: CONFIGURE already returns a thread page's address, and FreeBSD's `EPROCLIM` refusal
(`sys/kern/kern_thr.c`) is the model for the new error.

## The work

1. The kernel chooses where each thread's page goes, inside the kernel area, and returns it from
   CONFIGURE. `moho_abi`'s layout stops naming the thread pages.
2. `current_cpu_contract` drops `THREAD_PAGE_SLOTS` and `thread_page_virtual_address`.
3. A kernel build setting bounds the threads in one process, 1,024 to start. A new thread takes the
   lowest free slot, and a word counts the threads that exist.
4. The kernel allocates a slot's memory when its thread starts, and not for empty slots.
5. A spawn past the bound fails with an error of its own, which std reports as such.
6. The system-wide table of 1,024 threads in `kernel/src/sched/ipc_tables.rs` either grows or holds
   a reserve, since one process can now fill it.

Milestone 1232 (nife boots every processor the firmware describes) names two faults on this path in its `BUGS`: the 17th spawn's documented error and
`take_thread_page`'s merged failure, which this work fixes as it passes.

## What "done" looks like

A program on QEMU starts 1,000 threads, the 1,025th spawn fails with its own error, and a second
program still starts threads while the first holds its thousand.

## Index row

The kernel places thread pages in the area a program opens above 4 GiB, so a process's threads scale past the fixed map.
