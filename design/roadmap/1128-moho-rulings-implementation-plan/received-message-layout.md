# The layout of a received message

An appendix to [the milestone](../1128-moho-rulings-implementation-plan.md), for step 11.

Ruled by the maintainer on 2026-12-03 (UTC), provisional: layout F. It follows
[the settled rule](open-decisions.md#where-the-answers-over-six-words-sit) that every returned word
or field has one meaning.

## Layout F

- A receive names two landing slots by index: one for a call's Reply and one for a carried
  capability. The kernel refuses an occupied slot before it spends anything (finding 6).
- The kernel holds both slots while the receiver waits, so nothing else fills them. Today a slot that
  fills during the wait drops the Reply, and the caller waits forever.
- The receive returns seven registers: status, information word, three values, badge and a seventh
  word. The seventh word is always the carried capability's key, or `u64::MAX` for none. It is in the register that carried
  the call number (`x8`, `a7` or `rax`).
- The information word also carries the Reply's 48-bit generation. The receiver joins it to the slot
  it named to make the Reply's key. Of the other 16 bits, 11 stay free.

Reason: a call can deliver a Reply and a carried capability together, as finding 10's shape allows.
Once the first answer has consumed the Reply, the key's generation refuses a late second one.
The layout is the stricter of two close ones, and a later version can relax a refusal.

## What it refuses

- E: one landing slot and a reusable reply place whose key never changes. In one server, a late second
  answer reaches the next caller. It leaves open how a program obtains a place. The variant whose
  generation changes at each call needs F's bits and an operation `capability_table` does not have.
- Six words with the key packed, and seven words without a second slot: they carry one key, so a call
  could not carry a capability (finding 10).
- Six words with the key known beforehand: it names a slot by its full key, against finding 6.
- F without the hold: a caller gets an error for a request its server never finished receiving.

Prior art: OpenBSD and FreeBSD (`unp_externalize`) let the kernel choose the descriptors, and check for
room only at receive time. seL4's receive names one slot. With MCS it also names a reply object, as E
does. Without MCS the kernel keeps one reply slot for each thread, and `SaveCaller` moves the reply to
a named slot.

## What closes the door

The first publish of `moho_abi` to crates.io that carries interface version 2.0 closes it. The 2.0
tag comes first and needs its own go; cut as a pre-release, it binds nothing. Until the publish,
changing the layout costs redoing step 11, once nife has landed it. The publish freezes:

- the seven returned registers, and which is the seventh;
- the information word's bits;
- `u64::MAX` as no capability;
- the key's split into a 16-bit slot and a 48-bit generation, which the receiver computes. A key is
  then no longer an opaque word.

## What the ruling amends

Finding 10's proposed fix in [1126](../1126-moho-design-review/before-a-stable-release.md) and step 11
say that the receive names two slots. 1126's summaries of what findings 6 and 10 ruled, and finding
6's fix, say one landing slot. They change only with a ruling on their words.

## Step 11's two design pieces

Both come before step 11 lands, and neither has a design.

- **11a, the argument side.** Three values, a carried capability and the landing slot for the answer's
  capability need five argument words, and four are available. The prototype's `CALL` carries two
  values. Which word leaves, or where a fifth goes, is undecided. In the prototype's `CALL`, `u64::MAX` in the key word carries
  nothing, so a wrapper that leaves zero there carries slot 0's capability.
- **11b, the plain receive holds its slots.** Finding 10 makes one receive of the two. The prototype's
  plain receive does not yet hold a slot, so the one receive adds the hold's cost to it. A receive that names no
  Reply landing still takes a call's words while the caller reads `Gone`.

## Costs, and the code-size baseline

F as measured grows the call path's code by 49 to 58% and a call and reply by 7 to 12% in instructions.
Both figures are against `main` across the three architectures, under QEMU. A build with
the rare paths out of line grows the code by 31 to 35% and the instructions by 11 to 15%.
The totals stay under the 16 KiB ceiling of §144 (a delta and a ceiling).

The growth exceeds §144's limit against the recorded baseline. Approval of the baseline change
waits until a change is ready to land, and this ruling does not give it.

Plain send and receive rise by 0.4 to 0.9%, which trips the 0.5% row gate of `script/bench --check`
on aarch64 and x86_64.

## BUGS

- The layout does not close a stale answer across servers. On `main` the kernel checks only that the
  caller awaits some reply. A Reply copy read before another thread's answer consumed it passes that check once the
  caller waits on another server. By reading alone, the window needs two cores. Either milestone 371 (a reply capability that names a call) or 959 (consume and deliver under one hold) closes it.
- The figures above come from a prototype that does not build finding 10's one shape.
- The prototype did not run the system tests, the ported programs, kill races or real hardware.
