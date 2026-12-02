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
  the final positions follow step 11's message shape.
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

The rule is settled and the layout is open. Step 11 waits on the layout, since word 0 is only a
status and step 11 adds an information word ([each call's word count](answers-by-call.md)).

Ruled on 2026-12-02 (UTC): every word and every bit field a call returns has one meaning, and a
sender can never write where a key is read. This rejects a layout whose last word is either a third
value or a key, told apart by the information word.

Reason: in the rejected layout a receiver that reads that word without checking the information word
takes a sender's value as a key. Under the rule the mistake cannot be written, so no receiver has to
remember the check.

A layout gives a message three values, whether or not it carries a key. These are the cases it
answers:

- A message with three values, the sender's badge and a delivered capability. The receiver needs the
  capability's key, and it does not know the key's generation. A received call is the same case, its
  Reply being the capability.
- A received call that also carries a capability, which has two keys. Step 11 states no rule that
  excludes it.
- A death message: an event, a thread id, a program counter, a faulting address (or the argument
  fault's packed word) and the child's label. With the status and the information word that is seven,
  with its reserved word dropped.

Three layouts are candidates. None is chosen or recommended here, and the choice waits on a
measurement of each against `main` on every architecture.

- Six words, with the key packed: status, information, three values and badge. The information word
  carries the key's 48-bit generation, and 16 bits remain for the rest. Only the kernel writes that
  word. The key's index is the landing slot the receiver named, so all 64 bits of the key are known
  (finding 1).
- Seven words: the same without packing, and a seventh word, always the key or none, in the register
  that carried the call number (`x8`, `a7` or `rax`).
- Six words, with the key known beforehand: the receiver names its landing slot by the full key it
  expects there, and the kernel refuses a mismatch before it blocks. No key comes back. This candidate
  would change finding 6, which names a slot by its index.
