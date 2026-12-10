---
status: BUILT
raised: 2026-12-08
built: 2026-12-10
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
adds no dependency. D1's recommended trait takes the shape of
`jh7110_entropy::sequence::RegisterAccess` (`partsfoundry/jh7110_entropy`). The nearest walk is
nife's `crates/jh7110_clock_and_reset_devices`, `Device::bring_up`, which a server already runs. No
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

- NetBSD `sys/arch/riscv/starfive/jh7110_clkc.c`, `jh7110_clkc_reset_set`. It reads
  the assert word, changes the bit and writes it back, through `bus_space_read_4` and
  `bus_space_write_4` at an offset. Then it reads the status word up to `JH7110_RESET_RETRIES` times, 1000 reads, and returns
  `ETIMEDOUT` when the bit never moves. The bound is a count of reads, with no clock.
- OpenBSD `sys/arch/riscv64/dev/stfclock.c`. `stfclock_enable_jh7110_sys` sets bit 31 of a
  clock word with `HSET4`, a read and a write by offset, and enables the parent of each
  `GMAC*_GTXC` first. `stfclock_reset_jh7110_sys` clears the reset bit and returns. Neither waits,
  and both return `void`: an unknown clock prints a line and does nothing. The order lives in each
  driver, as `stfrng_attach` enables `hclk` and `ahb` before `reset_deassert` (`stfrng.c`).
- FreeBSD `sys/dev/clk/starfive/jh7110_clk.c`. `jh7110_reset_assert` writes the bit under a
  mutex and does not wait; `jh7110_reset_is_asserted` reads the status word on request. A caller
  that wants to wait polls it itself.
- `jh71xx-hal` 0.7.2, read for its interface only (it is GPL-3.0-only). `Clocks::new` takes
  ownership of the five access-crate singletons by value. No method waits on a reset, and the
  only reset method, `reset_apb0`, toggles a gate. Its `delay` module implements `embedded-hal`
  1.0's `DelayNs` over the cycle counter, and no clock method takes one.
- The partsfoundry crates. `jh7110_entropy::sequence::RegisterAccess`,
  `e1000e_ethernet`'s `Hardware` and `designware_ethernet_quality_of_service`'s `Hardware` each
  read and write a 32-bit register by a `u32` offset, with `&mut self` for both. The entropy crate
  bounds each wait by a poll count; the Ethernet crate's trait adds `delay_microseconds`;
  `designware_mobile_storage::RegisterWindowAndClock` adds `now_microseconds` and waits for a
  deadline. Milestone 1129 (the combine review: each crate's interface against the best in its
  space) leaves the shared shape open, against `tock-registers` and `safe-mmio`.
- nife `crates/jh7110_clock_and_reset_devices`, `Device::bring_up`. One trait, `Windows`,
  reads and writes a word by window name and offset. The walk enables every clock of every domain
  before it releases any reset, and reads each clock word back. It polls each reset at most a count
  of times (`POLL_LIMIT`, 1,000,000 in its server), and goes on past a failure, counting what held.
  §320 (the JH7110 clock and reset wire) carries those counts on the wire.
- Linux v6.12, cross-check. `jh71x0_clk_enable` sets the enable bit and returns 0.
  `jh71x0_reset_update` polls with `readl_poll_timeout_atomic(..., 0, 1000)`, a 1000 microsecond
  bound against the kernel's clock. Its comment gives the reason: with the line's clock gated, the
  wait might otherwise never end.
  `clk_bulk_enable` and `reset_control_bulk_deassert` undo the steps they took when one fails.

Where this crate differs: it owns the order, as a plan, where every BSD leaves it to each driver;
its domain is a type, so a SYS plan cannot run against the always-on window; and it refuses
instead of printing.

## Decisions

Six one-way doors, all ruled 2026-12-08 (UTC), each with its background, prior art and options in
[the appendix](1231-jh7110-clock-and-reset-carries-out-a-bring-up-plan/one-way-doors.md). D6 came out of reading nife's server beside the
BSDs.

- D1, the register trait. Ruled 2026-12-08 (UTC): A, one trait generic over the domain marker, with an
  infallible 32-bit read and write by `u32` offset, the shape `jh7110_entropy` uses.
- D2, the bound on the wait. Ruled 2026-12-08 (UTC): A, a poll count, `maximum_status_reads: u32`, the most
  status reads after each reset's write. Zero reads nothing and reports the reset not deasserted.
- D3, the result. Ruled 2026-12-08 (UTC): A. The result is `Result<BringUp, BringUpError<E>>`.
  `BringUp` is `#[non_exhaustive]` and reports the steps taken and whether all was up before the
  walk wrote anything. `BringUpError` keeps the step index private behind a method and carries the
  cause as the crate's `Error<E>`, which gains a variant for each new cause.
- D4, a failure. Ruled 2026-12-08 (UTC): A. The walk stops at the first failure and leaves the
  earlier steps as they are. The error names the step.
- D5, the call. Ruled 2026-12-08 (UTC): A. One function for each plan shape, with no stepper type. A
  stepper may come later as an addition.
- D6, the clock word. Ruled 2026-12-08 (UTC): A. The walk reads each clock word back after its
  write, and stops with "clock not enabled" and the word read when bit 31 is clear.

## Verification

- Tests over a mock. A register file in memory implements the trait for each domain, records
  every access in order, and answers the status words a test sets. The tests take every fixed plan,
  `Gmac0BringUp` with and without its transmit parent, and a tree's specifiers. They cover a reset
  that releases on the first read, on the last read the bound allows and never; a clock that drops
  its write; a parent too wide; an identifier outside its domain; and a specifier of another
  provider. Each checks the access log, the success value or the step index and cause.
- Kani. One harness for each property, over a symbolic plan and symbolic status words:
  - every clock write of a plan comes before its first reset write;
  - a `SelectParent` write comes before its clock's enable;
  - each reset takes at most the bound's count of status reads, so the walk ends;
  - after a refusal, the walk makes no further write;
  - each write changes only the bits its step names: bit 31, the parent field, or the one reset bit.

  Each harness has a falsification patch under `falsifications/` that makes it fail, as the crate's
  ten proofs do.
- A board run on a VisionFive 2. The walk brings the TRNG up, and the entropy crate reads 32
  bytes from it, starting with its reset held; the Ethernet port and the SD card follow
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

## Names

Ratified 2026-12-09 (UTC), as built: `RegisterAccess`, `bring_up`, `bring_up_gmac0`,
`bring_up_specifiers`, `BringUp`, `BringUpError`, `BringUpError::step_index`, `BringUpError::error`,
`BringUpError::into_error`, `Domain::reset_assert_offset`, `Domain::reset_status_offset`,
`Domain::reset_count`, `Domain::clock_count`, `ClockNotEnabled`, and the `clock_count`, `parent_count`
and `entry_count` fields of `Error`.

Ruled 2026-12-09 (UTC):

- `Error::ResetNotReleased` is `ResetNotDeasserted`.
- Every public field named `phandle` is `pointer_handle`, with `#[doc(alias = "phandle")]`: the
  fields of `Error::ProviderNotOneCell`, `ProviderCellsUnreadable`, `SpecifierNotAStep` and
  `TransmitParentNotAnInput`, and of `DeviceSpecifier::Other`. The same word names a local binding.
  The ruling follows the one for `device_tree_blob`'s `pointer_handle_property`.
- The `id` field of `Error::TransmitParentNotAnInput` is `clock`.
- `Error::NoRegisterEntries` is `RegisterEntriesAbsent`.
- `ResetBitPhysicalAddress` is `ResetBitPhysicalAddresses`, and `Domain::reset_bit_physical_address`
  is `reset_bit_physical_addresses`; the fields stay.
- Provisional, by the maintainer: the parameter `maximum_status_reads` of the three walks.

Built in partsfoundry/jh7110_clock_and_reset#27 (`v0.1.0-pre.5`). No alias carries an old spelling.

## Follow-on

- **Done.** The trait, the walks, the success value, the error, the tests, the five harnesses with
  their falsifications, the README's call and `examples/entropy_bring_up.rs` (done when 1 to 3), in
  partsfoundry/jh7110_clock_and_reset#23.
- **Done.** The names round (done when 5), in partsfoundry/jh7110_clock_and_reset#27, which made
  `v0.1.0-pre.5` at `bef6a0c`.
- **Done.** The board run (done when 4), run R6 of
  [bench/radon-2026-12-09](https://github.com/nifeos/nife/blob/a90523e431959a3c302a3848e933080c13af2fb3/bench/radon-2026-12-09/README.md).
  nifeos/nife#4661 at `f61f2490429f` pins the crate at `bef6a0c` and calls `bring_up` with
  `ENTROPY_BRING_UP` over the STG window. On radon it found clocks 15 and 16 gated (`0x00000000`)
  and reset 3 asserted (status `0x00000001`), and held them there. The walk answered
  `Ok(BringUp { steps_taken: 3, was_already_up: false })`. Both clock words then read `0x80000000`
  and reset 3 read released (status `0x00000009`), and `jh7110_entropy` read 32 bytes. The README
  names `v0.1.0-pre.5` at `bef6a0c` as the version that ran, in
  partsfoundry/jh7110_clock_and_reset#28 (merge `b1f4b7c`).

## BUGS

- One plan, the TRNG's, has run with the walk on a board, on one boot. The Ethernet and SD plans
  and the specifier walk have not.
- The lane read `jh71xx-hal`'s documentation for its interface and no other part of its source.

## Index row

`jh7110_clock_and_reset` runs the plans it publishes: a caller with the three register windows
brings a device up with one call, which waits for each reset within the caller's bound and says
which step stopped it and why. The crate's first publish waits on it.
