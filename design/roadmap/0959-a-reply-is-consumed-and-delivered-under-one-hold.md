---
status: BUILT
promoted_from: a-reply-is-consumed-and-delivered-under-one-hold
raised: 2026-10-20
built: 2026-12-03
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 959. A reply is consumed and delivered under one hold

Raised by the 2026-10-20 security audit
([its report](../audit-reports/2026-10-20-the-window-the-supply-chain-audit-left-unread.md),
finding 2). Name: provisional.

Reuse: the existing `IPC_TABLES` hold that `REPLY_CAPABILITY` already takes to file its carried
capability; no new object or method.

## The failure

Before this milestone, a plain `REPLY` copied the `Reply(tid, call)` capability out of the slot (`kernel/src/system_call.rs`,
`invoke`), delivered through `sched::ipc_reply`, and only then deleted the slot. `REPLY_CAPABILITY`
had the same order in `kernel/src/system_call/object_methods.rs`. The reading
and the delivery shared no hold.

Since milestone 812 (`std::thread::spawn` runs real threads in one address space), threads of one process share one capability table. So two server threads could
both read the same Reply slot and answer through it. The call identity (milestone 371 (a reply
capability that names a call)) refuses the slower answer, so no other call receives it. The slower
thread's `REPLY` still returned success, having reached nobody. A `Reply` is one-shot, and that
answer said otherwise.

## The fix

Take the `Reply` out of the table and deliver its answer under one hold. `REPLY_CAPABILITY` checks
the capability it carries first, so a refusal consumes nothing. A second thread finds the slot empty and gets `NoSuchSlot`.

## Exit test

A system test with two threads of one process holding one Reply slot: the second `REPLY` is
`NoSuchSlot`. The fast path
is on this route, so the change records `system_call_entry`'s measured footprint before and after.

## The measured footprint

Bytes under nightly-2026-12-02, main 09692799e6 and then the build, from `script/fastpath-footprint`:

| | `ipc_call_reply` | `system_call_entry` | total, of the 16 KiB ceiling |
|---|---|---|---|
| aarch64 | 6744 to 7272 | 1680 to 1680 | 8952, 55% |
| riscv64 | 5100 to 5530 | 1720 to 1718 | 7248, 44% |
| x86_64 | 7190 to 7642 | 1675 to 1683 | 9325, 57% |

`ipc_call_reply` grew past the gate's 5% band, so the build re-records `bench/fastpath-*.txt` on the
three architectures, with the reason in each file. The maintainer ruled this, provisionally. The
removal of the `Reply` moved into `ipc_reply`, inside the closure the gate counts. The same removal
ran before from `system_call::dispatch`, which the gate counts flat. The ceiling of decision 0144
(the fastpath footprint gate gets a delta and a ceiling) is not touched.

Two holds, removing under the table lock and then delivering, are refused: a server killed between
them would have consumed the `Reply` without answering.

## Follow-on

- **Done.** `ipc_reply` and `ipc_reply_capability` take the `Reply` and deliver under one hold of
  `IPC_TABLES`, by nifeos/nife#4443. The exit test is
  `one_of_two_threads_holding_one_reply_answers_and_the_other_has_no_such_slot`,
  which ran under QEMU on the three architectures and on no board.

## Index row

Two server threads share one capability table, so both could read the same `Reply` slot
and answer through it. The call identity of milestone 371 (a reply capability that names a call)
keeps the slower answer from any other call, but its `REPLY` returned success. The fix removes the capability from the table and
delivers under one hold, so a second thread finds the slot empty.
