---
status: NOT-STARTED
raised: 2026-12-09
milestone_dependencies: 1232
decision_dependencies: 336
machine_requirements: a two-socket x86_64 server with 96 or more hardware threads, booted bare and as a KVM guest
specific_machine: none
needs_person: yes
---
# 1233. A contention census of every kernel lock

*(The number, title and slug are provisional. The branch that wrote this block is
`lane/many-core-server`.)*

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`, as step 2 of
[journey 10 (nife grows with the hardware)](../journeys/10-nife-grows-with-the-hardware.md). It
measures §336 (nife grows with the hardware)'s targets for the first time.

Reuse: the `lock_wait` feature (`kernel/src/lock_wait.rs`), the job mix (`script/job-mix`) and its
method ([`notes/job-mix/null-system-call-under-load.md`](../../notes/job-mix/null-system-call-under-load.md)),
and `smp_throughput`. FreeBSD's `LOCK_PROFILING` and `lockstat` count the same things per lock,
and the census reports the same columns: acquisitions, the share that found the lock held, and
the wait.

## Goal

For every kernel lock rank, at 1, 2, 4, 8, 16, 24, 48 and 96 busy processors: how often an
acquisition found the lock held, and how long it waited. The census measures `IPC_TABLES` as it
stands after nifeos/nife#4584, which makes it a ticket lock. The same runs report §336's other
targets: the null system call's rise per job, and the throughput of independent IPC pairs.

## How

- Each run boots on bare metal, and again as a KVM guest with the same processor count, and each
  target is measured in both. A guest is not evidence of what crossing a memory node costs the
  hardware ([§336's measurements](../decisions/0336-nife-grows-with-the-hardware/measurements.md)),
  so a guest's node and socket figures count against §336's guest target, within 10% of bare
  metal, and never stand in for the bare-metal ones. A guest counts its frames against the memory
  nodes its own firmware tables describe.
- Each run records placement: which processors were busy, and on which socket each was.
- The run sheet exists before the first boot, as for the radon runs of 2026-10-05.
- A lock found held more than 1% of the time is a finding, and the census names the call path
  that took it.

## What "done" looks like

A table per lock rank and processor count in `notes/job-mix/`, and a verdict against each §336
target: met, missed by how much, or not measurable and why. The locks that miss the target become
the work list of milestones 1235 (more work off `IPC_TABLES`) and 1236 (a queue lock for what
stays shared).

## Index row

Milestone 761 (capability lookup off the global lock) found that one lock, held for a lookup that needed no sharing, set the null system
call's cost at four processors. At 96 the same shape costs far more, and the census finds every
lock with that shape before anyone changes one.
