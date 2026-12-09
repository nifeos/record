# The one-way doors of milestone 1231

An appendix to [milestone 1231](../1231-jh7110-clock-and-reset-carries-out-a-bring-up-plan.md)
(`jh7110_clock_and_reset` carries out a bring-up plan): each door's background, prior art,
options, example and recommendation. The names in the examples are provisional, and the block's
prior art gives the sources and their commits.


## D1. The shape of the register trait

Background. The crate never touches a register: the caller maps the windows and makes the
volatile accesses. The walk needs a way to read and write a 32-bit word in the right window. A
published trait cannot change its methods without breaking every implementor.

Prior art. NetBSD, OpenBSD and FreeBSD read and write by offset from a mapped base
(`bus_space_read_4`). The three partsfoundry traits do the same with a `u32` offset. nife's
`Windows` adds a window name. `jh71xx-hal` owns typed register blocks, as `tock-registers` and
`volatile-register` do, which needs memory to mock and `unsafe` to build, and the crate forbids
`unsafe`.

Options.

- A. One trait generic over the domain marker, infallible, by offset:
  `trait RegisterAccess<D> { fn read(&mut self, offset: u32) -> u32; fn write(&mut self, offset: u32, value: u32); }`.
  A caller's one type implements it for `System`, `SystemTopGroup` and `AlwaysOn`, and the
  compiler checks that a SYS plan reaches the SYS window. The method shape is the entropy crate's.
- B. One trait with a window argument, `read(&mut self, window: Window, offset: u32)`, as nife's
  `Windows`. It needs a public window enum, and the walk checks the pairing when it runs.
- C. Reads and writes by physical address (`u64`), which the crate already computes. A caller
  that maps windows at virtual addresses must translate every access back.
- D. A, with fallible methods and an associated `Error` type, for a caller whose windows sit
  behind a bus or a server. Memory-mapped access cannot fail, and a caller with a fallible path
  can still stop through D3's error.
- E. Typed register blocks, `tock-registers` or `safe-mmio`. Each adds a dependency and a
  memory layout to the interface.

Example. A kernel maps the three windows and implements `RegisterAccess<SystemTopGroup>` for
its window type with one volatile read and one volatile write. A test implements it over
`[u32; 1024]`.

Ruled 2026-12-08 (UTC): option A. It keeps the domain in the type, as ruling D2 of 1212 did, and its
methods match `jh7110_entropy`'s, so 1129's shared shape can absorb it later as a supertrait. The
trait states the contract `designware_mobile_storage` states: one access per call, never merged,
split or reordered, and the caller holds each window alone for the length of the call, since a
reset word carries 31 other lines.

## D2. How the caller bounds the wait, with no clock in the crate

Background. After the walk clears a reset bit, the line reads released a few cycles later if
its clocks run, and never if one stays off. The walk must stop waiting at some point. The crate is
`no_std` and has no clock.

Prior art. NetBSD counts reads (1000). `jh7110_entropy` takes `poll_bound: u32`. nife's server
counts too (`POLL_LIMIT`). Linux bounds by time (1000 microseconds) against its own clock.
`designware_ethernet_quality_of_service`'s trait has `delay_microseconds`, and
`designware_mobile_storage`'s has `now_microseconds`.

Options.

- A. A poll count: `maximum_status_reads: u32`, the most status reads after each reset's write. Zero
  reads nothing and reports the reset not deasserted.
- B. A delay and a time: `embedded-hal`'s `DelayNs` and a bound in microseconds. It adds a
  third-party dependency, which needs its own ruling, and a delay does not count the time the
  reads take, so the bound is a floor.
- C. A caller closure called before each further read, `FnMut() -> bool`, which answers whether to
  keep waiting. The caller can count, read a clock or yield to a scheduler.
- D. A clock method in the register trait, `now_microseconds`, and a deadline.

Example. Under A, `bring_up(&SYSTEM_TOP_GROUP, ENTROPY_BRING_UP, &mut windows, 1000)` reads
the TRNG's status word at most 1000 times after it clears bit 3. Under C, the last argument is
`|| timer.elapsed_microseconds() < 1000`.

Ruled 2026-12-08 (UTC): option A, `maximum_status_reads: u32`, where zero reads nothing and reports the reset not
deasserted. It is the strictest and smallest. It matches NetBSD and the entropy crate,
and it needs no dependency. C can arrive later as a second function, and a caller who wants B
or D then writes them as the closure.

## D3. What the result reports

Background. The goal asks for how far the walk got and why it stopped. §329 (one error convention
for the library crates), rule 1, makes what the device decides a refusal, so a reset that never
releases is an `Err`, not a count inside `Ok`. Rule 6 puts a location outside the kind when every refusal has one, and every refusal of a
walk has a step.

Prior art. NetBSD and Linux answer an errno for the one reset that failed. OpenBSD answers
nothing. nife's `Counts` counts the clocks running and the resets released, and whether all of it
was up before the call, which §320 (the JH7110 clock and reset wire) sends as its summary.

Options.

- A. `Result<BringUp, BringUpError<E>>`. `BringUp` is `#[non_exhaustive]` and answers the steps
  taken. It also answers whether every clock read enabled and every reset released before the walk
  wrote anything. `BringUpError<E>` keeps the index of the step that stopped the walk private and
  answers it through a method. It answers the cause as the crate's `Error<E>`, which gains a variant
  for each new cause. A reset not released holds the last status word, and a clock not enabled the
  word read back (D6). A step kind or a domain the walk does not take is a cause too. An identifier outside its
  domain and a parent too wide reuse the variants the crate has.
- B. The same, with a step index field on each new variant of `Error<E>` and no wrapper.
- C. A count report like nife's `Counts`, always `Ok`. §329's rule 1 refuses it.

Example. Under A, the TRNG walk over a mock whose status word never sets bit 3 answers an
`Err` whose step index is 2 and whose cause is `ResetNotDeasserted { status_word: 0 }`: the walk has
taken steps 0 and 1, the two clocks.

Ruled 2026-12-08 (UTC): option A, as the door list states. Rule 6's shape fits: every refusal has a step, so the step sits outside the
kind. A `#[non_exhaustive]` success value can grow, where `()` cannot.

## D4. Stop at the first failure, or undo the steps before it

Background. When step 2 fails, steps 0 and 1 have already written. The walk can leave them,
undo them, or go on to step 3.

Prior art. Linux's bulk calls undo, in reverse. NetBSD and FreeBSD drivers return the errno and
leave what came before. nife's server goes on and counts.

Options.

- A. Stop at the first failure and leave the earlier steps as they are. The error names the step,
  so the caller knows what the walk wrote.
- B. Undo the earlier steps in reverse: gate each enabled clock, assert each released reset.
- C. Go on past the failure and report every step.

Example. The TRNG's reset also resets the crypto engine and its DMA. Under B, a walk that
had released it and then failed would assert it again, and reset both under their drivers. Under
A, the walk stops, and a second call after the cause is fixed takes the same steps again, which is
safe because each step is idempotent.

Ruled 2026-12-08 (UTC): option A. Undoing needs a gate and an assert the crate refuses to offer, and it would
turn off what firmware or another device turned on. Going on releases resets behind a clock that
did not start, and each of those waits runs to the end of its bound.

## D5. One call, or an iterator of steps the caller drives

Background. A function takes the whole walk in one call. An iterator hands the caller each step
in turn, so it can log, yield to a scheduler between steps or wait on its own terms.

Prior art. Every comparator is a function per line (NetBSD, OpenBSD, FreeBSD, Linux) or per
device (nife's `Device::bring_up`). `jh7110_entropy`'s sequences are functions. None hands the
caller a step machine.

Options.

- A. One function for each plan shape: `bring_up` for a `Plan<D>`, and one each for
  `Gmac0BringUp` and `DeviceSpecifiers`.
- B. A walker type whose `next(&mut registers)` takes one step and answers it, which the caller
  calls until the end.
- C. Both, the function built on the walker.

Example. Under A, a driver brings the TRNG up with one line. Under B, the same driver writes a
loop, and a scheduler can run between the clocks and the reset.

Ruled 2026-12-08 (UTC): option A. The goal is one call, and a function publishes no step state. A walker can
arrive later as an addition, and C's function then calls it.

## D6. Whether the walk reads each clock word back

Background. A write to a clock word that the silicon ignores, such as a gate the window does
not have, leaves the clock off. A walk that does not read the word back releases the reset behind
that clock, and D2's bound runs out on a fault it could have named.

Prior art. nife's server reads back each enable and answers status 3 under §320. NetBSD,
OpenBSD, FreeBSD and Linux do not.

Options.

- A. Read each clock word back after its write, and stop with a clock not enabled when bit 31 is
  clear.
- B. Write and go on.

Example. Under A, a mock that drops writes to clock 16 stops the TRNG walk at step 1 with the
word read back, before step 2 releases a reset that would never read released.

Ruled 2026-12-08 (UTC): option A, the stricter. It costs one read for each clock, once while the machine
boots, and it names the fault where it happened. Dropping the read later only removes a refusal.
