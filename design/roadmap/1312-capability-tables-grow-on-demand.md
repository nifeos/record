---
status: NOT-STARTED
raised: 2026-12-09
promoted_from: capability-tables-grow-on-demand
milestone_dependencies: 778, 1233
decision_dependencies: 336
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1312. Capability tables grow on demand

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`. It builds [§336 (nife grows with the
hardware)](../../decisions/0336-nife-grows-with-the-hardware.md#the-capability-slot-bound)'s
capability-slot ruling, once milestone 778 (capability tables sized per process) has measured what
growth costs. Name: provisional.

Reuse: the `capability_table` crate and its proofs. FreeBSD's descriptor tables, which keep each
replaced table on a list until the process exits, are the model for keeping old tables readable.

## The work

1. `capability_table` gains a table type that doubles from 64 slots, with proofs to match, and stops
   at a kernel build ceiling of at most 65,535. The process's own budget pays for each doubling.
2. A reader that holds a table through `CURRENT_CAPABILITIES` keeps reading valid memory while the
   table grows.
3. `CAPABILITY_TABLE_SLOTS` leaves `moho_abi`.
4. The spawn call carries the fault endpoint, and slot 63 stops being the fault slot.
5. Three places that assume 64 slots stop doing so: the join bitmask word, the kernel-stack array
   and the child table in the thread page.

If milestone 778 finds growth too costly on the call path, the spawner fixes each table's size at
spawn instead, under the same ruling, and steps 1 and 2 shrink to that.

## What "done" looks like

A program on QEMU holds 10,000 capabilities, a child learns its fault endpoint from the spawn, and
the census of milestone 1233 (a contention census of every kernel lock) shows growth outside the call path's measured cost.

## Index row

Capability tables grow on demand, so a boot-time slot count no longer caps a process.
