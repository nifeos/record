---
status: PARTIAL
raised: 2026-12-10
milestone_dependencies: none
decision_dependencies: 336
machine_requirements: an x86_64 Linux host with KVM and at least 16 idle processors, for the confirming runs under a controlled load
specific_machine: none
needs_person: no
promoted_from: ipc-tables-becomes-a-queue-lock-whose-waiters-park
---
# 1249. IPC_TABLES becomes a queue lock whose waiters park

*(The number, title and slug are provisional. The branch that builds this block is
`milestone/1249-ipc-tables-becomes-a-queue-lock-whose-waiters-park` in nifeos/nife, with
`lane/1249-ipc-tables-becomes-a-queue-lock-whose-waiters-park` here.)*

Raised 2026-12-10 (UTC) by lane `lane/ipc-tables-lock-proposal`, from a measurement of
nifeos/nife#4584 on a loaded host. It settles which lock `IPC_TABLES` should be, as a guest and on
bare metal.

Reuse: `crates/ticket_lock` and its loom models, the system test
`a_waiter_for_the_tables_lock_is_overtaken_at_most_once_per_core`, the `lock_wait` feature
(`kernel/src/lock_wait.rs`), and the interprocessor interrupt the kernel already sends to wake a
processor. Milestone 1236 (a queue lock for what stays shared) names MCS and CLH and leaves the
choice to measurement; this proposal builds that lock first on `IPC_TABLES`, and 1236 reuses it.

Name: provisional. The crate is `queue_lock` and its lock `QueueLock`, with the `Parking` trait
for the halt and the wake and `SpinOnly` for a caller that never parks. The kernel's wrapper is
`InterruptSafeQueueLock`, built by `new_queued`, and each architecture's half is
`arch::lock_parking`. `queue_lock` is the literature's name for the family MCS belongs to;
considered `mcs_lock`, which is initials, and `parking_queue_lock`, longer for no gain.

## What is built

nifeos/nife#4727 builds the five steps of "How" below, with five loom models and two Kani
harnesses. #4584's bound and wait test are unchanged.

- The lock is MCS in Linux's qspinlock word, without the pending bit. The word holds a held bit
  and the tail, the slot of the last waiter in line plus one. The uncontended take is one
  compare-and-swap that succeeds only on a zero word, so only when nobody holds the lock and nobody
  is in line. A taker that finds any waiter queues behind it, so no path lets a newcomer pass a
  waiter, and #4584's bound holds exactly. The uncontended release is one compare-and-swap of the
  held word back to zero.
- The first build was CLH, with a swap to take and a store to release. Its take read the slot's
  node on every entry, and #4727's icount tripwire measured the IPC rows on aarch64 20 to 47% over
  the ticket lock. The word-zero fast path touches no node.
- Linux's pending bit lets one taker spin on the word ahead of the queue. It is left out because
  that taker can enter ahead of a waiter already in line.

- The spin bound is 1 << 15 steps, Linux's `SPIN_THRESHOLD` (`arch/x86/include/asm/spinlock.h`),
  not a figure measured from `lock_wait` as step 4 asks.
- aarch64 halts with `WFI` (Arm DDI 0487 M.d, D1.7.2.1) only when its GIC CPU interface is up and
  it serves no interrupt, since a reschedule SGI at the running priority is not signaled (IHI
  0069H.b, 4.8.5; IHI 0048B, 3.3.1). The releaser sends that SGI.
- riscv64 halts with `WFI` only when `sie.SSIE` is set, since `WFI` honors `sie` whatever
  `sstatus.SIE` holds (Privileged Architecture 20250508, 3.3.3). The releaser sends the SBI IPI
  (SBI v3.0, 7.1).
- x86_64 halts only under KVM with `KVM_FEATURE_PV_UNHALT`, kicked with `KVM_HC_KICK_CPU` (Linux
  `Documentation/virt/kvm/x86/cpuid.rst`; `hypercalls.rst`, section 5). Elsewhere it spins: `HLT`
  with interrupts masked waits for an NMI, SMI, INIT or reset (Intel SDM Vol. 2A, "HLT").

## What the measurement found

nifeos/nife#4584 moved `IPC_TABLES`, the lock that every processor's `schedule` and every IPC
takes, from a test-and-set lock to a ticket lock. A ticket lock serves waiters in arrival order,
so each other processor overtakes a waiter at most once. The reason for the change must
survive any replacement. Under the test-and-set lock, one processor's `schedule` waited 170 ms with
interrupts masked on the fuzz host. On a loaded host one waiter lost 2,996 times in a row.

After the merge, a lane measured riscv64 under QEMU on a host running at a load of about 100 on 80
processors. The test `seeded_system_calls_agree_with_the_shadow_model`
(`system_tests/src/user/system_call_fuzzer_tests.rs`) drives actor threads through doorbell
rendezvous. Every step is a cross-processor IPC, so every step takes `IPC_TABLES` several times.
It takes about 2 s a repeat on a quiet host and up to 86 s under that load. Runs interleaved
against a build with the test-and-set lock put back:

| order | lock | slowest run | 90th percentile |
|---|---|---|---|
| ticket runs first | ticket | 79.5 s | 18 s |
| ticket runs first | test-and-set | 9.5 s | 7.6 s |
| roles swapped | ticket | 21 s | 11.8 s |
| roles swapped | test-and-set | 7.4 s | 6.4 s |

The medians were similar. A preempted lock holder slows both locks alike, so the difference between
the two builds is the cost of order itself. That cost has a name: lock-waiter preemption. A ticket
lock hands the lock to the next ticket and to nobody else. When the host has descheduled the
virtual processor holding that ticket, every later waiter spins until the host runs it again. A
test-and-set lock lets any running waiter in.

§336 (nife grows with the hardware) already measured the same effect from user space, on an
80-processor, two-node guest. A ticket lock lost 60% of its throughput from 2 threads to 32, and an
MCS lock held level. With every virtual processor busy on a loaded host, both fell by two orders of
magnitude ([§336's measurements](../decisions/0336-nife-grows-with-the-hardware/measurements.md)).
An MCS lock fixes the cache traffic and does nothing for the preempted waiter.

## The two machines that judge the choice

The reference machine is a two-socket server with 96 hardware threads, booted bare and as a KVM
guest ([journey 10](../journeys/10-nife-grows-with-the-hardware.md)).

- Bare metal. The kernel holds and waits for `IPC_TABLES` with interrupts masked, so nothing
  preempts a holder or a waiter. Waiter preemption does not exist here. The cost of a ticket lock
  is that each release writes the one line that every waiter rereads. At 96 waiters each handoff
  crosses a socket to all of them.
- As a guest. The host can stop any virtual processor at any instruction, masked or not. Holder
  preemption costs every lock design the same. Waiter preemption costs only a lock that hands off
  in order: a ticket lock, an MCS lock or a CLH lock.

A test timeout is not the fix: the stall that stretches a test in CI stretches a cloud guest's
IPC under a busy neighbor. §336's guest target forbids a collapse of the job mix on a loaded host.

## The options

Each option below takes the same example. Four virtual processors, 0 to 3. Processor 0 holds
`IPC_TABLES` for 2 µs. Processors 1, 2 and 3 arrive in that order. The host then deschedules
processor 2 for one host time slice, a few milliseconds (an assumed figure, typical of a Linux host
scheduler).

### A. Keep the ticket lock

Processor 1 takes the lock and hands it to ticket 2. Processor 2 is not running, so processor 3
spins for the rest of processor 2's time slice, and processors 0 and 1 join it at their next
`schedule`. Their spinning keeps the host's processors busy, which delays processor 2 further.

This keeps the bound and the cost #4584 measured: about 4% of icount on aarch64, under 1% on
riscv64, none on x86_64. It fails §336's guest target, and the user-space run says it fails the
bare-metal target past a few dozen waiters.

### B1. A queue lock (MCS or CLH) that only spins

Each waiter spins on its own line. In MCS each waiter spins on its own node, and the releaser
writes its successor's node. In CLH each waiter spins on its predecessor's node, and the releaser
writes its own. seL4's kernel lock is CLH. Linux's qspinlock packs MCS into one word.

In the example, processor 1 hands to processor 2's node, and processor 3 spins on its own line
behind it for the same time slice. The bare-metal cache traffic goes away, and the guest stall
stays. §336's run measured exactly this: MCS held level from 2 to 32 threads and collapsed with
the host loaded.

### B2. The same queue lock, whose waiters park

A waiter spins for a bounded number of iterations, then marks its node parked and halts its
processor until an interrupt. The releaser hands the lock in order as before. If it finds the
successor parked, it sends that processor the wake-up interrupt.

In the example, processor 3 spins for a few tens of microseconds, then halts. Halting is a
hypervisor-visible event on every architecture nife runs: KVM blocks a virtual processor that
waits for an interrupt, and QEMU's TCG sleeps its thread. Processors 0 and 1 halt the same way when
they queue behind. The host then has their processors free to run processor 2. Processor 2 takes
the lock, releases it, sees processor 3 parked, and interrupts it. The order stays 1, 2, 3.

On bare metal a hold lasts microseconds, so a waiter almost never reaches the bound, and the lock
behaves as B1. Parking leaves the order alone on both machines, so the fairness bound of #4584
holds exactly, and its system test needs no change.

Each architecture's halt, and where the manuals were checked, is under "What is built". x86_64
parks only where KVM offers `KVM_FEATURE_PV_UNHALT`, as Linux's KVM guest does (`kvm_wait`,
`kvm_kick_cpu` in `arch/x86/kernel/kvm.c`).

Not built: a waiter could park at once when KVM's or SBI's steal-time page says its predecessor has
stopped, as Linux's `pv_wait_node` does.

### C. An adaptive mutex: spin while the owner runs, else sleep

FreeBSD's `__mtx_lock_sleep` spins while `TD_IS_RUNNING(owner)` and otherwise blocks on a
turnstile with `turnstile_wait`. NetBSD's `mutex_vector_enter` does the same with `mutex_oncpu`.

In the example, processor 3 would check whether the owner runs, and sleep if not. Sleeping means
calling `schedule`, and `schedule` takes `IPC_TABLES`. A waiter cannot sleep on the lock its own
sleep needs. FreeBSD reaches the same rule: thread locks and turnstile chain locks are spin
mutexes, and `thread_lock_validate` refuses a sleep mutex. Both BSDs test the guest's own view of
the owner, so neither sees a preempted virtual processor. Neither `kern_mutex.c` nor `subr_lock.c`
in FreeBSD reads `vm_guest`, and NetBSD's `mutex_oncpu` reads only `ci_curlwp`.

An adaptive mutex is not available for `IPC_TABLES`, and no nife kernel path sleeps while it holds
a lock.

### D. Split IPC_TABLES so contention falls

Milestone 1235 (more work off the global IPC lock) moves each path the census of milestone 1233
finds on `IPC_TABLES` for one object to that object's own lock. In the example, if processor 1
calls one rendezvous and processor 3 another, they no longer share a lock, so no queue forms.
Waiter preemption needs a queue at least two deep, so a split makes it rarer.

A split does not settle the lock. `schedule` touches the thread table twice per switch, and
creation, destruction and revocation sweeps span objects, so a shared lock remains. Milestone 1235
waits on a census that needs the 96-thread server and a person. The split is the right next step
for contention and does not answer the guest stall.

### Considered and refused

- Test-and-set with backoff, the lock before #4584, as FreeBSD's spin mutexes and NetBSD's
  `kernel_lock` work. Nothing bounds the wait, which is the defect #4584 fixed.
- A ticket lock with a parked waiter's kick, as Linux's paravirtual ticket locks of 2013 did
  (recalled, not read). Finding the next ticket's processor takes a scan of every processor, and
  A's bare-metal traffic stays.
- A queue that lets a long waiter take the lock out of order. Ouyang and Lange's preemptible
  ticket spinlocks (VEE 2013) and He, Scherer and Scott's time-published queue locks (2005) work
  without a hypervisor interface (both recalled, not read). Each trades the bound for a timeout,
  so a waiter can again lose without limit, and the bound is the reason for #4584.
- Linux's fallback. Without a paravirtual spin lock, `virt_spin_lock`
  (`arch/x86/include/asm/paravirt-spinlock.h`) turns qspinlock into test-and-set. nife keeps the
  bound even there: QEMU's TCG is such a guest, and the 170 ms wait came from one.

## Prior art, and where nife differs

FreeBSD first, because its locking is the most worked of the three BSDs: adaptive mutexes,
turnstiles and lock profiling. Every BSD file read carries a BSD or ISC license.

- FreeBSD. Giant was a sleep mutex (recalled). The scheduler's locks are spin mutexes without order, with
  exponential backoff, and `_mtx_lock_indefinite_check` panics after 60,000,000 spins. Adaptive
  mutexes spin while the owner runs and then block on a turnstile. `LOCK_PROFILING`
  (`kern/subr_lock.c`) records per lock site the longest hold and wait, their totals, and the
  contested acquisitions. nife differs three ways: `IPC_TABLES` is also the scheduler's lock, so it
  must spin; nife wants order; and no FreeBSD lock reacts to a stopped virtual processor.
- OpenBSD. Its kernel lock `__mp_lock` (`sys/kern/kern_lock.c`, ISC license) is the ticket lock
  #4584 followed, recursive per processor, with no backoff. Its mutex `mtx_enter` takes the lock
  by compare-and-swap, spins 40 times, then queues the waiter in a parking lot, where it spins
  on its own flag. OpenBSD has nife's waiter-preemption exposure today.
- NetBSD. `kernel_lock` is a test-and-test-and-set lock with backoff, and
  `kernel_lock_spinout` reports a holder after 10 seconds. Its adaptive mutex stops spinning when
  `mutex_oncpu` says the owner is off its processor or itself waits for `kernel_lock`.
- Linux, the cross-check. qspinlock is MCS in one word, and its release is a byte store. Rust's
  memory model forbids that mixed-size access, so nife cannot copy that shape. Its paravirtual
  half (`kernel/locking/qspinlock_paravirt.h`, GPL-2.0, read as a description only) halts a waiter
  after `SPIN_THRESHOLD` spins with `pv_wait`. The releaser wakes it with `pv_kick`, which on KVM is
  the `KVM_HC_KICK_CPU` hypercall. B2 is this design with nife's own interrupt in place of the
  hypercall where the architecture allows.
- 2008, the virtualization work. Friebel's measurement under Xen, as Fitzhardinge's paravirtual
  spinlock patches report it (LWN, July 2008, read): a kernbench run of under a minute took 45
  minutes, with over 99% of the time in ticket-lock contention. Fitzhardinge's Xen lock gave up a
  virtual processor that spun too long. The 79.5 s against 9.5 s above is that pathology at nife's
  scale. This lane did not read Friebel's own slides.

## Recommendation

B2: `IPC_TABLES` becomes a queue lock whose waiters spin for a bound and then park, woken in order
by the releaser's interrupt.

- It is the only option that meets both machines. On bare metal it is a queue lock, which
  §336's run shows holds level to 32 waiters. As a guest, a parked waiter gives its processor back
  to the host, which then has room to run the preempted waiter.
- It keeps #4584's bound exactly, since parking changes how a waiter waits and not when it enters.
  The existing system test is the check.
- The lock is MCS in qspinlock's word without the pending bit (see "What is built"). CLH was built
  first and cost icount on every uncontended take; the word-zero fast path does not.
- It is not about effort. A and B1 cost less to build, and D costs more. With all four at the same
  work, B2 is still the one that meets both machines.

## How

1. Write the lock as a `no_std` crate beside `ticket_lock`. The kernel supplies the halt and the
   wake, so the crate runs on the host and under loom.
2. Loom models: exclusion, arrival order, publication, and no lost wake-up. The waiter marks its
   node parked and rechecks the handoff before it halts, while the releaser hands off and then reads
   the mark. Both sides need a full fence, as in a Dekker pair, and a model with one fence removed
   must fail.
3. Kani proves the node's state encoding.
4. The kernel wraps it as `InterruptSafeMutualExclusionLock` wraps the ticket lock, and
   `IPC_TABLES` moves to it. The spin bound comes from `lock_wait`'s measured hold times: it sits
   above the longest bare-metal hold, so bare metal does not park.
5. x86_64 parks only when the hypervisor offers `KVM_FEATURE_PV_UNHALT`, and kicks with
   `KVM_HC_KICK_CPU` there.

## The measurement that confirms it, at low host load

Run later, on a host otherwise idle, with a load the runs supply on purpose.

- Builds: test-and-set (#4584's falsification patch), ticket (main), and B2.
- Guests: riscv64 and aarch64 under TCG at 4 processors, as in the finding, and x86_64 under KVM
  at 8 processors.
- Load: confine the guests and a set of busy host processes to one fixed set of host processors.
  Choose the count so that runnable threads per host processor are 0.5, 1.0 and 1.25.
- Per cell: 30 repeats of `seeded_system_calls_agree_with_the_shadow_model`, with the three builds
  interleaved round-robin. Record the median, the 90th percentile and the slowest run, and
  `lock_wait`'s spin time and contended count for `IPC_TABLES`. Those are the columns FreeBSD's
  lock profiling reports.
- Also per build: the wait test's longest wait and most overtakes, and `script/bench --check` on all
  three architectures.

The runs confirm B2 when all of these hold:

- At 1.0 and 1.25, its 90th percentile is within 1.25 times test-and-set's, and its slowest run is
  within 2 times.
- At 0.5, its median is within 5% of the ticket lock's.
- The wait test passes with the bound unchanged.
- Its icount rows sit within 1% of the ticket lock's on each architecture.

The runs refute B2 if its tail under load matches the ticket lock's. That would mean parking does not
return the host's processors fast enough, or that the tail is holder preemption after all. The
lane then reports the `lock_wait` figures and stops for a person.

The bare-metal half waits for the 96-thread server: milestone 1233 (a contention census of every
kernel lock) measures `IPC_TABLES` as whatever lock it is by then.

## What "done" looks like

`IPC_TABLES` is the queue lock with parking waiters on all three architectures. The loom models
and the Kani proof pass, and the confirming measurement above meets its four conditions, with its
tables in `notes/job-mix/`. `crates/ticket_lock`'s BUGS entry on a descheduled waiter moves to the
new lock's documentation, stated as handled where the hypervisor or the architecture lets a
waiter halt, and as open for x86_64 under TCG.

## Follow-on

- **Outstanding.** The confirming measurement above. Its window needs a host 1-minute load under 40,
  and `/proc/loadavg` read above 40 when nifeos/nife#4727 was opened.
- **Milestone 1233.** The spin bound against the measured bare-metal holds.
- **Recorded.** `crates/ticket_lock` leaves nife once the measurement is recorded; its BUGS say so,
  in `crates/ticket_lock/README.md`.
- **Recorded.** No gate halts an x86_64 waiter, since TCG never offers the feature; nife's
  `kernel/src/arch/x86_64/lock_parking.rs` says so in its BUGS.

## Index row

A ticket lock keeps the order and stalls every waiter behind one whose virtual processor the host
has stopped. A queue lock whose waiters park keeps the same order, and hands the host back the
processors it needs to end the stall.
