# Address wait and wake

*Name: provisional, minted 2026-11-21 (UTC) by lane futex-spelled-out.*

*Written 2026-10-10 (UTC) by milestone 812 (`std::thread::spawn` runs real threads in one address
space)'s lane. The ruling is §269 (how threads share a process) fork 2; the wire contract is
`moho_abi::address_space::WAIT` and `WAKE`, and the flags are `moho_abi::address_wait`.*

## What it is for

`std`'s locks on Linux, the BSDs, Fuchsia and WASI are built on one primitive: park this thread on a
word if the word still holds what I saw, and wake up to `n` threads parked on a word. `Mutex::new`
is `const` and makes no system call, so the kernel cannot know a lock exists until the first time it
is contended. An address wait (Linux calls it a fast user-space mutex, "futex") needs no object, which is why §269 chose it over a capability per lock.

## The contract, in short

| | `WAIT(va, flags, expected)` | `WAKE(va, flags, count)` |
|---|---|---|
| returns | `0` woken, `1` the word differed | how many were woken |
| `flags` | `PRIVATE` with `WIDTH_32_BITS`, nothing else (futex2's bit layout) | same |
| the capability | the caller's own space, with `READ` | same |
| `va` | 4-aligned, user half, mapped readable as RAM | 4-aligned, user half; need not be mapped |

Refusals come in a fixed order: `InvalidArgument` (a form §269 reserves: shared, or another size),
then `NotPermitted` (no `READ`), `BadPointer` (`va` misaligned or outside the user half), and
`InvalidArgument` again (a space other than the caller's). Last, `WAIT` refuses a word not mapped
readable to user mode, mapped as device memory, or outside RAM with `BadPointer`. A thread whose region is destroyed
while it is parked never returns: the kernel finishes it where it sleeps.

## Why it is correct

The kernel reads the word and parks the thread under one hold of `IPC_TABLES`, and `WAKE` takes
the same lock. The page-table walk and the load run under `SPACES` as well, the lock every change
to a user mapping takes. A revocation unmaps a region's pages under it before the region's frames
are freed, so a frame the walk finds is not freed before the load. The exit word's store
(`SYSTEM_CALL_EXIT_THREAD`) walks and stores under `SPACES` the same way. A waker stores the new value and then wakes. If the store lands before the waiter's
hold, the lock's release and acquire order it before the waiter's read, and the waiter returns `1`
without sleeping. If it lands after, the waiter is already parked when `WAKE` looks. The kernel's
load is `Acquire`, so whatever the waker wrote before its store is visible to the thread once it
returns.

The queues are `crates/inter_process_communication/src/address_wait.rs`: 64 buckets of intrusive FIFOs,
keyed by `(space name, address)`. A wake takes waiters oldest first, stops walking once it has
taken `count`, and leaves the others in their order. A thread torn down while parked is unlinked by `sched::finish_blocked_resident`.

## How it is proved

`system_tests/src/user/address_wait_tests.rs`, on all three architectures, with a hand-written waiter per
ISA:

- a parked waiter stays parked until its word is woken, ignores a wake of the next word, and then
  returns `1` at once for a word that has changed;
- a waiter whose region is destroyed leaves the table, counted by links, not by key;
- every reserved form and foreign word is refused with its error;
- a word mapped as device memory is refused, and the exit store leaves it alone.

The first two have replayable falsifications. The host tests in the crate cover key collision,
order, `max`, removal, and a wake that stops once it has taken `max`.

## BUGS

- **No timeout.** `std`'s `address_wait` takes one, for `park_timeout`, `Condvar::wait_timeout` and
  timed lock attempts. `WAIT` has no fourth word for it. A deadline could ride in the sixth argument
  register, the way `CONFIGURE`'s thread pointer does, and be served by the timers milestone 106 (a
  wait that ends on either the interrupt or the deadline) built. Until then those `std` calls cannot
  be written, which the exit test does not need.
- The waker in the tests is the kernel, not a second user thread, because two threads cannot
  share a space until the join is built. The system call layer's checks are proved by a refused caller.
  The milestone's exit test is the end-to-end proof.
- A wait holds `IPC_TABLES` while it waits for `SPACES`, so a long revocation on another core
  lengthens the scheduler lock's hold. A user access that takes its own fault (FreeBSD's
  `fueword32`) or a table with its own lock beneath `SPACES` would take the compare out from under
  `IPC_TABLES`; both are larger than the fix that put it there.
- A wake that misses, or whose last waiter sits at the back of its bucket, still walks the whole
  bucket, up to `MAXIMUM_THREADS` waiters under `IPC_TABLES`. The bucket hash is fixed, so a
  program can aim its own waiters at one bucket. A per-bucket lock, as FreeBSD's umtx chains have,
  would confine that cost to the bucket; it needs a loom model of the wait-and-wake order first.
- Wakes place the woken thread on the waker's core, as a notification's do. That is right for a
  lock handoff, where the waker is about to block, and wrong for a broadcast to many threads. Not
  measured.
