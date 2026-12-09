---
status: NOT-STARTED
raised: 2026-12-09
milestone_dependencies: 1233, 1235
decision_dependencies: 336
machine_requirements: a two-socket x86_64 server with 96 or more hardware threads
specific_machine: none
needs_person: yes
---
# 1236. A queue lock for what stays shared

*(The number, title and slug are provisional. The branch that wrote this block is
`lane/many-core-server`.)*

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`, as step 5 of
[journey 10 (nife grows with the hardware)](../journeys/10-nife-grows-with-the-hardware.md).

Reuse: `crates/ticket_lock`, which nifeos/nife#4584 brings, is the lock this replaces where the
census shows it costs. Which queue lock is open to the lane: Mellor-Crummey and Scott's MCS lock
(1991), which Linux's qspinlock packs into one word, or the CLH lock seL4's big lock uses. The
lane chooses by measurement and says why. The lane takes a published crate if one meets §46 (thin primitives or whole
subsystems)'s bar for a `no_std` kernel lock with interrupt masking; the lane searches crates.io
first and names what it found.

## Goal

Every kernel lock that milestone 1235 (more work off the global IPC lock) leaves shared, and that
the census still finds contended, is a queue lock. Each waiter spins on its own cache line, and the
lock passes in arrival order.

## Why a queue lock

A ticket lock is fair, but every waiter rereads the one line that each release writes, so a
release costs a cache-line transfer to every waiter. On an 80-processor, two-node guest, a ticket
lock lost 60% of its throughput from 2 waiters to 32 and an MCS lock held level
(the measurements of [§336 (nife grows with the hardware)](../decisions/0336-nife-grows-with-the-hardware/measurements.md)). The
same runs showed both collapse when the host preempts a waiting processor. So the lock also
stops a waiter from spinning behind a holder the hypervisor has descheduled, as FreeBSD's adaptive
mutex does by checking whether the owner is running.

## What "done" looks like

1. A census rerun at 96 busy processors shows each converted lock's wait per acquisition no worse
   than the ticket lock's at 2 processors, plus the cost of one cache-line transfer across sockets.
2. Loom models the lock's handoff, and Kani proves its queue word's encoding.
3. A KVM guest run with the host loaded shows no collapse of the job mix.

## Index row

A lock nobody can split still has to scale with the processors that want it. A queue lock costs
one transfer per handoff however many processors wait.
