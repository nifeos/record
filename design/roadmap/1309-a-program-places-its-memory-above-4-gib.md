---
status: NOT-STARTED
raised: 2026-12-09
promoted_from: a-program-places-its-memory-above-4-gib
milestone_dependencies: none
decision_dependencies: 336
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1309. A program places its memory above 4 GiB

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`. It builds [§336 (nife grows with the
hardware)](../../decisions/0336-nife-grows-with-the-hardware.md#the-address-space-bound)'s
address-space ruling, and [the kernel places thread pages](1318-the-kernel-places-thread-pages.md)
follows it, since those pages go in the kernel area this one opens. Name: provisional.

Reuse: `moho_abi`'s `layout` module, which already names each fixed window, and the existing
CONFIGURE reply that hands a program its thread page.

## The work

1. The heap leaves the fixed layout below 2 GiB, and its 256 MiB goes to the runtime windows beside
   it. Every other fixed window below 2 GiB stays where it is.
2. The kernel keeps the range from 2 GiB to 4 GiB for itself. `kernel/src/system_call/memory_region.rs`
   and `page_frame.rs` refuse a mapping a program asks for there.
3. Check whether MAP_INTO and the other map paths need the same refusal, and add it to each that does.
4. `moho_abi` gains the 128 GiB ceiling constant. The runtime hands each program a word holding its
   ceiling, at most that constant; the test build hands a lower one so a program that hard-codes
   the constant fails under test.
5. The heap moves above 4 GiB and grows until the spawner's budget for the job runs out.
6. The startup page reports the band above 4 GiB inside which the kernel and the spawner place
   what they place, and the runtime places nothing there ([§336's placement
   rule](../../decisions/0336-nife-grows-with-the-hardware.md#placement-above-4-gib)).
7. The thread-page area shrinks to its first slot, the current-processor page at `0x7FFF_F000`, and
   the main stack takes the rest of its old room, 16 MiB less 4 KiB.
8. The process's own memory region pays for the page tables its threads need, 8 KiB, and 12 KiB at
   1,024 threads.

## What "done" looks like

A program on QEMU allocates a heap of 8 GiB, the kernel refuses a mapping it asks for between 2 GiB
and 4 GiB, and a test program that reads the ceiling word sees the lowered test value.

## Index row

A program places its memory above 4 GiB, so a large machine's address space is not cut at the 32-bit line.
