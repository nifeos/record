# Region reaping: what destroying a region does to the objects in it

*Name: provisional, minted 2026-10-23 (UTC) by comments/929-kernel-sched-objects.*

`sched::reclaim_region` is how a region's owner gets its memory back (§16 (object revocation)). It
tears down every kernel object retyped from the region, unpins it and returns the pages. The code is
`kernel/src/sched/region_reaping.rs`. The supervisor's way in, `rendezvous::REAP` (§32 (a supervisor
may collect a corpse without being able to build one)), and the survey beside it are built on the
same pass. The stale-reply hazard the pass is shaped around is argued in
[notes/blocked-thread-teardown.md](blocked-thread-teardown.md), and the `on_cpu` refusal's evidence
is in
[notes/stack/kernel-stack-freed-under-its-owner.md](stack/kernel-stack-freed-under-its-owner.md).

## The order of a reclaim

1. A region carved into children refuses before any teardown, so that refusal leaves the region
   exactly as it was. The children own part of its run and free those pages themselves. Otherwise
   the same `REGIONS` hold marks the region closing (`memory_region::close_childless`,
   [§321 (reclaiming a whole region subtree)](../design/decisions/0321-reclaiming-a-whole-region-subtree.md)).
   From then on no object creation and no split lands in it or below it, so a holder of its
   capability on another core cannot retype an object behind the sweep. The mark is never cleared:
   a reclaim refused later leaves the region closed, and a retry is safe.
2. `reap_region_objects` runs under `IPC_TABLES`. It is the caller-driven half of revocation and
   must run outside any teardown `Drop`.
3. `user::reap_address_spaces_in_region` takes the registry's lock, which takes `IPC_TABLES` beneath
   it to ask about bound threads. The registry owns bound spaces (§249 (a running address space
   stays nameable)), so this step also collects the space of every thread step 2 removed, and a
   corpse's space whose root is in the region. A space whose thread can still run was refused in
   step 2.
4. `memory_region::unpin` and `memory_region::destroy`, called holding none of `IPC_TABLES`,
   `MAPPINGS` or `REGIONS`. `unpin` takes only `REGIONS`. `destroy` takes `IPC_TABLES` for its
   revoke (`revoke::revoke_region`), so it runs after steps 2 and 3 release theirs. The reaper
   (`reap_corpse`) likewise drops a space after releasing `IPC_TABLES`. `destroy` answers whether
   the table let it free the region, and a refusal (a run in flight) makes the reclaim answer
   `Err`, so `Ok` means the pages went back.

Generational names make every capability to a dead object stale on its next use, so there is no
capability tree to walk and no copies to hunt (seL4 walks its CDT instead).

## Reclaiming a whole subtree

`sched::reclaim_subtree` takes a region and every region split from it. §321 makes it
`MemoryRegion::DESTROY_SUBTREE`, which needs `WRITE` and answers any refusal with `WrongState`;
programs call it through `user_mode_runtime::destroy_memory_region_subtree`. The system initializer
ends a `graphical_terminal` session this way ([its builders](system-initializer/children.md)),
because the session's `terminal_supervisor` splits the session region. A child's run lies inside its parent's, so the subtree is one span
of pages, and one pass reclaims it.

1. `memory_region::close` marks the root closing whether or not it has children. The mark covers
   every region below it, since `RegionTable::charge` walks the ancestors.
2. `reap_region_objects` and `user::reap_address_spaces_in_region` run over the root's whole span,
   so they take the objects of every descendant too.
3. `memory_region::remove_deepest_descendant` removes one region below the root per `REGIONS` hold,
   deepest first, so every parent link stays whole until its last child is gone. It refuses while a
   run is in flight below the root, or while another caller's claim of a descendant has not yet
   returned that descendant's pages.
4. `unpin` and `destroy` on the root, as in a reclaim of one region. The root's claim gives back
   every count the descendants held, in one walk of its ancestors.

The pages go back once, to the allocator for a root and to its parent for a split region. A refusal
leaves the subtree closed with its objects gone, so calling again is safe.

## The phases of `reap_region_objects`

An object lies in the region when its backing page does: a TCB sits at the start of its page, so the
thread pointer translated back to a physical address is the whole test.

A supervised reap adds a check before the first phase, under the same hold of `IPC_TABLES`
(below, "The supervised reap"). A pass that gets past it reaches no refusal in the phases.

1. **Rendezvous.** Every rendezvous in the region is removed, refusal or not. Removing one drains
   its wait queues, marks each waiter's IPC aborted and wakes it. A resident parked in `RECEIVE` on
   the region's own rendezvous becomes schedulable, so the kill the refuse phase arms can land on
   it. `strand_callers_awaiting` then frees the callers the drain cannot reach: a `CALL` whose
   request was taken has left the sender queue, and only its `wait_on` records that it awaits a
   reply here. A `Dead` corpse on the sender queue is not woken: its unread report goes with the
   rendezvous, and it then waits on nothing.
2. **Notifications, timers, processes.** Notifications get the same sweep, for the same reason. An
   armed timer has no waiter to abort and simply never fires. The pass ends each process in the
   region, finishes each blocked member that is off its core, and detaches its embryo members.
3. **Finish.** Every resident whose verdict is `FinishInPlace` is ended where it is blocked (below).
4. **Refuse.** Any resident still able to run is armed and the pass refuses. Any resident still on
   its own kernel stack refuses the pass without arming. A member of one of the region's processes
   whose page is elsewhere refuses the pass too, unless it is a corpse that no core stands on and
   no reaper holds. Every refusal a pass can reach comes before the first removal of a thread, so a
   refused `REAP` keeps its corpse, and the corpse's unread message unless the rendezvous was in the region.
5. **Corpses elsewhere.** With nothing left to refuse the pass, each corpse elsewhere leaves the
   region's process it belonged to, keeps any unread report, and waits for its own region's reclaim.
   If it held the region instead, two regions could each wait on a corpse in the other.
6. **Removal.** Every thread in the region is `Embryo`, `Finished` or `Dead`, and each is removed.
   A supervised corpse whose death message nobody received is still parked on its supervisor's
   rendezvous, outside the region, so it is unlinked first. Freed while linked, it would leave a
   pointer the supervisor's next `RECEIVE` follows into a recycled page.
   `strand_callers_left_by` frees the callers named by reply capabilities the thread collected,
   unless another member of its process may still answer them. `depart` and the kill conversion in
   `schedule` do the same for threads that ran. The pass then forgets
   each process in the region, which now has no member.

### One at a time, by rescan

Each phase that removes finds one victim, removes it and rescans, rather than collecting the victims
into an array first. `remove` mutates the table, so a collect-then-remove shape needs a scratch
array of `MAXIMUM_RENDEZVOUS` or `MAXIMUM_THREADS` names, and this is one of the deepest frames in
the kernel. A `[u64; 512]` is 4 KiB of a 24 KiB kernel thread stack
([notes/stack-high-water.md](stack-high-water.md) has the frame's measured size). Rescanning costs
O(live objects) per removal, on a teardown path that removes a handful. Each pass changes the victim
so it no longer matches, so each loop terminates.

The rendezvous drain wakes inside its callback for the same reason. That is safe because
`Rendezvous::drain_waiters` pops an entry before calling back, so the thread's one intrusive link is
free for `wake` to push it onto a run queue. And `rendezvous_of` returns a `'static` reference,
which does not hold the `sched` borrow the callback needs.

## The verdict on one resident

`region_reap_verdict(state, standing)` decides, and it is a function so it can be tested without
staging a race. `state` says whether a thread can run again. `standing` says whether a core is
standing on its kernel stack, and freeing a `Thread` unmaps that stack. They are different
questions.

| state | standing | verdict | what the pass does |
|---|---|---|---|
| `Ready`, `Running` | either | `RefuseAndArm` | marks it `killed` and refuses; the scheduler converts it to a corpse at its next preemption |
| `Blocked` | no | `FinishInPlace` | ends it in the finish phase |
| `Blocked`, `Dead`, `Finished`, `Embryo` | yes | `RefuseStanding` | refuses and arms nothing |
| `Embryo`, `Finished`, `Dead` | no | `Reap` | removes it |

`standing` is `handshake.on_cpu` or'd with `Thread::being_reaped`. `on_cpu` is cleared by the core's
successor in `finish_switch`. `depart` marks a supervised thread `Dead`, delivers its death message,
releases `IPC_TABLES` and only then switches away, so a supervisor on another core can ask for a
reap inside that window. `being_reaped` marks a thread whose stack and space the reaper is freeing
outside `IPC_TABLES`; reaping it now would let its owner reuse memory the dying thread has not given
back. Both conditions clear by themselves, so the refusal arms nothing and the owner's retry
succeeds.

A `Blocked` thread is not armed because the arm cannot reach it. `schedule()` spends a kill only for
a thread whose state is `Running`, and a thread blocked on a rendezvous nobody will serve never
becomes `Running` again. The finish phase is calef's proposal A, ruled 2026-09-03, of milestone 133
(ending a permanently blocked thread). The holder of the untyped capability could already end every
runnable thread in the region, and now it can also finish a blocked one. Nothing is added to the
system call surface.

A `Dead` corpse never runs again, so it is reapable exactly like an `Embryo` or a `Finished` thread;
that is what §26 (the fault endpoint) means by reaped with §16 revocation.

The refuse phase meets a `FinishInPlace` verdict only if the finish phase missed one. It refuses
conservatively there rather than panicking, because a teardown-path panic costs more than one more
retry by an owner that already has a retry loop.

## Ending a blocked resident

`finish_blocked_resident` unlinks the thread from whatever queue holds it, deletes every outstanding
`Reply` capability naming it, and writes it to `Finished` without waking it.

- It never wakes the victim. A `Finished` thread makes no second `CALL`, so no stale answer can reach
  one. A woken caller relies on its call identity instead (milestone 371 (a reply capability that
  names a call)): a `Reply` names one call, and `ipc_reply` refuses any other.
- The reply capabilities are swept anyway, through `delete_reply_capabilities_naming`, the function
  `strand_reply_caller` runs before its wake. The sweep is
  garbage collection: a `Reply` that can answer nobody does not keep a slot in a server's table.
- The role does not say which queue holds the thread. `ipc_call`'s `Send::Blocked` arm records an
  unserved caller as `WaitRole::Reply` while it sits on the sender queue. So both queues are asked;
  each remove compares pointers, and asking the wrong one costs a drain and repush of a short queue.
  The rendezvous name in `wait_on` is still taken on trust, and a stale one would leave a dangling
  pointer in a queue, which is why a `debug_assert` pairs `Blocked` with a recorded wait.
- A thread waiting on a notification, whose page may outlive the region, is removed from its waiter
  queue. A thread in `AddressSpace::WAIT` is removed from the address wait table under its key, where a
  later `WAKE` would otherwise walk a freed TCB. A suspended thread (§300 (the paused state)) is on
  no queue and holds its own token.
- `killed` is set as well as the state, so the flag keeps one meaning: a thread this teardown
  doomed. `wait_on` is cleared, because a hang dump reads `Some` as still waiting.
- A supervised member whose process has ended then sends its supervisor that end. A resident taken
  from a process that still lives has no end to report.

## Why dropping a resident's space is safe

The pin is not what makes it safe. No address space drops under `IPC_TABLES`. The reaper
(`reap_corpse`) takes a dead thread's space out, releases `IPC_TABLES` and drops it later, when
`reclaim_region` may already have unpinned. What makes it safe is that a space built from a region it does not own
never frees that region (`user::Backing`). That is a property of the space, not of the timing.

## The supervised reap

`reap_supervised(ep, tid)` collects a corpse for the supervisor that holds its supervision
rendezvous. Authorization is the relationship the kernel already tracks: the thread's recorded
`fault_ep` (§26 implementation note 1) must be the invoked rendezvous, so the tid needs no badge or
handle. `reap_decision` is the rule, proved for every input by the harnesses in
`kernel/src/sched/region_reaping/verification.rs`. A stale or
recycled tid resolves to nothing and reads as unsupervised.

The reclaim is then `reclaim_region` on the region the TCB was retyped from, the name the owner
would pass to `MemoryRegion::DESTROY`, so the two paths cannot drift. The pages go back to the
region's owner under §13 (capability revocation and untyped reclamation), the builder, so a
supervisor frees a child's memory without being able to spend it.

A corpse whose core has not switched away yet is waited for, not refused. `reclaim_region` refuses
it, and that refusal reaches userspace as `WrongState`, which several supervisors treat as fatal.
The condition ends at that core's next `finish_switch` and needs only the lock, so the reap releases
`IPC_TABLES`, yields and looks again.

`REAP` has authority to collect a corpse and nothing more, so it never ends a thread that could
still run, and its refusals all come before it changes anything. Its reclaim runs one check before
the first phase, under the hold of `IPC_TABLES` the phases run under. The check repeats
`reap_decision`, since the reap let go of the lock after its first look. It then applies
`collect_takes` to every thread the pass would touch: each resident, and each member elsewhere of a
process whose page is in the region. It takes an embryo, a finished thread, a corpse, and a blocked thread
already killed. It refuses a thread the scheduler may still run, a blocked thread nobody killed, and
a thread a core or the reaper stands on. It also refuses a member elsewhere killed with a wake
pending. It takes a corpse whoever supervises it (BUGS below). A Kani harness,
`a_reap_that_refuses_changes_nothing`, proves that a thread the check takes is one no phase
refuses or ends alive. FreeBSD's `kern_wait` and OpenBSD's `dowait` likewise collect only zombies.

`WrongState` therefore means one of four things. The child split its budget. A thread the reap
would take down with the corpse can still run or stands on its kernel stack. A `RETYPE` from the
region has carved a run and not yet filed its capability. Or a racing reap made the name stale. Nothing has changed, and a live sharer keeps
running until the process's holder ends it. A restart policy should read it as "not yet".

`ReclaimRefusal` and `last_reclaim_refusal` (system tests only) record why the last refusal
happened, because every refusal reaches userspace as one `WrongState`. The failure they were built
for (milestone 321 (a corpse that did not park)) happened about once in a thousand runs.

## The survey

`survey_supervised` is `rendezvous::SURVEY`, and its design is in
[notes/process-view.md](process-view.md). Four kernel-side rules:

- The dispatcher faults an unknown `record`. A direct caller gets `InvalidArgument` before the lock
  and before the walk, so the refusal does not depend on whether the domain has a member. The
  `match` keeps a refusing default arm so a record added to `is_known` without an arm fails loudly
  instead of reporting zero.
- No scheduler yet, or a cursor past the table, is `DONE`, not a refusal: the caller's authority was
  never in question.
- One entry per call, with `IPC_TABLES` released between calls, so a program surveying a large
  domain cannot hold the lock at its own discretion.
- One entry costs at most one walk of the thread table. Each call computes the `PROCESS` label
  afresh, and `process_ordinal` remembers each process already counted in a 128-byte bitmap over
  process-table slots, so it reads each domain thread once rather than rescanning the earlier ones.

The words it reports: CPU time is milliseconds, converted in the kernel so no reader depends on
`TICK_HERTZ` (100 Hz outside the bench build, so it moves in steps of ten). Placement maps the kernel's
`u8::MAX` "not placed" to `record::NO_CPU` (`u64::MAX`), because 255 is a plausible CPU id for a
reader to tally. State maps the two states a supervised thread cannot reach, `Embryo` and
`Finished`, to `READY` and `DEAD`, its nearest neighbors; the `match` is exhaustive so a new state
meets it.

## BUGS

- **`Err` is destructive, and it does not read that way at a call site.** A refusal caused by a live
  thread arms the kill on every live thread in the region, so `reclaim_region(r).is_err()` cannot be
  asked as a question: asking it dooms the answer. No call asks whether a region is busy without
  ending what is in it. `user::tests::reclaim_frees_a_started_then_exited_childs_regions` lost a
  wakeup to a test that probed this way (milestone 72 (a lost wakeup that a hundred leaked threads
  may be causing)). A supervised reap is the exception: its refusal changes nothing.
- **A supervised reap discards another supervisor's report.** The reclaim removes every corpse in
  the region, whoever supervises it. When one region holds corpses that report to two supervisors,
  the first `REAP` takes the other supervisor's corpse and its unread death message with it, and
  that supervisor never learns of the death. Refusing instead would leave each supervisor refused
  by the other's corpse, so that neither could collect.
- `Ok` is destructive too. A `Blocked` resident is ended by the call that succeeded, without
  returning from its system call. The peer it was queued beside on somebody else's rendezvous sees a
  caller that never arrived, which it cannot tell from one that never called. §24 (interrupting the
  foreground process)'s `^C` escalation depends on this.
- **It reaches outside the region.** A process in the region takes its members with it, wherever
  they live. Tearing down a rendezvous aborts every live waiter wherever it lives. It also frees
  every caller reply-parked on it, and reaping a thread frees every caller that a reply capability
  in it names. Those callers see `moho_abi::Error::Gone` from a `CALL` to somebody else's rendezvous.
