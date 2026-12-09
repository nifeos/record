---
status: NOT-STARTED
raised: 2026-12-09
milestone_dependencies: 1233
decision_dependencies: 336
machine_requirements: a two-socket x86_64 server with 96 or more hardware threads
specific_machine: none
needs_person: yes
---
# 1235. More work off the global IPC lock

*(The number, title and slug are provisional. The branch that wrote this block is
`lane/many-core-server`.)*

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`, as step 4 of
[journey 10 (nife grows with the hardware)](../journeys/10-nife-grows-with-the-hardware.md).

Reuse: milestone 761 (capability lookup off the global lock)'s pattern, a per-object lock under a
documented rank order, checked by the ranking check and modeled in loom where a protocol changes.
FreeBSD's SMPng took Giant off one subsystem at a time in the same way, and DragonFly's per-processor
token model is the alternative where an object belongs to one processor.

## Goal

Each path that milestone 1233 (a contention census of every kernel lock) finds taking
`IPC_TABLES` more than 1% of the time, for work that touches one object, takes that object's lock
instead. `IPC_TABLES` keeps the work that truly spans objects: creating and destroying them, and
anything that walks the table.

## How

The census names the paths. For each one, in the order of the wait it costs:

1. Say which object the path reads and writes, and whether any other processor can reach it at the
   same time.
2. If one object, give it a lock at a new rank under `IPC_TABLES`, and write the order at the rank.
3. If the object belongs to one processor, as a run queue does, the owner reaches it without a lock
   and others send it a message, as §11 (SMP: per-CPU run queues, message-based migration) already does for migration.
4. Rerun the census row for that path.

## What "done" looks like

The census rerun on the same server: no lock found held more than 1% of the time under the job mix
at 96 busy processors, `IPC_TABLES` included, and the null system call's rise from 1 to 96 within
§336 (nife grows with the hardware)'s target.

## Index row

Milestone 761 moved one lookup off the global lock and the wait it caused fell from 41% to 0.05%.
The census finds the next paths of that shape, and this milestone moves them.
