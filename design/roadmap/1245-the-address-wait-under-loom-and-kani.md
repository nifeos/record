---
status: NOT-STARTED
raised: 2026-12-09
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1245. The address wait under loom and Kani

*(The number, title and slug are provisional. The branch that wrote this block is
`lane/proof-milestones-from-kernel-review`.)*

Adopted 2026-12-09 (UTC), from the proposal in nifeos/nife#4691. An independent review at nifeos/nife
`76035fd6bd` found nifeos/nife#4683 to #4685. This milestone proves the address wait
(`kernel/src/sched/address_wait.rs` and `crates/inter_process_communication/src/address_wait.rs`)
and is built after the address wait fix lane lands.

Reuse: the loom models in `crates/thread_wake_handshake` and `crates/memory_regions`, and the Kani
proofs in `crates/inter_process_communication`, run by `script/interleaving-check` and
`script/verify`. No outside crate proves these kernel paths.

## Why

The address wait carries every `std` lock, condition variable and join on nife, and nothing proves
it. The correctness argument in `notes/address-wait.md` ("Why it is correct") is prose. The queue
crate has unit tests and no Kani harness, and the compare-and-park is in no loom model. Nifeos/nife#4683
proposes moving the table out from under `IPC_TABLES`, which rewrites exactly the argument these
models hold, so the models land first and the change has something to fail against.

## Loom, through `script/interleaving-check`

The kernel's compare-and-park and its wake are inline in `address_wait` and `address_wake`. Step
one moves their locked critical sections into `inter_process_communication::address_wait` as two
functions generic over the word's load, so loom runs the code the kernel runs, as
`thread_wake_handshake` does. The only kernel change in this milestone is that extraction, and it
preserves behavior. Then, with `IPC_TABLES` as a `loom::sync::Mutex` holding an `AddressWaitTable`
and one `Handshake` per thread, and the user word a `loom::sync::atomic::AtomicU32` outside the
lock:

1. **No lost wake.** A waiter runs compare-and-park with `expected = 0`. A waker stores 1
   (`Release`) and then runs wake for the key. After both finish, the waiter either returned
   "differed" or is woken (served and off the table). It is never parked with the word at 1 and
   the waker done.
2. **A wake takes only what it may.** Two waiters on one key and one on a colliding key, one
   `WAKE(count = 1)`: exactly one waiter on the key is woken, the oldest, and the colliding one is
   never woken.
3. **Teardown against wake.** A waker and `finish_blocked_resident`'s `remove` take the same
   waiter: the token comes back exactly once, and the table is empty after.
4. **Region destroy against wait.** A waiter parks on a word in a region while the region is
   destroyed. The waiter is woken or removed exactly once, and no table entry outlives the region.
5. **The falsification witness.** The same as 1, with the load moved before the lock is taken. The
   model passes only when loom finds the lost wake, as `memory_regions` keeps its pre-fix double
   free.

## Kani, in `crates/inter_process_communication/src/verification.rs`

Bounded at four waiters and two buckets, with `key_of` reading a field of the test node:

1. **`take` is exact.** For any table and any `(key, maximum)`: every waiter returned has
   `key_of(w) == key`, at most `maximum` return, they come back in park order, `len` falls by
   exactly the number returned, and every waiter left keeps its relative order.
2. **No cross-space take.** Two keys that differ only in `address_space` never take each other's
   waiters, whatever buckets they hash to.
3. **`remove` is exact.** It returns the victim when the victim is linked under that key's bucket
   and `None` otherwise, and touches no other link.
4. **The word is inside one page.** For any `va` the system call layer admits (4-aligned, low
   half), `va % PAGE_SIZE <= PAGE_SIZE - 4`, and the bucket index is `< BUCKETS` for every key.
   It is the argument the `SAFETY` comment near the load in `kernel/src/sched/address_wait.rs`
   leans on.

## What it does not prove

The page-table walk and the load or store through the direct map (nifeos/nife#4684, and the
unlocked-walk entries in the note's `BUGS`). Loom models critical sections and orderings under the
kernel's locking discipline, not that discipline itself.

## What each harness depends on

Each harness lands after the fix it guards and carries a falsification patch under
`kernel/falsifications/` that puts the bug back. The check must fail with the patch applied.

| Harness | Waits for | Falsified by |
|---|---|---|
| Kani 1 to 3 and loom 2 | nifeos/nife#4701 (the address wait fix lane: bounded WAKE, #4683) | a take that ignores the maximum, a key that drops the address space |
| Kani 4 and loom 1 | nifeos/nife#4701 (the user word touched safely, #4684) | the load moved before the lock |
| loom 3 and 4 | nifeos/nife#4701 (the region-destroy fix) | a remove that misses the woken waiter, a region reclaim that leaves an entry |
| the note's refusals and `Gone` | nifeos/nife#4685, which has no pull request yet | Kani 3's `None` case, checked against what the note says |

## Done when

The Kani harnesses run under `script/verify` and the loom models under
`script/interleaving-check`, each seen to fail on its falsification patch and pass without it.

## Index row

The address wait is proved exact for what a wake takes and what a compare-and-park cannot lose, and
the models fail when the bugs found in review are put back.
