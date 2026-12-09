---
status: NOT-STARTED
raised: 2026-12-09
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1244. The notification and timer paths under Kani and loom

*(The number, title and slug are provisional. The branch that wrote this block is
`lane/proof-milestones-from-kernel-review`.)*

Adopted 2026-12-09 (UTC). An independent review of `kernel/src/sched/notification.rs` and its
callers at nifeos/nife `76035fd6b` filed nifeos/nife#4679 to #4682. This milestone adds the proofs
that guard the paths those issues touch. It is built after the fix lanes for them land, so each
harness is falsified against a bug that was real.

Reuse: the Kani proofs already in `crates/inter_process_communication/src/notification.rs`, the
loom models in `crates/thread_wake_handshake`, and `script/interleaving-check`, which runs them.

## Why

The existing proofs of the notification state machine model one waiter. They do not cover the
queue order across several waiters, removal from the middle of the queue, or the drain a region
reap runs. No loom model covers a signal racing a wait across two processors, or a bound delivery
racing an ordinary send to the same receiver. Those are the places where a lost or doubled wakeup
would hide. The timer expiry path has the same gap: nothing states how its work grows with the
number of due timers, or that its processor set covers every processor.

## Four harnesses

1. **Kani, sequences over three waiters** (`crates/inter_process_communication`). Run a bounded
   sequence of `signal`, `wait`, `try_wait`, `remove_waiter` and `drain_waiters` over three
   threads. After each step, check that the word is non-zero only when nobody waits, that the OR of
   all signalled bits equals the OR of the bits delivered plus the bits left in the word, and that
   waiters wake in the order they queued.
2. **Kani, removal and drain leave nothing behind.** Queue three waiters, `remove_waiter` any one
   of them, then `drain_waiters`. Each pointer comes back exactly once, through the remove or
   through the drain, and the queue ends empty. A bound notification whose thread is a corpse
   accepts a new bind.
3. **Loom, signal against wait** (`crates/thread_wake_handshake`, or a model beside it). Two
   threads and one lock standing for `IPC_TABLES`. A waiter takes the lock, finds the word zero,
   queues itself and runs `park`, then releases the lock and switches out. A signaller takes the
   lock, pops the waiter, runs `serve` and `try_wake`. The waiter runs again exactly once, with the
   word it was given. This covers both the deferred wake and the queued one.
4. **Loom, a bound delivery against a send.** Three threads: a receiver parked on a rendezvous with
   a bound notification, a sender and a signaller. Exactly one of them delivers. The receiver then
   sees either the message with `w4 = 0` or `BOUND` with the word in `w4`, never both and never
   neither. Any signal word that was not delivered stays in the notification.

The timer fixes add a fifth, small Kani check: the processor set a timer expiry builds holds one
bit for every processor from 0 up to the processor count, past 64, and expiry visits each due
timer once.

## What each harness depends on

Every harness lands after the fix lane for the bug it guards, and each carries a falsification
patch under `kernel/falsifications/` that puts the bug back. The check must fail with the patch
applied.

| Harness | Waits for | Falsified by |
|---|---|---|
| 1 and 2 | nifeos/nife#4693 (bound unlink in constant time, rebind past a dead binding), which closes #4680 and covers #4682 | a signal that overwrites the word, a drain that skips the head, a bind that refuses a corpse |
| 3 | nifeos/nife#4693 | a wake without `serve` |
| 4 | nifeos/nife#4693 | a bound delivery that does not unlink the receiver |
| the processor-set check | nifeos/nife#4692 (timer expiry in one linear pass, a processor set past 64), which closes #4679 and covers #4681 | a mask held in one `u64` |

## Done when

The Kani harnesses run in the existing proof job and the loom models under
`script/interleaving-check`. Each has been seen to fail on its falsification patch and pass
without it.

## Index row

The notification queue and the timer expiry path are proved for order, removal, bounds and the
processor set, and the models fail when the bugs found in review are put back.
