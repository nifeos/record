# What each call answers once word 0 is only a status

An appendix to [the milestone](../1128-moho-rulings-implementation-plan.md), for step 11. Name:
provisional, minted 2026-12-02 (UTC) by `lane/word-0-is-only-a-status`.

Finding 1 of [1126](../1126-moho-design-review.md) covers every call that returns a value: word 0
is only a status, and keys, counts and cursors come back from word 1 up. A trap returns six words.
This page counts, for each method of `nifeos/moho_abi@141fe2659` (its `method-table.toml`), the
words an answer needs: one for the status and one for each value. Step 11's information word, where
a message carries one, is one more. The counts come from the table, the kernel at
`nifeos/nife@8bdc7d92f` and the generated calls, by reading alone.

## The count

| words | calls |
|---|---|
| 1, status only | `EXIT` and `EXIT_THREAD` (neither returns), `YIELD`, `CAPABILITY_DELETE`; `rendezvous` `SEND`, `SEND_CAPABILITY`, `REAP`; `reply` `REPLY`; `memory_region` `MAP`, `DESTROY`; `page_frame` `MAP`, `REVOKE`; `address_space` `MAP_INTO`, `UNMAP`; `thread_control_block` `START`, `SET_THREAD_POINTER`, `SUSPEND`, `RESUME`; `process` `DESTROY`; `notification` `SIGNAL`, `BIND`; `timer` `ARM`; `interrupt` `ACKNOWLEDGE`; `virtual_io` `WRITE_REGISTER`, `SETUP_QUEUE`, `NOTIFY`; `port_range` `REVOKE`; `console` `WRITE` (reserved) |
| 2, a key | `BADGE`, `RETYPE`, `RETYPE_OBJECT`, `SPLIT`, `SLICE`, `CAPABILITY_INSERT` |
| 2, a count, word or flag | `USAGE` (pages), `REPLY_CAPABILITY` (the copy dropped), `ADDRESS_WAIT` (mismatched), `ADDRESS_WAKE` (woken), `CONFIGURE` (the CPU page's address), `notification` `WAIT` and `POLL` (the signal word), `timer` `CANCEL` (was armed), `READ_REGISTER` (the value), `REBOOT` (the reason, already in word 1) |
| 4 | `SURVEY` (next cursor, thread id, word), `LIST` (next cursor, address, kind) |
| 4, or 5 with an information word | `CALL` (two reply words, the capability's slot) |
| 4 | `interrupt` `WAIT` (fired, the bound notification's word, the tag). The table lists only `fired`; the kernel also answers the other two |
| 6 | `RECEIVE` and `RECEIVE_CAPABILITY`, an ordinary message (three values, the badge, the tag) |
| 4 | `RECEIVE` and `RECEIVE_CAPABILITY`, ended by the bound notification (the marker, its word, the tag) |
| 7 | `RECEIVE`, a death or argument-fault message with its label |

Every call fits in six words except the last row.

- A message with step 11's information word fits only if the tag moves into that word: status,
  information, three values and the badge make six. A delivered capability lands in the slot the
  receive names, so it needs no word of its own.
- Finding 6 (step 12) takes the destination slot as an argument. The six methods that answer a key
  still answer one, because a key carries its slot's generation, so the count stays two.

## The call that does not fit

A death message uses all six words today. `fault.rs` puts the event in word 0, the thread id in
word 1, the program counter in word 2, the faulting address (or the argument fault's packed word)
in word 3 and zero in word 4. The kernel writes the dead child's label in word 5
(`hand_over_label` in `kernel/src/sched/rendezvous.rs`). The method table lists no label among
`RECEIVE`'s answers. Moving each value up one word leaves the label a seventh word.

It fits only if two of the values share a word or one leaves the message. The reserved word 4 is
zero today, and step 11's information word could hold the event. The choice is open:
[the open decision](open-decisions.md#where-a-death-messages-values-sit) holds the question.

## What moves with the answer shape

- The kernel: `invoke` and `dispatch` in `kernel/src/system_call.rs` answer `Result<i64, Error>`
  with the value in word 0. Each arm that answers a value and each `set_arg` moves. So do the
  fast paths, the wake paths that write a parked thread's frame, and the register
  `hand_over_label` writes.
- `moho_abi`: the generated decode reads any negative word 0 as an error and takes values from word
  0, and the trap and register documentation states that layout.
- `user_mode_runtime`: its wrappers read word 0 as `i64` and test `< 0`. They are in
  `inter_process_communication.rs`, `objects.rs`, `virtual_io.rs`, `devices.rs`, `process.rs` and
  `system_call.rs`.
- The `std` overlay (`patches/std-nife/overlay/std/src/sys`): `pal/nife/rt.rs`, which holds the
  trap, and the readers of its answers. They sit under `net/connection`, `thread`, `thread_local`,
  `sync/futex`, `alloc/nife`, `fs/nife`, `random` and `stdio`.
- Readers of raw answers in tests and fixtures: the system call fuzzers' answer model, the benches
  and the file service's kernel-side tests.
- Architectural clobber: none is added. Every trap already declares all six word registers written,
  and on x86_64 the two that `syscall` itself destroys. Code that relies on fewer writes than it
  declares must change.
  - The hand-assembled `SEND_THEN_EXIT` in `crates/user_mode_runtime/src/child_stub.rs` relies on a
    successful `SEND` writing word 0 alone, which stays true of the status.
  - `fixtures/src/null_system_call.rs` has its own trap.
  - `helpers/system_call_asm.py` checks every trap.

## BUGS

- The `interrupt` `WAIT` count reads what the kernel writes today; the table does not state it.
- The list of overlay and runtime readers is a search's result, and step 11 finds the rest by
  compiling.
