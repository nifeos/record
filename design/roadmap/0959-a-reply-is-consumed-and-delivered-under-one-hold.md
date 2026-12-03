---
status: NOT-STARTED
promoted_from: a-reply-is-consumed-and-delivered-under-one-hold
raised: 2026-10-20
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

A plain `REPLY` copies the `Reply(tid)` capability out of the slot (`kernel/src/system_call.rs`,
`invoke`), delivers through `sched::ipc_reply`, and only then deletes the slot. `REPLY_CAPABILITY`
has the same order in `kernel/src/system_call/object_methods.rs`. The reading
and the delivery share no hold.

Since milestone 812 (`std::thread::spawn` runs real threads in one address space), threads of one process share one capability table. So two server threads can
both read the same Reply slot and answer through it. The call identity (milestone 371 (a reply
capability that names a call)) refuses the slower answer, so no other call receives it. The slower
thread's `REPLY` still returns success, having reached nobody. A `Reply` is one-shot, and that
answer says otherwise.

## The fix

Take the slot and deliver under one hold: remove the capability from the table, check it was still
`Reply(tid)`, then deliver. A second thread finds the slot empty and gets `NoSuchSlot`.

## Exit test

A kernel test with two threads of one process holding one Reply slot: the second `REPLY` is
`NoSuchSlot`. The fast path
is on this route, so the change records `system_call_entry`'s measured footprint before and after.

## Index row

Two server threads share one capability table, so both can read the same `Reply` slot
and answer through it. The call identity of milestone 371 (a reply capability that names a call)
keeps the slower answer from any other call, but its `REPLY` returns success. The fix removes the capability from the table, checks
it was still `Reply(tid)`, and delivers under one hold, so a second thread finds the slot empty.
