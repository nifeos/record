# Open decisions, and the prior art

An appendix to [the milestone](../1128-moho-rulings-implementation-plan.md).

## Prior art

- Fuchsia generates its system call bindings and documentation from one definition file (its
  `kazoo` tool, now `zither`), the shape of step 1 (recalled, not read).
- seL4 landed its scheduling-context interface, a breaking change, behind a build option before it
  became the default, the shape of the `unstable` feature (recalled, not read).
- Linux assigns a new system call one number per architecture in one commit, so a table change
  lands whole (recalled, not read).

## Whether 2.0 may change between nife commits before it is whole

Ruled by the maintainer on 2026-11-25 (UTC), provisional: A. The version moves to 2.0 in step 9,
and steps 10 to 12 change 2.0 before any publish. Step 13 writes the pinned list for 2.0, and the
tag comes only after it. Two nife commits between steps 9 and 12 may both say 2.0 and disagree.

Reason: nobody holds a Moho program and the tag waits for step 13, so the door stays two-way until
the publish.

## What a call with an undefined method number answers

Ruled on 2026-11-25 (UTC): A. An undefined method number faults the caller, as an undefined argument
word, flag or rights bit does under finding 3. `std` stops probing method `0xffff` and reads the
version pair. Step 10 carries it.

Reason: the version pair now does the probe's job, and one rule for undefined input is simpler than two.

## Which fault finding 3 raises, and what the supervisor reads

Ruled on 2026-11-25 (UTC): A. A new fault kind, the argument fault (name provisional), carries the
method number and which word was wrong, zero for an undefined method number. Step 10 carries it.

Reason: the kernel has both in hand when it faults, and the supervisor cannot reliably recover them later.

## How the version pair travels

Ruled on 2026-11-25 (UTC): A. The pair is two 16-bit halves of one `u32`, breaking part high and
additions part low, so comparing whole words orders versions. Steps 8 and 9 carry it.

Reason: a version stays one word everywhere it travels today, and 16 bits leave far more room than the interface needs.

## How the kernel hands its pair to the first program

Ruled on 2026-11-25 (UTC): A. A fourth start register carries the pair, documented in step 2's
program-start section, and the start call takes four words on every architecture. Step 9 carries it.

Reason: one word does not justify a new page; a page or tagged list can be added later without changing the register.

## The largest table a creator may ask for

Ruled by the maintainer on 2026-11-25 (UTC), provisional: A. The table crate holds a bound, set
from today's measured peak with headroom until milestone 778 (capability tables sized per process)
measures, and a larger argument answers `InvalidArgument`.

Reason: a bound only grows, so a later raise stays compatible.

## Whether a method behind `unstable` moves the additions part

Ruled by the maintainer on 2026-11-25 (UTC), provisional: A. The additions part moves when a number
leaves `unstable`, and a program built with `unstable` gets no promise beyond the pair.

Reason: it is the stricter promise; loosening to every addition moving the part later is
compatible, and tightening is not.

## Step 10's rulings

The maintainer ruled each of these on 2026-11-29 (UTC), provisionally, and
`nifeos/moho_abi@c4032173d` carries them.

- The fault rule covers all five system calls (provisional, maintainer, 2026-11-29). An undefined
  system call number faults the caller, and the kernel keeps `BadSystemCall` (-6) as a reserved code it never answers.
  A trap wrapper zeroes every word it does not use, since `yield` defines none and a stale
  register would fault.
- An unknown enumerated value faults (provisional, maintainer, 2026-11-29), and the kernel keeps
  `BadMethod` (-5) as a reserved code it never answers. An enumerated word lists its allowed values and is not a bit
  mask, so `object_type` refuses 7 and a map mode refuses 3.
- Order Y: in every map, the mode comes before the slot (provisional, maintainer, 2026-11-29).
  The mode sits in word 3 and a slot in word 4, so a stale zero never reads as `MAP_READ_ONLY`.
  `memory_region::MAP` takes a mode and admits `MAP_READ_WRITE` only. `page_frame::MAP` admits
  `MAP_READ_ONLY` and `MAP_READ_WRITE`, so `MAP_CODE` faults. `address_space::MAP_INTO` on a
  `DeviceFrame` honors the mode: `MAP_READ_WRITE` needs `WRITE`, `MAP_READ_ONLY` maps read-only,
  and `MAP_CODE` answers `NotPermitted`.
- The argument fault is event 3, `fault::EVENT_ARGUMENT` (provisional, maintainer, 2026-11-29).
  Words 1 and 2 keep the thread id and the program counter. Word 3 packs the method number in
  bits 15 to 0, the system call number in bits 23 to 16, and a mask of the wrong words in bits 29
  to 24. A mask of 0 means the interface defines no such number. The bit widths are provisional, and
  step 11 moves them to `REAP`'s details word ([the death message](#the-death-message)).
- A reboot that returns is an answer (provisional, maintainer, 2026-11-29). Word 0 is 0, and word
  1 holds the reason: `NO_RESET_MECHANISM` (1), `RESET_NOT_SUPPORTED` (2), `RESET_DENIED` (3) or
  `RESET_DID_NOT_HAPPEN` (4). The four `Error` variants that held these reasons leave `Error`, and
  -12 to -15 stay reserved and are never reused.
- The wording of the new codes (provisional, maintainer, 2026-11-29). `TableFull` (-18) is one
  process's table, possibly the target's, and `SystemTableFull` (-19) is a table the kernel keeps
  for the whole system. `InvalidArgument` (-16) means a slot index past the table, and an empty
  slot stays `NoSuchSlot`. `address_space::ADDRESS_WAIT` and `ADDRESS_WAKE` on a space that is not
  the caller's own answer `InvalidArgument`. `SlotOccupied` (-20) answers an occupied target slot.

## Where the answers over six words sit

The rule below is settled and the layout is open. Step 11 waits on the layout, since word 0 is only a
status and step 11 adds an information word ([each call's word count](answers-by-call.md)).

Ruled on 2026-12-02 (UTC): every returned word or bit field has one meaning, and a sender can never
write where a key is read. The ruling rejects a layout whose last word is either a third value or a
key, told apart by the information word.

Reason: in the rejected layout a receiver that reads that word without checking the information word
takes a sender's value as a key. Under the rule nobody can write the mistake, so no receiver has to
remember the check.

Every candidate below carries three values, whether or not the message carries a key. A call may carry a capability, which
finding 10's shape already says, since send, call and reply share that shape. The cases a layout answers:

- A message with three values, a badge and a delivered capability. The receiver needs the
  capability's key and does not know the key's generation. A received call is the same case, its
  Reply being the capability.
- A received call that also carries a capability, which has two keys.
- [A death](#the-death-message), which fits every layout below.

Three layouts are candidates, and no ruling picks one. The ruling leaves the choice to a measurement.
The maintainer's provisional method (2026-12-02 UTC) compares each candidate with `main` on every
architecture. The ruling left the first two; the maintainer added the third after it.

- Six words, with the key packed: status, information, three values and badge. The information word
  carries the key's 48-bit generation, and 16 bits remain for the rest. Only the kernel writes that
  word. The key's index is the landing slot the receiver named, so the receiver knows all 64 bits
  (finding 1). It has no place for a second key.
- Seven words: the same without packing, and a seventh word, always the key or none, in the register
  that carried the call number (`x8`, `a7` or `rax`). It has no place for a second key.
- Six words, with the key known beforehand: the receiver names its landing slot by the full key it
  expects there, and the kernel refuses a mismatch before it blocks. No key comes back, so finding 1's
  rule that a key comes back from word 1 up does not reach a receive. A second landing slot costs an
  argument. This candidate would change finding 6, which names a slot by its index.

## The death message

Ruled on 2026-12-02 (UTC): the message says only that a child died, and `REAP` answers how. Step 11
carries both.

- The message: a mark in the information word, the child's label in the badge's word, the thread id
  as the one value, and zero in the other values.
- `REAP` answers five words: status, event, instruction, address and the argument fault's details.
  Each has one meaning, so the address no longer doubles as the details.
- The reserved word leaves.

The ruling refuses three alternatives: the event and the details packed in the information word, the event as a
positive status, and a separate receive for deaths.

Reason: a death needs more words than a message has, and the parent takes a second step to collect
the child anyway. FreeBSD splits it the same way: `wait(2)` (FreeBSD 15.1, dated 2025-06-19) queues one `SIGCHLD`
for each child whose status changed, and `waitid` then collects the child.
The parallel is the two steps; a `SIGCHLD` also carries the status.

Known costs:

- A supervisor learns the event only after it reaps.
- A refused `REAP` delays the report. It answers `WrongState` while a thread in the region is
  still runnable or on its kernel stack, while a child region exists, or while a process in the region
  has a member elsewhere. A refused attempt still kills what it found running.
- Destroying the region without reaping loses the report.
- A later protocol that resumes a faulted thread needs a read that does not reap.

The mark is the only thing that tells a death from a sender's message. Today the kernel does not
check who sends on a supervision rendezvous, so any holder of `WRITE` there can send words shaped like a
death. So the mark sits in the information word, which no sender writes, and every receiver that
awaits a death must read it. `REAP` then refuses a thread the rendezvous does not supervise.

An audit of `nifeos/nife@0f35dc88e5`, by reading alone, found sites that step 11 must settle before
the shape lands. Nobody has fixed them.

- The root supervisor builds its children in its construction budget (`ROOT_UT`), the source of
  every spawner's budget, so `REAP` answers
  `WrongState` and it never learns how a child died.
- `swish`'s held jobs read the event from the message and free the job by destroying its region. A
  `REAP` there reclaims the region first, and the job never hands its window back. A job's output uses the
  same rendezvous and the same label, so only the mark separates it from a death.
- `REAP` removes the corpses before its last refusal (`forget_empty`, which
  `reap_region_objects` in `region_reaping.rs` calls), so a
  retry answers `NotSupervised` and the report is gone.
- Two supervised corpses in one region: the first `REAP` deletes the second with its queued message.
- A supervised member that its process's end kills reports the ender's event, instruction and
  address today (`report_if_supervised` in `process.rs`). `REAP` must answer the same for it.
- Any holder of `READ` on the rendezvous may reap any child there, and only the winner reads the report.
- A rendezvous that a revocation ended leaves the corpse with no `REAP`, so only a region destroy
  frees it.
- Several supervisors reap once and give up, or report before they reap. They need a new order.

## A killed child

Ruled on 2026-12-03 (UTC): a new event, `fault::EVENT_KILLED` = 4 (name provisional), says that
something outside the child killed it. The kernel sends zero in the words after the thread id
and readers ignore them, so a later version can add a word giving a reason. Under [the death message](#the-death-message) that
is `REAP`'s event, with zero in its instruction, address and details words. There is no cause word
now: the event says a kill ended the child, and no reader needs to know by what. Step 11 builds it,
so each reader changes once; the maintainer ruled the timing, provisionally.

| What is destroyed | The child | Sent today | Ruled |
|---|---|---|---|
| the thread's own region; its process lives | a running process member | event 0, which is not defined | `EVENT_KILLED` |
| the process's region, or `Process::DESTROY` | a running or a blocked member | `EVENT_EXIT`, status 0 | `EVENT_KILLED` |
| an interrupt line is taken from its driver | a running process member | event 0 | `EVENT_KILLED` |
| the child's region | a running thread with no process | nothing | `EVENT_KILLED` |
| the thread's own region; its process lives | a blocked process member | nothing | nothing |
| the child's region | a blocked thread with no process | nothing | nothing |

Every row is a supervised child; one with no supervisor reports nothing. The last two rows stay
silent, as [the death message](#the-death-message)'s known costs record. Where an owner destroys a
region, its next pass removes the corpse, so the supervisor reads `EVENT_KILLED` only if its `REAP`
comes first. Only `Process::DESTROY` and the interrupt row leave a corpse that waits for `REAP`.
A member that its process's end kills still reports the ender's event, so one in a destroyed process reports the kill.

Refused: `EVENT_EXIT` with zeros, `EVENT_FAULT` with zeros, and silence. The first two reuse a value
only to save changing readers, and silence leaves a supervisor waiting.

Prior art. OpenBSD's `waitpid(2)` separates `WIFEXITED` from `WIFSIGNALED`, so a kill is never an exit,
but it counts a fault as a signal as well, and `WTERMSIG` tells them apart. nife splits the fault from
the exit by event, so the kill gets an event.

Step 11's work for it, by reading `nifeos/nife@92e7da8d6c`:

- `moho_abi`: the constant, the message table, and `EVENT_EXIT`'s "(or was reaped)".
- The kernel: `end` by a destroy records the kill, and `on_killed` (`kernel/src/sched/process.rs`)
  reports it for a running process member and for a running supervised thread with no process.
- A running supervised thread with no process that loses its interrupt line also reports
  `EVENT_KILLED`: maintainer, provisional (2026-12-03 UTC), not part of the ruling. The same change
  to `on_killed` covers it.
- A `REAP` of a region kills its running residents by the same path. The ruling does not name it, and
  whether such a child reports `EVENT_KILLED` is open.
- The message tables in `notes/supervision.md` and `notes/abi.md`.
- The tests and falsification patches that pin `EVENT_EXIT` for a destroyed process
  (`system_tests/src/user/process_tests.rs` among them).
- The doc comments that name two events: `c_seam`, `self_test_contract`, `supervision_contract`,
  `user_mode_runtime` and `report_watch.rs`.
- Each reader:

| Reader | Today, on event 0 and on event 2 | On `EVENT_KILLED` |
|---|---|---|
| `timetable.rs` (two reads) | counts a fault; counts an exit | count as a fault, or a third count |
| `sub_server_supervisor.rs`, the restart | no restart | no restart |
| `sub_server_supervisor.rs` (two forwards), `root_supervisor.rs` | forward the word | forward it |
| `job_undertaker.rs` | announces, with no fault report | the same |
| `swish/held.rs` | the job exited | say that it was killed |
| `user_timetable_keeper.rs` | 0 is not a death, so it never reaps; 2 reaps | reap it as a death |
| `swapper.rs`, the refuser's end | an exit | bail, as for a fault |
| `swapper.rs`, the wait for a fault | keeps waiting | keep waiting |
| `swish/running.rs`, `swapper.rs`'s third `collect_corpse`, `crates/system_initializer/src/children.rs` | do not read the event | no change |
| `crates/system_initializer/src/self_test.rs` | any word that is not `LINE` or `DONE` is the death | no change |
| `system_tests/src/user/authority_tests.rs` | reads the forwarded event | no change unless it kills |
| `terminal_supervisor.rs` (two receives) | do not read the event; one reaps | no change |
| `kernel/src/user/report_watch.rs` | an exit, expected or early; `EVENT_ARGUMENT` too | an early death, even where an exit was expected |
| `boot_self_test.rs` (two checks) | the check fails, "not of a fault" | the check fails |
| `fixtures/src/c_confiner.rs` | the check fails; a clean exit | the check fails |

A path with no directory is in `components/src/`; the others are from nife's root. The maintainer may change a reader's answer.
