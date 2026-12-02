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
| 1, status only | `EXIT` and `EXIT_THREAD` (neither returns), `YIELD`, `CAPABILITY_DELETE`; `rendezvous` `SEND`, `SEND_CAPABILITY`; `reply` `REPLY`; `memory_region` `MAP`, `DESTROY`; `page_frame` `MAP`, `REVOKE`; `address_space` `MAP_INTO`, `UNMAP`; `thread_control_block` `START`, `SET_THREAD_POINTER`, `SUSPEND`, `RESUME`; `process` `DESTROY`; `notification` `SIGNAL`, `BIND`; `timer` `ARM`; `interrupt` `ACKNOWLEDGE`; `virtual_io` `WRITE_REGISTER`, `SETUP_QUEUE`, `NOTIFY`; `port_range` `REVOKE`; `console` `WRITE` (reserved) |
| 2, a key | `BADGE`, `RETYPE`, `RETYPE_OBJECT`, `SPLIT`, `SLICE`, `CAPABILITY_INSERT` |
| 2, a count, word or flag | `USAGE` (pages), `REPLY_CAPABILITY` (the copy dropped), `ADDRESS_WAIT` (mismatched), `ADDRESS_WAKE` (woken), `CONFIGURE` (the CPU page's address), `notification` `WAIT` and `POLL` (the signal word), `timer` `CANCEL` (was armed), `READ_REGISTER` (the value), `REBOOT` (the reason, already in word 1) |
| 5 | `REAP` (event, instruction, address, argument-fault details), under [the death ruling](open-decisions.md#the-death-message). It answers status only today |
| 4 | `SURVEY` (next cursor, thread id, word), `LIST` (next cursor, address, kind) |
| 4, or 5 with an information word | `CALL` (two reply words, the capability's slot) |
| 4 | `interrupt` `WAIT` (fired, the bound notification's word, the tag). The table lists only `fired`; the kernel also answers the other two |
| 6 | `RECEIVE`, an ordinary message (three values, the badge, the tag) |
| 6 | `RECEIVE_CAPABILITY`, a message (two values, a capability's key, the badge, the tag) |
| 6 | `RECEIVE` and `RECEIVE_CAPABILITY`, an interrupt signal (`1`, then zeros, with `NO_CAPABILITY` in the second place for `RECEIVE_CAPABILITY`) |
| 4 | `RECEIVE` and `RECEIVE_CAPABILITY`, ended by the bound notification (the marker, its word, the tag) |
| 6 | `RECEIVE_CAPABILITY`, a death or argument-fault message (event, `NO_CAPABILITY`, thread id, address, the tag), as it stands today |
| 7 | `RECEIVE`, a death or argument-fault message with its label, as it stands today |
| 6 | either receive, a death under the ruling (information, thread id, two zeros, label) |

`REBOOT` answers its reason in word 1 today. The notification-ended receive answers the same marker
twice, in word 0 and in the tag, and the answer shape may merge them.

With step 11's information word, two answers need more than six words. Every other call fits.

- An ordinary message without a capability fits if the tag moves into the information word: status,
  information, three values and the badge make six.
- A message that carries a capability needs the capability's key as well, for status, information,
  three values, badge and key. The receive names the landing slot (finding 6), but the key also holds
  the slot's generation, which the receiver does not know. Today `RECEIVE_CAPABILITY` delivers two
  values and the key. A received call is the same case, since its Reply is the capability.
- A received call that also carries a capability would deliver two keys. Finding 10's shape allows
  a call to carry one.
- The six methods that answer a key answer it in word 1, so their count stays two.

## The answers that do not fit

A death message needs seven words today, status included. `moho_abi`'s `src/fault.rs` puts the event in word 0, the
thread id in word 1 and the program counter in word 2. The faulting address (or the argument fault's
packed word) is in word 3, and word 4 is zero. The kernel writes the dead child's label in word 5
(`hand_over_label` in `kernel/src/sched/rendezvous.rs`). The method table lists no label among
`RECEIVE`'s answers.

| answer | status and values | with an information word |
|---|---|---|
| death with label, as it stands today | 7 | 8 |
| death under the ruling (fits, for comparison) | 5 | 6 |
| three values, badge and a capability's key | 7, with the tag | 7, the tag inside it |
| a received call with a capability: three values, badge, two keys | 8, with the tag | 8, the tag inside it |
| the same with two values | 7, with the tag | 7, the tag inside it |

The ruled death message drops word 4, which is the tag's place. The information word then marks
a death, a bound notification and a message apart. `fault.rs` reserves word 4 for a fault-reply protocol, and
[the ruling](open-decisions.md#the-death-message) says what that protocol needs.

The layout for the other rows is [open](open-decisions.md#where-the-answers-over-six-words-sit).

Today `RECEIVE_CAPABILITY`'s word 1 is a slot or a bound notification's word, which the rule ends.

## What moves with the answer shape

- The kernel: `invoke` and `dispatch` in `kernel/src/system_call.rs` answer `Result<i64, Error>`
  with the value in word 0. Each arm that answers a value and each `set_arg` moves. So do the
  fast paths, the mailbox words a wake reads back, and the register `hand_over_label` writes in a
  parked frame.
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
  - `helpers/system_call_asm.py` checks the declared outputs of the `asm!` traps outside the kernel.
    No check reads the hand-assembled stubs. `REPORT_STUB` is in `kernel/src/user/supervised_child.rs`.
    `RECEIVE_STUB` and `CALL_STUB` are in `system_tests/src/user/force_kill_tests.rs`.
    `undefined_call` is in `system_tests/src/user/supervision_tests.rs`.
- Records that state the old shape: §324 (the names of message and result words), where the first
  result word carries an error or a value. The second is the proposal that a caller gives up on a call at a
  deadline, which fixes the reply's registers.

## BUGS

- The `interrupt` `WAIT` count reads what the kernel writes today; the table does not state it.
- The method table lists no answer for the fault label or for `interrupt` `WAIT`'s other words.
- The list of overlay and runtime readers is a search's result, and step 11 finds the rest by
  compiling.
