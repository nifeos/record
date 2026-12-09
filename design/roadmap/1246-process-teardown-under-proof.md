---
status: NOT-STARTED
raised: 2026-12-09
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1246. Process teardown under proof

*(The number, title and slug are provisional. The branch that wrote this block is
`lane/proof-milestones-from-kernel-review`.)*

Adopted 2026-12-09 (UTC), from the proposal in nifeos/nife#4702. A review of process creation,
membership and teardown at nifeos/nife `76035fd6bd` filed nifeos/nife#4694 to #4700. Each is an
accounting or ordering invariant that no harness states today. This milestone is built after the
fix lanes for them land.

Reuse: `kernel/src/sched/region_reaping/verification.rs`'s Kani proofs and
`crates/thread_wake_handshake`'s loom state, run by `script/verify` and `script/interleaving-check`.
No outside crate proves these kernel paths.

## Why

The kernel has Kani proofs for the supervision decision
(`kernel/src/sched/region_reaping/verification.rs`) and loom models for the wake handshake
(`crates/thread_wake_handshake`, run by `script/interleaving-check`). Nothing covers membership
counts, thread page slots, or exit against a concurrent block.

The milestone extracts the decisions into pure functions the kernel calls, as `reap_decision` was,
proves them with Kani, and models the exit protocol under loom. Each harness lands with a
falsification patch under `kernel/falsifications/` that reintroduces the filed bug and makes the
harness fail.

## Kani (accounting and bounds)

1. **Members count the threads that name the process.** A small model of `join`, `leave`, `depart`
   and `end` over at most four threads and one process: for every sequence of operations, `members`
   equals the number of threads with `process == Some(pid)` that have not left, never wraps, and
   `ended` is set exactly when it reaches 0 or `end` ran. Harness: `kani::any()` operation codes,
   `#[kani::unwind(6)]`.
2. **The space is released exactly once.** Same model: `release` returns `Some` at most once over
   any sequence, and only after `ended && members == 0`.
3. **Thread page slots balance.** Model `take_thread_page` and `give_back_thread_page` on the
   16-bit mask with every exit path (`reap_corpse_around`, the region removal phase, the
   `configure` error path) as an operation: the in-use count equals the live members with a slot.
4. **A refused START changes nothing.** Extract `start_thread_control_block`'s checks into one
   function returning the refusal or the plan. On any refusal the plan's fault-slot removal is not
   performed.
5. **Death messages carry a defined event.** For every `(ended, ended_by)` and kill path, the
   reported event is one of `EVENT_FAULT`, `EVENT_EXIT`, `EVENT_ARGUMENT`.

## Loom (exit against concurrent operations), added to `script/interleaving-check`

The kernel crate does not build under loom, so each model reconstructs the protocol over
`crates/thread_wake_handshake`'s state and a `loom::sync::Mutex` standing for `IPC_TABLES`, as
`crates/memory_regions` reconstructs `untyped::destroy`.

6. **No member is stranded by exit racing a block.** Two loom threads: one member runs the block
   path (state to `Blocked`, then `finish_switch` clearing `on_cpu`), the other runs `end` then
   `reap_corpses`. At quiescence no member is `Blocked` with `killed` set. The model has no spin
   bound, so a give-up in the exit path makes it fail.
7. **A sibling's exit does not free a call another member serves.** Thread A holds a collected
   `Reply`, thread B runs `depart(whole = false)`, thread C is the caller. C is answered by A's
   reply, never `Gone`, unless the process ended.
8. **DESTROY against exit.** One loom thread calls `destroy`, another member calls `exit`, a third
   is blocked holding a collected `Reply`. `end` runs once, `release` returns the space once, and
   the caller is freed with `Gone`.

## What each harness depends on

Each harness lands after the fix it guards and is falsified by a patch that puts the bug back. The
check must fail with the patch applied.

| Harness | Waits for | Guards |
|---|---|---|
| Kani 1 and 2 | nifeos/nife#4705 (process teardown in one linear pass) | #4700, and the membership count |
| Kani 3 | nifeos/nife#4704 (process lifecycle fixes) | #4699 |
| Kani 4 | nifeos/nife#4704 | #4698 |
| Kani 5 | nifeos/nife#4704 | #4697 |
| loom 6 | nifeos/nife#4705 (no member left mid-switch) | #4696 |
| loom 7 | nifeos/nife#4703 (a thread exit strands only its own callers) | #4694 |
| loom 8 | nifeos/nife#4703 (DESTROY strands the rest) | #4695 |

## Not in scope

The 1,024 threads-per-process layout (ruled on 2026-12-09) is not built here. When it is, harness
3's model changes from a mask to its page list.

## Done when

The Kani harnesses run under `script/verify` and the loom models under
`script/interleaving-check`, each seen to fail on its falsification patch and pass without it.

## Index row

Process membership, thread page slots and the exit protocol are proved, and the models fail when
the bugs found in review are put back.
