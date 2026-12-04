---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: 1219, 1220
decision_dependencies: 253
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1222. A broker hands sessions their memory

*(The number, title and slug are provisional, and so is every name this block introduces.)*

Reuse: the kernel's memory regions, with no kernel change. The broker is new, because no program in the
tree holds the pool.

Split from milestone 806 (concurrent login sessions), whose fork 4 holds the argument and the
ruling.

## What it builds

`memory_broker` holds the pool left after the boot's carve. It gives a session a small first
increment at login and larger ones when a split fails, honors a per-identity cap the owner
writes, and takes everything back on the owner's revoke. Its request and reply have a shape a
program could use as its client.

The carve has grown since fork 4 measured it. At `nifeos/nife@2bf2a38cab`, `JOB_REGION_PAGES` is 60,
`JOBS_BUDGET_PAGES` is 744 and `SHELL_BUDGET_PAGES` is 1,896. The lane measures the reserve again
before it sizes anything.

## Done when

Under QEMU on aarch64, riscv64 and x86_64:

1. With two clients, one takes increments until the broker refuses, holding more than half the pool.
   The broker then refuses the other by name, and it succeeds after the owner revokes the first.
2. The broker refuses a client with a cap file at its cap.
3. The lane measures and records the pages that interleaved growth strands; no gate holds them.
4. A `design/decisions/` section records the wire format.

## BUGS

- A running program's heap stays fixed at spawn. Growing it is separate work.

## Index row

A broker hands each login session memory in growing increments, up to a cap, and the owner can take
it back.
