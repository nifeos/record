---
status: NOT-STARTED
raised: 2026-12-08
milestone_dependencies: 1212
decision_dependencies: 329
machine_requirements: JH7110 silicon
specific_machine: none
needs_person: yes
---
# 1231. `jh7110_clock_and_reset` carries out a bring-up plan

*(The number, title and slug are provisional. The branch that wrote this block is
`lane/1231-jh7110-bring-up-walk`.)*

Ruled 2026-12-08 (UTC), door D6 of milestone 1212 (`jh7110_clock_and_reset`: the release review's
findings), option B: version 0.1.0 of `partsfoundry/jh7110_clock_and_reset` ships the bring-up
plans alone, and no function of it runs one. The same ruling holds the crate's first publish until
the crate also carries a plan out, because a plan that every caller walks by hand is not the best
in its space. This milestone is that walk.

Reuse: the crate's own `Plan`, `Step`, `Domain`, `ClockWord`, `is_deasserted`, `Gmac0BringUp`,
`DeviceSpecifiers` and `Error`, read at `partsfoundry/jh7110_clock_and_reset@c1012ed`. The walk
adds no dependency. Its register trait takes the shape of `jh7110_entropy::sequence::RegisterAccess`
(`partsfoundry/jh7110_entropy`), and its walk follows nife's
`crates/jh7110_clock_and_reset_devices`, `Device::bring_up`, which a server already runs. No
crate on crates.io carries out a JH7110 plan: `jh71xx-hal` 0.7.2 has no reset wait and no
peripheral bring-up ([milestone 1212's prior art](1212-jh7110-clock-and-reset-release-review.md#prior-art)).

## Goal

A caller who holds a plan and the three register windows brings a device up with one call. The call
writes each clock word, releases each reset, and waits for each reset's status bit within a bound
the caller gives. It answers how far it got, and if it stopped, which step stopped it and why.

## What the crate has now

- A plan is data: `Plan<'a, D>` holds `Step<D>`s of one domain, `Gmac0BringUp` yields
  `Gmac0Step`s that span the SYS and always-on domains, and `DeviceSpecifiers` yields a
  `DeviceSpecifier` for each entry of a node's `clocks` and `resets`, in up to three domains.
  `Step` is `#[non_exhaustive]` and has three kinds: `EnableClock`, `DeassertReset` and
  `SelectParent`.
- `Domain<D>` answers a clock's word offset (`clock_offset`) and a reset's assert word, status
  word and mask (`reset_bit`), all `u32` by ruling D1 of 1212.
- `ClockWord` (1212's D7) reads and sets the enable bit, the parent and the divider, and refuses a
  parent or a divider too wide for its field.
- `is_deasserted` reads a status word the way FreeBSD and NetBSD do: a set bit is a released line.
- `Error<E>` is the crate's one error enum under §329 (one error convention for the library
  crates), generic over the caller's lookup error.
- The README walks a plan by hand over a `HashMap` and tells a driver to poll the status word. No
  function writes a register or waits.

## Scope

- A register trait, one walk over each plan shape (`Plan<D>`, `Gmac0BringUp` and
  `DeviceSpecifiers`), a success value and an error, as the decisions below settle them.
- The README's hand walk becomes a call, and an example runs the TRNG plan against a mock.
- The tests, the proofs and the board run under *Verification*.

Out of scope: turning a clock off or asserting a reset. The crate offers no assert on purpose,
since `SYSTEM_TOP_GROUP_RESET_SECURITY_ADVANCED_HIGH_PERFORMANCE_BUS` resets the TRNG's neighbors
too, and §304 (who may turn a device off) holds nife to the same. Rates and dividers stay with
`sd_card_divider_for` and the caller.

## Prior art

Read for behavior at the commits the crate pins: OpenBSD `67bfa48e18f3`, FreeBSD `f5f924ebd309`,
NetBSD `9a62250b4c30`. Linux v6.12 is a cross-check only. On the wait, NetBSD is the strongest
BSD, since it is the only one that waits at all.

- **NetBSD** `sys/arch/riscv/starfive/jh7110_clkc.c`, `jh7110_clkc_reset_set`. It
  read-modify-writes the assert word through `bus_space_read_4` and `bus_space_write_4` at an
  offset, then reads the status word up to `JH7110_RESET_RETRIES` times, 1000 reads, and returns
  `ETIMEDOUT` when the bit never moves. The bound is a count of reads, with no clock.
- **OpenBSD** `sys/arch/riscv64/dev/stfclock.c`. `stfclock_enable_jh7110_sys` sets bit 31 of a
  clock word with `HSET4`, a read and a write by offset, and enables the parent of each
  `GMAC*_GTXC` first. `stfclock_reset_jh7110_sys` clears the reset bit and returns. Neither waits,
  and both return `void`: an unknown clock prints a line and does nothing. The order lives in each
  driver, as `stfrng_attach` enables `hclk` and `ahb` before `reset_deassert` (`stfrng.c`).
- **FreeBSD** `sys/dev/clk/starfive/jh7110_clk.c`. `jh7110_reset_assert` writes the bit under a
  mutex and does not wait; `jh7110_reset_is_asserted` reads the status word on request. A caller
  that wants to wait polls it itself.
- **`jh71xx-hal` 0.7.2**, read for its interface only (it is GPL-3.0-only). `Clocks::new` takes
  ownership of the five access-crate singletons by value. No method waits on a reset, and the
  only reset method, `reset_apb0`, toggles a gate. Its `delay` module implements `embedded-hal`
  1.0's `DelayNs` over the cycle counter, and no clock method takes one.
- **The partsfoundry crates.** `jh7110_entropy::sequence::RegisterAccess`,
  `e1000e_ethernet`'s `Hardware` and `designware_ethernet_quality_of_service`'s `Hardware` each
  read and write a 32-bit register by a `u32` offset, with `&mut self` for both. The entropy crate
  bounds each wait by a poll count; the Ethernet crate's trait adds `delay_microseconds`;
  `designware_mobile_storage::RegisterWindowAndClock` adds `now_microseconds` and waits for a
  deadline. Milestone 1129 (the combine review: each crate's interface against the best in its
  space) leaves the shared shape open, against `tock-registers` and `safe-mmio`.
- **nife** `crates/jh7110_clock_and_reset_devices`, `Device::bring_up`. One trait, `Windows`,
  reads and writes a word by window name and offset. The walk enables every clock of every domain
  before it releases any reset, reads each clock word back, polls each reset at most a count of
  times (`POLL_LIMIT`, 1,000,000 in its server), and goes on past a failure, counting what held.
  §320 (the JH7110 clock and reset wire) carries those counts on the wire.
- **Linux v6.12**, cross-check. `jh71x0_clk_enable` sets the enable bit and returns 0.
  `jh71x0_reset_update` polls with `readl_poll_timeout_atomic(..., 0, 1000)`, a 1000 microsecond
  bound against the kernel's clock. Its comment gives the reason: with the line's clock gated, the
  wait might otherwise never end.
  `clk_bulk_enable` and `reset_control_bulk_deassert` undo the steps they took when one fails.

Where this crate differs: it owns the order, as a plan, where every BSD leaves it to each driver;
its domain is a type, so a SYS plan cannot run against the always-on window; and it refuses
instead of printing.

## Decisions

Five one-way doors, each open to the architect. A sixth (D6) surfaced while reading the
comparators. The names in the examples are provisional.

### D1. The shape of the register trait

**Background.** The crate never touches a register: the caller maps the windows and makes the
volatile accesses. The walk needs a way to read and write a 32-bit word in the right window. A
published trait cannot change its methods without breaking every implementor.

**Prior art.** NetBSD, OpenBSD and FreeBSD read and write by offset from a mapped base
(`bus_space_read_4`). The three partsfoundry traits do the same with a `u32` offset. nife's
`Windows` adds a window name. `jh71xx-hal` owns typed register blocks, as `tock-registers` and
`volatile-register` do, which needs memory to mock and `unsafe` to build, and the crate forbids
`unsafe`.

**Options.**

- A. One trait generic over the domain marker, infallible, by offset:
  `trait RegisterAccess<D> { fn read(&mut self, offset: u32) -> u32; fn write(&mut self, offset: u32, value: u32); }`.
  A caller's one type implements it for `System`, `SystemTopGroup` and `AlwaysOn`, and the
  compiler checks that a SYS plan reaches the SYS window. The method shape is the entropy crate's.
- B. One trait with a window argument, `read(&mut self, window: Window, offset: u32)`, as nife's
  `Windows`. It needs a public window enum, and the pairing is checked when the walk runs.
- C. Reads and writes by physical address (`u64`), which the crate already computes. A caller
  that maps windows at virtual addresses must translate every access back.
- D. A, with fallible methods and an associated `Error` type, for a caller whose windows sit
  behind a bus or a server. Memory-mapped access cannot fail, and a caller with a fallible path
  can still stop through D3's error.
- E. Typed register blocks, `tock-registers` or `safe-mmio`. Each adds a dependency and a
  memory layout to the interface.

**Example.** A kernel maps the three windows and implements `RegisterAccess<SystemTopGroup>` for
its window type with one volatile read and one volatile write. A test implements it over
`[u32; 1024]`.

**Recommendation: A.** It keeps the domain in the type, as ruling D2 of 1212 did, and its
methods match `jh7110_entropy`'s, so 1129's shared shape can absorb it later as a supertrait. The
trait states the contract `designware_mobile_storage` states: one access per call, never merged,
split or reordered, and the caller holds each window alone for the length of the call, since a
reset word carries 31 other lines.

### D2. How the caller bounds the wait, with no clock in the crate

**Background.** After the walk clears a reset bit, the line reads released a few cycles later if
its clocks run, and never if one is gated. The walk must stop waiting at some point. The crate is
`no_std` and has no clock.

**Prior art.** NetBSD counts reads (1000). `jh7110_entropy` takes `poll_bound: u32`. nife's server
counts too (`POLL_LIMIT`). Linux bounds by time (1000 microseconds) against its own clock.
`designware_ethernet_quality_of_service`'s trait has `delay_microseconds`, and
`designware_mobile_storage`'s has `now_microseconds`.

**Options.**

- A. A poll count: `polls: u32`, the most status reads after each reset's write. Zero reads
  nothing and reports the reset not released.
- B. A delay and a time: `embedded-hal`'s `DelayNs` and a bound in microseconds. It adds a
  third-party dependency, which needs its own ruling, and a delay does not count the time the
  reads take, so the bound is a floor.
- C. A caller closure called before each further read, `FnMut() -> bool`, which answers whether to
  keep waiting. The caller can count, read a clock or yield to a scheduler.
- D. A clock method in the register trait, `now_microseconds`, and a deadline.

**Example.** Under A, `bring_up(&SYSTEM_TOP_GROUP, ENTROPY_BRING_UP, &mut windows, 1000)` reads
the TRNG's status word at most 1000 times after it clears bit 3. Under C, the last argument is
`|| timer.elapsed_microseconds() < 1000`.

**Recommendation: A.** It is the strictest and smallest. It matches NetBSD and the entropy crate,
and it needs no dependency. C can arrive later as a second function, and a caller who wants B
or D then writes them as the closure.

### D3. What the result reports

**Background.** The goal asks for how far the walk got and why it stopped. §329's rule 1 makes
what the device decides a refusal, so a reset that never releases is an `Err`, not a count inside
`Ok`. Rule 6 puts a location outside the kind when every refusal has one, and every refusal of a
walk has a step.

**Prior art.** NetBSD and Linux answer an errno for the one reset that failed. OpenBSD answers
nothing. nife's `Counts` counts the clocks running and the resets released, and whether all of it
was up before the call, which §320 sends as its summary.

**Options.**

- A. `Result<BringUp, BringUpError<E>>`. `BringUp` is `#[non_exhaustive]` and answers the steps
  taken and whether every clock read enabled and every reset released before the walk wrote
  anything. `BringUpError<E>` keeps the index of the step that stopped the walk private, answers it
  through a method, and answers the cause as the crate's `Error<E>`, which gains a variant for each
  new cause: a reset not released, with the last status word; a clock not enabled, with the word
  read back (D6); and a step kind or a domain the walk does not take. An identifier outside its
  domain and a parent too wide reuse the variants the crate has.
- B. The same, with a step index field on each new variant of `Error<E>` and no wrapper.
- C. A count report like nife's `Counts`, always `Ok`. §329's rule 1 refuses it.

**Example.** Under A, the TRNG walk over a mock whose status word never sets bit 3 answers an
`Err` whose step index is 2 and whose cause is `ResetNotReleased { status_word: 0 }`: steps 0 and
1, the two clocks, are done.

**Recommendation: A.** Rule 6's shape fits: every refusal has a step, so the step sits outside the
kind. A `#[non_exhaustive]` success value can grow, where `()` cannot.

### D4. Stop at the first failure, or undo the steps before it

**Background.** When step 2 fails, steps 0 and 1 have already written. The walk can leave them,
undo them, or go on to step 3.

**Prior art.** Linux's bulk calls undo, in reverse. NetBSD and FreeBSD drivers return the errno and
leave what came before. nife's server goes on and counts.

**Options.**

- A. Stop at the first failure and leave the earlier steps as they are. The error names the step,
  so the caller knows what was written.
- B. Undo the earlier steps in reverse: gate each enabled clock, assert each released reset.
- C. Go on past the failure and report every step.

**Example.** The TRNG's reset is shared with the crypto engine and its DMA. Under B, a walk that
had released it and then failed would assert it again, and reset both under their drivers. Under
A, the walk stops, and a second call after the cause is fixed takes the same steps again, which is
safe because each step is idempotent.

**Recommendation: A.** Undoing needs a gate and an assert the crate refuses to offer, and it would
turn off what firmware or another device turned on. Going on releases resets behind a clock that
did not start, and each of those waits runs to the end of its bound.

### D5. One call, or an iterator of steps the caller drives

**Background.** A function takes the whole walk in one call. An iterator hands the caller each step
in turn, so it can log, yield to a scheduler between steps or wait on its own terms.

**Prior art.** Every comparator is a function per line (NetBSD, OpenBSD, FreeBSD, Linux) or per
device (nife's `Device::bring_up`). `jh7110_entropy`'s sequences are functions. None hands the
caller a step machine.

**Options.**

- A. One function for each plan shape: `bring_up` for a `Plan<D>`, and one each for
  `Gmac0BringUp` and `DeviceSpecifiers`.
- B. A walker type whose `next(&mut registers)` takes one step and answers it, which the caller
  calls until the end.
- C. Both, the function built on the walker.

**Example.** Under A, a driver brings the TRNG up with one line. Under B, the same driver writes a
loop, and a scheduler can run between the clocks and the reset.

**Recommendation: A.** The goal is one call, and a function publishes no step state. A walker can
arrive later as an addition, and C's function then calls it.

### D6. Whether the walk reads each clock word back

**Background.** A write to a clock word that the silicon ignores, such as a gate the window does
not have, leaves the clock off. A walk that does not read the word back releases the reset behind
that clock, and D2's bound runs out on a fault it could have named.

**Prior art.** nife's server reads back each enable and answers status 3 under §320. NetBSD,
OpenBSD, FreeBSD and Linux do not.

**Options.**

- A. Read each clock word back after its write, and stop with a clock not enabled when bit 31 is
  clear.
- B. Write and go on.

**Example.** Under A, a mock that drops writes to clock 16 stops the TRNG walk at step 1 with the
word read back, before step 2 releases a reset that would never read released.

**Recommendation: A**, the stricter. It costs one read for each clock, once while the machine
boots, and it names the fault where it happened. Dropping the read later only removes a refusal.

## Verification

- **Tests over a mock.** A register file in memory implements the trait for each domain, records
  every access in order, and answers the status words a test sets. The tests take every fixed plan,
  `Gmac0BringUp` with and without its transmit parent, and a tree's specifiers. They cover a reset
  that releases on the first read, on the last read the bound allows and never; a clock that drops
  its write; a parent too wide; an identifier outside its domain; and a specifier of another
  provider. Each checks the access log, the success value or the step index and cause.
- **Kani.** One harness for each property, over a symbolic plan and symbolic status words:
  - every clock write of a plan comes before its first reset write;
  - a `SelectParent` write comes before its clock's enable;
  - each reset takes at most the bound's count of status reads, so the walk ends;
  - after a refusal, the walk makes no further write;
  - each write changes only the bits its step names: bit 31, the parent field, or the one reset bit.

  Each harness has a falsification patch under `falsifications/` that makes it fail, as the crate's
  ten proofs do.
- **A board run on a VisionFive 2.** The walk brings the TRNG up, and the entropy crate reads 32
  bytes from it, from a state where the reset was held; the Ethernet port and the SD card follow
  if the run allows. The maintainers keep the board's unit details off this tree. The run records
  the crate commit it ran.

## Done when

1. D1 to D6 have rulings.
2. The trait, the walks, the success value and the error are on the crate's `main`, with the tests
   and harnesses above, each harness with its falsification.
3. The README's hand walk is a call, and an example runs a plan against a mock.
4. A board run on a VisionFive 2 has brought a device up with the walk, and the README names the
   commit that ran.
5. A names round has ratified the names this block's work adds.

## Provisional names

`RegisterAccess`, `bring_up`, `BringUp`, `BringUpError`, `ResetNotReleased` and the other new
`Error` variants. The walks for `Gmac0BringUp` and `DeviceSpecifiers` are unnamed.

## Follow-on

- **None.**

## BUGS

- Nobody has run the walk on a board.
- The lane read `jh71xx-hal`'s documentation for its interface and no other part of its source.

## Index row

`jh7110_clock_and_reset` runs the plans it publishes: a caller with the three register windows
brings a device up with one call, which waits for each reset within the caller's bound and says
which step stopped it and why. The crate's first publish waits on it.
