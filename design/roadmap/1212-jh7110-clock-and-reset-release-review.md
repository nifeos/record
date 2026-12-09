---
status: BUILT
raised: 2026-12-01
built: 2026-12-08
milestone_dependencies: 1072, 1129
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1212. `jh7110_clock_and_reset`: the release review's findings

The release review of `partsfoundry/jh7110_clock_and_reset` at commit `1606151b`, version
0.1.0-pre.1, under milestone 1129 (the combine review), whose
[block](1129-crate-interfaces-best-in-class.md) sets its form. The baseline is milestone 1072
(what an outside maintainer would fix), [its block](1072-jh7110-clock-and-reset-outside-review.md)
and the cleared package
[`notes/crate-reviews/jh7110-clock-and-reset.md`](../../notes/crate-reviews/jh7110-clock-and-reset.md).
Reuse: the prior-art table below.

The crate name, the dual license, the plan-as-data shape, the five 1072 decisions and the names
ratified through 2026-11-14 (UTC) stay closed. Two of the package's decisions meet comparator
evidence and stand below as doors: the VisionFive 2 board items in the chip crate (D8), and which
types carry `#[non_exhaustive]` (D9). One ratified name meets the units rule (D10).

## Finding status

- P0-1, register offsets are `u64`: Done, partsfoundry/jh7110_clock_and_reset#12.
- P0-2, a plan does not name its domain, and its identifiers are bare `u32`s: Done,
  partsfoundry/jh7110_clock_and_reset#14.
- P0-3, `clocks` and `resets` are adjacent arguments of one type: Done, #12.
- P0-4, a plan from a tree has a fixed capacity and reports truncation as a flag: Done, #14.
- P0-5, two refusals arrive inside `Ok` and `None`: Done, #12.
- P0-6, `BringUpReport` is the result of a walk the crate does not contain: Done, #12.
- P0-7, a clock word is a bare `u32`, and its setters mask what does not fit: Done, #12.
- P0-8, the crate carries an I2C controller's timing and another chip's register: Done, #12.
- P0-9, six public structs are exhaustive: Done, #12.
- P0-10, one function and one parameter drop their unit: Done, #14, and #12 for the
  parameter, which left with its function.
- P0-11, a register window is a bare pair in two places: Done, #12.
- P0-12, a malformed property is counted as skipped, inside `Ok`: Done, #12 and #14.
- P1-1, a plan from a tree covers the SYS domain alone: Done, #14.
- P1-2, 18 of 23 public functions appear in no example: Done, #19.
- P1-3, the package leaves out the changelog and the patches the README points at: Done, #19.
- P1-4, `BringUpReport` has no `PartialEq`, and `Step` no `Hash`: Done, #12 and #14.
- P1-5, `with_transmit_parent` takes any always-on step: Done, #19.
- P2-1, seven of 390 identifiers are public: Will not fix (ruled 2026-12-08), provisional: an addition after 0.1.0.
- P2-2, no step gates a clock or asserts a reset: Will not fix (ruled 2026-12-08), provisional: an addition after 0.1.0.
- P2-3, no attribute states that the crate has no `unsafe`: Done, #19.
- P2-4, rates are bare `u64`s: Will not fix (ruled 2026-12-08), provisional: an addition after 0.1.0.
- P2-5, the rate arithmetic covers one chain: Will not fix (ruled 2026-12-08), provisional: an addition after 0.1.0.

## Open decisions

None. [The door list](#one-way-doors) gives each door's status.

## Goal

A stranger with a JH7110 board picks this crate over porting Linux's two drivers. A plan cannot
run against the wrong domain, a swapped property does not compile, a bad tree is a refusal with a
cause, and the crate publishes no report of a walk it does not perform.

## What the review read and ran

[The appendix](1212-jh7110-clock-and-reset-release-review/what-was-checked.md) holds the files,
the commands, the probe behind three findings and the comparators.
[A second appendix](1212-jh7110-clock-and-reset-release-review/api-guidelines.md) marks the 54
guideline items.

## Prior art

Measured on crates.io on 2026-12-01 (UTC). A stranger wants a device on a JH7110 board
out of reset with its clocks running, with no operating system. No crate for this chip draws
10,000 downloads in 90 days, so Linux's and OpenBSD's drivers set the bar.

| crate or system | role | version read | total | 90 days | reverse dependencies | version read released |
|---|---|---|---|---|---|---|
| `jh71xx-pac` | ranked 1: the same registers, typed, no logic | 0.11.1 | 27,389 | 893 | 1 | 2025-03-04 |
| `jh71xx-hal` | ranked 2: the same chip, owns the registers (`clocks`, `pll`) | 0.7.2 | 15,452 | 805 | 2 | 2025-03-23 |
| `starfive-jh7110-dwmmc` | measured, not read: the same chip's card controller | 0.1.8 | 1,165 | 535 | 1 | 2026-09-09 |
| `axplat-riscv64-visionfive2` | measured, not read: the same board's platform layer | 0.1.4 | 9,003 | 368 | 0 | 2026-05-22 |
| `fugit` | integration: typed rates (`HertzU32`, `HertzU64`) | 0.6.0 | 6,978,513 | 1,500,612 | 155 | 2026-09-07 |
| OpenBSD `sys/arch/riscv64/dev/stfclock.c` | outside Rust | revision 1.15 | | | | |
| Linux `drivers/clk/starfive/clk-starfive-jh71x0.c`, `drivers/reset/starfive/reset-starfive-jh71x0.c` (read for behavior only) | outside Rust | v6.12 | | | | |

The two `jh71xx` crates are GPL-3.0-only; the review read them for their interface shape only.

### What `jh7110_clock_and_reset` does better

- Than `jh71xx-hal`: it brings a device up. `Clocks` there has nine methods, which select root
  clocks and one reset, and none for a peripheral. This crate reads both device trees, has no
  dependency and a permissive license.
- Than `jh71xx-pac`: it knows the order. The access crate names every field and no sequence.
- Than Linux v6.12: a model checker proves that every fixed plan enables its clocks before it
  releases a reset. Linux leaves that order to each consumer driver.
- Than OpenBSD: a plan is data a host test asserts on, and a specifier the crate does not
  recognize is counted and never written.
- Than every comparator: ten proofs, each with a failing patch, and every number cited to a pinned commit.

## The items

Effort is S (half a day), M (a day or two) or L (longer). An item is P0 here when it changes a
type, an argument list or a name that 0.1.0 would publish.

### P0: the 0.1.0 interface

#### P0-1. Register offsets are `u64`

Verified in source.
`ResetBit::assert_offset` and `status_offset`, `Domain::reset_assert` and `reset_status`, and the
answer of `Domain::clock_offset` are `u64`. The largest is `0x314`. Linux adds a plain integer to
`priv->base`.
Change: `u32` for the five; a base physical address stays `u64`. Door: one-way (D1). Effort: S.

#### P0-2. A plan does not name its domain, and its identifiers are bare `u32`s

Verified in source and by a run.
A plan is `&[Step]`, and `Step::EnableClock(u32)` and `Step::DeassertReset(u32)` hold an index
into a domain the plan does not name. `ENTROPY_BRING_UP` belongs to `SYSTEM_TOP_GROUP`, and its
clocks 15 and 16 are also clocks of `SYSTEM`: `SYSTEM.clock_offset(15)` answers `Some(60)`. A
caller who walks the plan against the wrong domain enables two other clocks, and nothing
refuses. `clock_offset`'s doc says a caller holding an identifier from the wrong domain gets
nothing, which holds only past the bound. `gmac0` needs a parent step and two plans, over two
domains, in an order the docs give in prose. A Linux consumer names provider and identifier
together, as the `<&aoncrg JH7110_AONCLK_GMAC0_TX>` of the board file the crate quotes, and
`jh71xx-pac` has a typed accessor for each domain's registers.
Change: a plan type that holds its domain beside its steps, so a device is a slice of plans in
order, and a newtype each for a clock and a reset identifier. Door: one-way (D2). Effort: M.

#### P0-3. `clocks` and `resets` are adjacent arguments of one type

Verified by a run.
`DevicePlan::from_specifiers(clocks, resets, provider)` takes two `Option<&[u8]>`, and
`PowerManagementChipBus::from_nodes` four in a row. Swapped, they compile. Mainline's `syscrg`
node is both the clock and the reset provider, with one cell for each, so the check on the
provider passes either way. A probe that swaps I2C5's two properties gets `[EnableClock(81)]`:
the reset's number as a clock, and the clock skipped.
Change: one argument, a struct of named properties with a provisional name. Door: one-way (D3).
Effort: S.

#### P0-4. A plan from a tree has a fixed capacity and reports truncation as a flag

Verified in source.
`DevicePlan` and `PowerManagementChipBus` each hold four steps, the public constants
`MAXIMUM_DEVICE_STEPS` and `MAXIMUM_POWER_MANAGEMENT_CHIP_BUS_STEPS`. A node that names more gets
`Ok` with `truncated` set, and `plan()` returns the first four. A node with five clocks and one
reset gets four clocks and no reset step. A caller that does not read the flag brings a device half
up. Rule 1 of §329 (one error convention for the library crates) makes
what the input decides a refusal. The crate's own plan for a PCI Express port has nine steps, so
that port's node cannot go through `from_specifiers`.
Change: an iterator over a node's specifiers that yields a `Result` for each. It holds no array, so
it has no capacity and no truncation, and it copies nothing. D4 says what it yields for another
provider's specifier. Door: one-way (D4). Effort: M.

#### P0-5. Two refusals arrive inside `Ok` and `None`

Verified in source.
`gmac0_transmit_parent` returns `Result<TransmitParent, E>`, where `E` is the caller's lookup
error, and the crate's own refusal is the unit variant `TransmitParent::Refused` inside `Ok`. It
stands for five causes. `WindowLocation::from_regions` answers `None` for four. Rules 1
and 5 of §329 ask for a `Result` and a variant for each cause. §329's own survey read rule 1 as
not reaching this crate; this reading, at `1606151b`, differs. The crate has no error type.
Change: an error type generic over the lookup's error, which rule 9 covers, with a variant for
each cause and the lookup's error as `source`. `gmac0_transmit_parent` returns
`Result<Option<Step>, _>`. Door: one-way (D5). Effort: M.

#### P0-6. `BringUpReport` is the result of a walk the crate does not contain

Verified in source.
No function takes or returns a `BringUpReport`. The README tells the caller to walk a plan, in
one paragraph of prose, and to keep the words before and after in the report. So a caller starts
from `Default`, fills 16 public fields by hand, and asks three methods to judge its own
bookkeeping. The report holds four clocks and the last reset. The walk's prior art is in
[the appendix](1212-jh7110-clock-and-reset-release-review/later-items.md#p0-6-prior-art).
Change: `BringUpReport` and `MAXIMUM_RECORDED_CLOCKS` leave the 0.1.0 interface. The walk gets its
own milestone (D6). Door:
one-way (D6). Effort: S.

#### P0-7. A clock word is a bare `u32`, and its setters mask what does not fit

Verified in source and by a run.
`with_parent`, `with_divider`, `clock_divider` and `is_clock_enabled` are free functions over a
`u32`, and `is_deasserted` takes another. A reset status word passed to `is_clock_enabled`
compiles. `with_parent(0, 17)` equals `with_parent(0, 1)`: a parent too wide for the field
selects another parent, and `with_divider` drops high bits the same way. No function sets the
enable bit; the caller writes `| CLOCK_ENABLE`. `jh71xx-pac` has a type for each clock register.
Block 1150's D3 recommends a newtype for each status register of `jh7110_entropy`.
Change: a newtype over the clock word, with a provisional name, whose methods read the enable bit
and the divider, set the enable bit, and refuse a parent or a divider wider than its field. Door:
one-way (D7). Effort: S.

#### P0-8. The crate carries an I2C controller's timing and another chip's register

Verified in source.
`StandardMode` and `standard_mode_100_kilohertz` compute the count registers of a DesignWare I2C
controller. `POWER_MANAGEMENT_CHIP_RESET_REGISTER` and `POWER_MANAGEMENT_CHIP_RESET_BIT` belong to
the AXP15060, a chip on the board. Neither is a clock or a reset of the JH7110. The package
decided that the VisionFive 2 board items stay in the chip crate, and the README names them as
one board's facts. Linux keeps the timing in its `i2c-designware` driver, OpenBSD in `dwiic`, and
`jh71xx-hal` in an `i2c` module apart from `clocks`. A second user of the same I2C controller
would import a clock crate for its bus timing. A published item cannot leave.
Change: the two timing items, the two register constants, the two AXP15060 compatibles with
their array, and `PowerManagementChipBus` with its step bound leave the 0.1.0 interface. The bus
plan and the rate chain stay. Door: one-way (D8). Effort: S.

#### P0-9. Six public structs are exhaustive

Verified in source.
`ResetBit`, `Domain`, `WindowSpelling`, `RegisterWindow`, `StandardMode` and
`InterIntegratedCircuitClockWords` have public fields and no `#[non_exhaustive]`. The package
marked six other types as the restrictive option. `RegisterWindow::spellings` is a
`[WindowSpelling; 3]`, so a fourth spelling of a window changes a public type.
Change: `#[non_exhaustive]` on `ResetBit`, `WindowSpelling` and `RegisterWindow`, and the
spellings as a slice. `Domain` gets private fields and a `const` constructor, so a caller can still
describe a fourth domain.
Door: one-way (D9). Effort: S.

#### P0-10. One function and one parameter drop their unit

Verified in source.
`inter_integrated_circuit_5_clock_frequency` returns hertz, and
`standard_mode_100_kilohertz` takes `clock_frequency`. The naming rules end a quantity's name
with its unit, and the crate's other rate names do: `advanced_extensible_interface_configuration_0_hertz`,
`parent_hertz` and `want_hertz`. The architect ratified the function's name on 2026-11-06 (UTC),
three days after the units rule.
Change: `inter_integrated_circuit_5_clock_hertz` and the parameter `clock_hertz`. Door: one-way
(D10). Effort: S.

#### P0-11. A register window is a bare pair in two places

Verified in source.
`PowerManagementChipBus::controller_physical_window` is `Option<(u64, u64)>`, and
`WindowLocation::from_regions` takes `&[(u64, u64)]`. Each pair is a base and a size, and a caller
can swap them. `WindowLocation` names the same two numbers `base_physical_address` and
`size_bytes`.
Change: one small type with those two fields, in both places. Door: one-way (D11). Effort: S.

#### P0-12. A malformed property is counted as skipped, inside `Ok`

Verified in source.
The walk reads a property in strides of eight bytes and counts a short tail as skipped. A
`clocks` property of 7 bytes returns `Ok`, an empty plan and `skipped = 1`, the answer a well-formed
specifier of another provider gets. Rule 1 of §329 makes what the input decides a refusal.
Change: the iterator of P0-4 yields an error for a malformed specifier. Door: one-way (D4, its
refusal half). Effort: S.

### P1 and P2

The P1 and P2 items are in
[the appendix](1212-jh7110-clock-and-reset-release-review/later-items.md). Each is a two-way
fix or addition.

### Measured performance

Not run: the interface does not shape performance. Each public function is constant
arithmetic over one word or a walk of at most nine steps, and a caller runs it once for each
device while the machine boots. A register store and the wait for a reset status bit take longer
than the decode by orders of magnitude.

## One-way doors

- D1, the offset width (P0-1). Ruled 2026-12-01 (UTC): `u32` for every register offset in
  partsfoundry.
- D2, a plan and its domain (P0-2). Ruled 2026-12-02 (UTC): option B in generic form. Marker types
  parameterize `ClockId`, `ResetId`, `Step`, `Plan` and `Domain`, so the compiler checks. OpenBSD's
  `stfclock.c` and `ofw_clock.c` pair a provider with an index at run time. Ruled 2026-12-03 (UTC):
  the window types carry the domain too. `RegisterWindow<D>` and `WindowLocation<D>` name it, and
  `WindowSpelling` and `PhysicalRegion` stay plain. `Domain<D>` answers a word's physical address
  for a location of its own domain, and refuses one outside it. The four rate-chain clocks are
  `ClockId<System>`. Built by partsfoundry/jh7110_clock_and_reset#17
  (`9df12302a2b3`), pinned at `nifeos/nife@dda186063` (nifeos/nife#4481). Provisional, by the
  maintainer on 2026-12-02 (UTC), until the first publish: no function runs a plan, and the walk
  yields a clock id with no gate.
- D3, the property arguments (P0-3). Ruled 2026-12-08 (UTC): option D. `DeviceProperties` is a
  `#[non_exhaustive]` struct with private fields, built by
  `DeviceProperties::new().with_clocks(..).with_resets(..)` and read by `const fn` accessors. It
  replaces the ruling of 2026-12-02 (UTC).
- D4, a plan from a tree (P0-4, P0-12). That a malformed specifier is a refusal is ruled by rule 1
  of §329. Shape ruled 2026-12-02 (UTC): option A, amended. The
  iterator's `Result` holds a step or another provider's specifier, and `validate` answers the first
  error before the caller acts. Ruled 2026-12-03 (UTC): the item, `DeviceSpecifier`, is
  `#[non_exhaustive]`, and a caller's catch-all arm refuses. Built by #17.
- D5, the error type (P0-5). Ruled by §329, rules 1, 5 and 9: one error enum for the crate, generic
  over the lookup's error.
- D6, the walk and its report (P0-6). Ruled 2026-12-08 (UTC): option B, confirming the ruling of
  2026-12-02. `BringUpReport` and `MAXIMUM_RECORDED_CLOCKS` stay out, and 0.1.0 ships the plan only.
  The crate is not best in class until it carries out the plan itself. So the walk gets its own
  milestone, [milestone 1231 (`jh7110_clock_and_reset` carries out a bring-up
  plan)](1231-jh7110-clock-and-reset-carries-out-a-bring-up-plan.md), and the first publish waits for it.
- D7, the clock word (P0-7). Ruled 2026-12-08 (UTC): option A. `ClockWord` stays a newtype whose
  `with_parent` and `with_divider` refuse a value wider than its field.
- D8, the board items (P0-8). Ruled 2026-12-08 (UTC): option A, confirming the ruling
  of 2026-12-02. The I2C timing items, the AXP15060 register, bit and compatibles, and
  `PowerManagementChipBus` stay out.
- D9, which structs can grow (P0-9). Provisional, by the maintainer on 2026-12-02 (UTC):
  `#[non_exhaustive]` on the three the crate builds, a slice of spellings, and private fields with
  a `const` constructor for `Domain`. Ruled 2026-12-03 (UTC), built by
  #17: `Gmac0BringUp` has private fields and one method that adds the board's transmit parent.
  Its steps are an iterator of `Gmac0Step`, which stays exhaustive because the port's steps span
  exactly two domains.
- D10, the unit in two names (P0-10). Ruled 2026-12-02 (UTC):
  `inter_integrated_circuit_5_clock_hertz` and `clock_hertz`.
- D11, the window pair (P0-11). Ruled 2026-12-08 (UTC): option A, confirming the ruling
  of 2026-12-02. `PhysicalRegion` stays as built, with public `base_physical_address` and
  `size_bytes` fields that the caller builds.

[An appendix](1212-jh7110-clock-and-reset-release-review/provisional-names.md) lists the names these
changes add.

## Names

Ratified 2026-12-09 (UTC), as built: every name the changes of D1 to D11 and P1-5 added, except the
ones below. [The appendix](1212-jh7110-clock-and-reset-release-review/provisional-names.md) lists
them. The names round of the bring-up walk is in
[milestone 1231](1231-jh7110-clock-and-reset-carries-out-a-bring-up-plan.md#names).

Ruled 2026-12-09 (UTC):

- `ResetBitPhysicalAddress` is `ResetBitPhysicalAddresses`, and `Domain::reset_bit_physical_address`
  is `reset_bit_physical_addresses`; the fields stay.
- `Error::NoRegisterEntries` is `RegisterEntriesAbsent`.
- Every public field named `phandle` is `pointer_handle`, with `#[doc(alias = "phandle")]`, and the
  `id` field of `Error::TransmitParentNotAnInput` is `clock`.
- The constant `GMAC0_TRANSMIT_PARENT_REDUCED_MEDIA_INDEPENDENT_INTERFACE_RTX`, ratified 2026-11-26
  (UTC), is withdrawn. `TransmitParent::ReducedMediaIndependentInterfaceRtx` is the one name.

Built in partsfoundry/jh7110_clock_and_reset#27 (`v0.1.0-pre.5`).

## Evidence for the shared decisions

[The appendix](1212-jh7110-clock-and-reset-release-review/shared-decisions.md) gives this crate's evidence for each
shared decision.

## Follow-on

- **Recorded.** The provisional doors and the names round.
- **Milestone 1231.** The walk, which the first publish waits for.

## Done when

The review is done once its P0 and P1 items read Done or Will not fix,
D1 to D11 have rulings, the names round has ratified its new names, and
`script/review-status` lists BUILT.

## BUGS

- The review ran nothing on a board, read `fugit` for the names of its rate types alone, and skipped `docs/`.

## Index row

The release review of `jh7110_clock_and_reset` against five crates, Linux and OpenBSD. Twelve
interface changes come before the first published version: a plan that names its domain, named
property arguments, refusals as a `Result`, and no report of a walk the crate does not perform.
Every door has a ruling.
