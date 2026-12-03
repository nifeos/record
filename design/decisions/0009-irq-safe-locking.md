---
status: DECIDED
raised: 2026-07-13
decided: 2026-07-13
ratified_by: calef
---

# 9. Locking: IrqSafeMutex, plus a discipline

Settled before milestone 5 (the GIC and the timer: the kernel is preemptible) brings interrupts.

The problem. A plain spinlock in a kernel that takes interrupts is a guaranteed hang.
On one core: kernel code takes the lock, a timer interrupt fires, the handler tries to
take the same lock, and spins forever waiting for code that cannot run until the handler
returns. Not a race. Not "under load." A deterministic deadlock the moment the timing
lines up. SMP makes it worse; single-core does not save us.

The decision: A + B.

A. Every kernel lock is an `IrqSafeMutex` (`kernel/src/sync.rs`). It masks IRQs on
acquire and restores the previous state on release. OpenBSD's
`mtx_enter` does the same for a mutex with an interrupt level: it raises the level, takes the lock,
and `mtx_leave` restores the level it found (`sys/kern/kern_lock.c` 1.87).

**B. Interrupt handlers do not allocate.** They acknowledge, record what happened, and
defer the real work to normal context. This keeps the interrupts-off window short, which is
what makes A's cost acceptable.

## Rejected: per-CPU reserve pools

Considered, and it turned out to be an answer to a different question. Per-CPU page
caches (Linux's PCP lists) exist for *scalability* and *cache locality*, not interrupt
safety: Linux still wraps them in `local_irq_save`. They do not solve this deadlock. They
belong to the SMP conversation (§6), where the problem is lock *contention*, not deadlock.

We also confirmed A+B is genuinely sufficient rather than a compromise. The only handler
that ever needs to allocate is the page fault handler, and:

> **Kernel memory is never demand-paged.** Kernel pages are mapped eagerly. A page fault
> taken from EL1 is a bug and is fatal (which is already true).

So every allocating fault comes from EL0, whose context held no kernel locks, because it
cannot. Nothing is left that needs a reserve pool.

## The rules

| Rule | Why |
|---|---|
| All kernel locks are `IrqSafeMutex` | A bare spinlock is a deadlock waiting for a schedule |
| **Acquire: mask IRQs, *then* take the lock** | The other order leaves a window holding the lock with IRQs live |
| **Release: drop the lock, *then* restore IRQs** | The other order leaves the same window, from the other side |
| **Restore, never blindly enable** | A lock taken inside a handler must not unmask IRQs on release |
| Keep critical sections short | Interrupts are off for the whole of it |
| The kernel has no general heap; the only allocation under a lock is claiming a page frame, from kmem, by retyping one from a memory region, or from the frame allocator, and only where the rank order allows it | Nested acquisition, and it makes the window long |
| Never `wfi`/`wfe` or block while holding a lock | Interrupts are off. You will not wake up. |
| Two locks? Define a global order, always take them in it | Otherwise AB-BA deadlock, which is a *real* race and far nastier |
| Interrupt handlers record and defer; they do not do work | Keeps the IRQ-off window short |
| **The panic/fault path breaks the console lock** | Faulting mid-`println!` would otherwise deadlock in the handler and lose the one message that mattered |

The allocation rule is a maintainer correction of 2026-12-02 (UTC), provisional: it said "never
allocate while holding a lock". The kernel has no general heap to allocate from, and some page
claims run under a lock, each a nesting the rank order permits. A kernel spawn claims its stack and
TCB pages from `KMEM` (59) under `IPC_TABLES` (60). A rendezvous retypes its page from a region,
taking `MEMORY_REGION` (58), under `IPC_TABLES`. The mapping log and a space's page tables retype
pages from a region under `MAPPINGS` (59). Kernel page-table nodes and IOMMU tables claim frames
from `PAGE_FRAMES` (30) under `KERNEL_MMU` (45) and `IOMMU` (54).

The last one is `console::force_unlock()`, called at the top of the panic handler and the
fatal exception path. OpenBSD reaches the same end in
`mtx_enter`, which returns without taking the lock once `panicstr` or `db_active` is nonzero.

## The ordering rule is now enforced, not merely written down

We wrote "define a global order and always take them in it" and then relied on remembering.
Now every lock carries a rank, and `IrqSafeMutex::lock` asserts:

> You may only acquire a lock strictly LOWER than everything you currently hold.

If every acquisition strictly decreases, a cycle is unrepresentable. Not unlikely.
Impossible. It destroys the circular-wait Coffman condition outright (notes/deadlock.md),
which is *prevention*, not detection: OpenBSD's WITNESS (`sys/kern/subr_witness.c`, from FreeBSD)
records the orders it meets at runtime and reports a reversal; this costs three instructions and
cannot be wrong.

```
  61  ADDRESS_SPACES          the address-space registry
  60  IPC_TABLES              threads, rendezvous, the scheduler's tables
  59  INBOX, KMEM, MAPPINGS   a core's inbox, the kernel's page pool, the mapping log
  58  MEMORY_REGION           the region table
       ...
  45  KERNEL_MMU              the kernel's page tables
  30  PAGE_FRAMES, RAM        the physical memory map
       ...
  10  CONSOLE                 the leaf: everyone may take it, it takes nothing
```

The full table, every rank with the reason it sits there, is in notes/locking.md; the ranks
themselves are `rank` in the kernel's `sync.rs`.

Two locks at the same rank may never nest (`R < R` is false), which is exactly right:
equal rank means we declared no order between them, so nesting would be picking one at random.

The nestings this permits are the ones that actually happen:

- IPC_TABLES (60) → KMEM (59): a kernel spawn claims its stack and TCB pages from the pool.
- KMEM (59) → MEMORY_REGION (58): the pool creates its region, once.
- anything → CONSOLE (10): a panic prints while holding a lock. Which is *why* the console
  must be the leaf.

The panic path calls `sync::force_reset_ranks()` alongside `console::force_unlock()`. Panicking
while holding the console lock would otherwise trip the ranking assertion *inside the panic
handler* and lose the original message to a recursive panic. **The bookkeeping is a debugging
aid; it must never be the thing that stops us saying what went wrong.**
