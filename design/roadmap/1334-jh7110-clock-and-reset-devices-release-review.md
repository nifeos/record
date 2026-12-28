---
status: BUILT
raised: 2026-12-24
built: 2026-12-26
delivered_by: partsfoundry/jh7110_clock_and_reset#70
milestone_dependencies: 1129, 1330
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1334. `jh7110_clock_and_reset_devices`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/jh7110_clock_and_reset_devices` at commit
`bab9ea65e496d6f8713de15735be37a4f1534dfb`, version 0.1.0-pre.1, under milestone 1129 (the combine
review: each crate's interface against the best in its space), whose
[block](1129-crate-interfaces-best-in-class.md) sets its form. The baseline is milestone 1330
(`jh7110_clock_and_reset_devices`: what an outside maintainer would fix before its first release),
[its block](1330-jh7110-clock-and-reset-devices-outside-review.md), and the cleared package
[`notes/crate-reviews/jh7110-clock-and-reset-devices.md`](../../notes/crate-reviews/jh7110-clock-and-reset-devices.md).
The package, the eight-device table, the 35 Kani harnesses and the four rulings of 1330 stay
closed. The review adds no P0 item, reopens no ratified name, and proposes only two-way changes in
its findings; the fold into `jh7110_clock_and_reset` is its one one-way door, ruled 2026-12-24
(UTC).

Reuse: the prior-art table below and the outside review's reading of the register rows and the
bare-metal drivers.

## The combine question

Ruled 2026-12-24 (UTC) on
[nifeos/record#832](https://github.com/nifeos/record/pull/832#issuecomment-8042867999): option A,
the crate folds into `jh7110_clock_and_reset` and does not publish on its own. The crate's public
interface is a layer over that crate: `Part` holds `Plan`, `Device::rated_clock` holds
`ClockId<System>`, `Part::FirstEthernetPort` holds `Gmac0BringUp`, and three plan constants have
type `Plan`. Five of its eight device plans are already that crate's constants, and
`Device::bring_up` and `Device::set_rate` call its walk and its rate arithmetic. A stranger who
wants the `gmac1`, audio converter or direct memory access plan finds it only here, and a stranger
who wants the table by register base finds it only here too. The fold puts the table and the three
plans in one crate and takes the 0.x dependency out of the public signatures. The fold landed in
[partsfoundry/jh7110_clock_and_reset#70](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/70).
The ruling of 2026-12-24 21:18 UTC on
[partsfoundry/jh7110_clock_and_reset#70](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/70#issuecomment-8046637233)
settles the board setting, the register traits and the counts. Both register traits stay,
`RegisterAccess<D>` and `Registers`, joined by blanket implementations. `Counts` holds `usize`
count fields, and `BringUpError` keeps its counts in a private field read by a `counts()` method.
The crate has no built-in Ethernet transmit parent, so the caller states one for each port. The
ruling of 2026-12-27 (UTC) on
[partsfoundry/jh7110_clock_and_reset#73](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/73#issuecomment-8127340382)
settles the walk: `Device::bring_up` stops at its first failure, as the plan walks do, so the fold
keeps one walk rule. The stopping rule lands in
[partsfoundry/jh7110_clock_and_reset#80](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/80).

## Finding status

Each line reads against the combined crate's `main`.

- P1-1, the value types derive no `Hash`: Done,
  [partsfoundry/jh7110_clock_and_reset#70](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/70).
- P1-2, the crate page and the public items have no example: Done,
  [partsfoundry/jh7110_clock_and_reset#70](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/70).
- P1-3, the package names the repository's own files: Will not fix: ruled 2026-12-24; the fold resolves it, since `jh7110_clock_and_reset`'s manifest carries `documentation` and `include`.
- P1-4, `poll_limit` drops the limit's name and count, and `most_hertz` drops the limit's name: Done,
  [partsfoundry/jh7110_clock_and_reset#70](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/70).
- P2-1, types of another 0.x crate appear in signatures: Will not fix: ruled 2026-12-24; the fold removes the crate boundary, so no 0.x dependency crosses it.
- P2-2, rates are bare `u64` hertz: Done,
  [partsfoundry/jh7110_clock_and_reset#70](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/70); the crate keeps bare `u64` hertz and its `BUGS` says so.
- P2-3, the lock file pins 0.1.0 while the README names 0.1.1: Will not fix: ruled 2026-12-24; the fold moves the code into `jh7110_clock_and_reset` and the lock file's pin goes away.
- P2-4, the combined walk's clocks-before-resets order has no Kani harness: Done,
  [partsfoundry/jh7110_clock_and_reset#70](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/70).

## Open decisions

None. The combine question is ruled: the crate folds into `jh7110_clock_and_reset` (ruled
2026-12-24 UTC), and P1-3, P2-1 and P2-3 read Will not fix under it.

## Goal

A stranger with a JH7110 board picks one crate for the chip's clocks and resets: the eight-device
table keyed by register base, the plans, the walks and the rates in `jh7110_clock_and_reset`. The
crate's `Device::at` finds a block by the base its tree gives, brings it up with `Registers` over
the caller's windows, reads its clocks and resets, and sets its rated clock's rate, with no
`unsafe` and no allocation.

## What the review read and ran

[The appendix](1334-jh7110-clock-and-reset-devices-release-review/what-was-checked.md) lists the
files, commands, comparators and the comparison on each axis.
[The guidelines table](1334-jh7110-clock-and-reset-devices-release-review/api-guidelines.md) marks
the 54 items.

## Prior art

Measured from the crates.io API on 2026-12-24 (UTC). A stranger wants the clocks and resets of a
JH7110 device out of reset, keyed by its register base, in a bare-metal program. No Rust crate
answers by register base, and none but the dependency holds bring-up plans for more than one
device, so the dependency and the systems outside Rust set the bar. The two `jh71xx` crates are
GPL-3.0-only and the review read them for their interface shape only.

| crate or system | role | version read | total | 90 days | reverse dependencies | version read released |
|---|---|---|---|---|---|---|
| `jh7110_clock_and_reset` | ranked 1: the dependency and the same chip's clock and reset logic | 0.1.1 | 32,274 | 32,274 | 1 | 2026-12-15 |
| `jh71xx-pac` | ranked 2: the same chip's typed registers, no logic | 0.11.1 | 27,830 | 1,234 | 1 | 2025-03-04 |
| `jh71xx-hal` | ranked 3: the same chip's HAL, with clocks and PLL setup | 0.7.2 | 15,862 | 1,142 | 2 | 2025-03-23 |
| `starfive-jh7110-dwmmc` | neighbor: the same chip's card controller, measured and not read | 0.1.8 | 1,397 | 536 | 1 | 2026-09-09 |
| `axplat-riscv64-visionfive2` | neighbor: the same board's platform layer, measured and not read | 0.1.4 | 9,130 | 423 | 0 | 2026-05-22 |
| `fugit` | integration: typed rates (`HertzU32`, `HertzU64`), measured and not read | 0.6.0 | 7,430,685 | 1,711,675 | 156 | 2026-09-07 |
| `embedded-hal` | integration: measured, no clock or reset trait | 1.0.0 | 44,973,114 | 12,080,950 | 1,936 | 2024-01-09 |
| Linux `drivers/clk/starfive/` and `drivers/reset/starfive/` | outside Rust: the chip's drivers | v7.4 | | | | |
| NetBSD `sys/arch/riscv/starfive/jh7110_clkc.c` | outside Rust: the chip's BSD driver | commit `9a62250b4c30` | | | | |
| OpenBSD `sys/arch/riscv64/dev/stfclock.c` | outside Rust: the chip's BSD driver | commit `67bfa48e18f3` | | | | |

`jh7110_clock_and_reset_devices` is not on crates.io; the API answers that it does not exist. The
dependency's 90-day figure equals its total because it published on 2026-12-15 (UTC).

### What `jh7110_clock_and_reset_devices` does better

- Than `jh7110_clock_and_reset`: it answers by the device tree's register base, with one `Device`
  per block and the combined walk across the three domains. The dependency has plans for five of
  the eight devices and no lookup by base.
- Than `jh71xx-pac`: it decides the plans, the order, the waits and the rates, and its license is
  permissive where `jh71xx-pac` is GPL-3.0-only.
- Than `jh71xx-hal`: it brings a named device up and proves the store bounds, lookups and rates
  with Kani; `jh71xx-hal` owns the registers and has no per-device bring-up.
- Than Linux v7.4, NetBSD and OpenBSD: it is a reusable `no_std` library with plans as data,
  proofs and no `unsafe`; the kernel drivers map the windows and write the registers themselves.
- Than every comparator: it gives the caller a `Registers` trait over all windows.

The overlap with `jh7110_clock_and_reset` is why the crate folds into it. [The combine
question](#the-combine-question) gives the reasoning.

## The items

Effort is S (half a day), M (a day or two) or L (longer). The crate has not published, so every
item here is two-way. P1 items land before the fold or the release; P2 items may follow. Each P2
that the fold resolves says so.

### P1: before the fold or the release

#### P1-1. The value types derive no `Hash`

Verified in source (C-COMMON-TRAITS).
`WindowName`, `Part`, `Device`, `Counts`, `BringUpError`, `Error` and `Rate` derive `Debug`,
`Clone`, `Copy`, `PartialEq` and `Eq` and no `Hash`. Every field they hold is `Hash` in the
dependency: `ClockId`, `ResetId`, `Plan`, `Gmac0BringUp` and `Step` all implement it. The
[release review of 1332](1332-jh7110-watchdog-release-review.md) proposed the same change (P1-3), and
so did [1212](1212-jh7110-clock-and-reset-release-review.md) (P1-4) and
[1333](1333-jh7110-audio-output-release-review.md) (P1-1). A host test cannot put a `WindowName`
in a map key without it.
Change: derive `Hash` on the seven types. Door: two-way, because the impls are additive. Effort:
S.

#### P1-2. The crate page and the public items have no example

Verified in source (C-CRATE-DOC, C-EXAMPLE, C-QUESTION-MARK).
The crate page in `src/lib.rs` has the overview and `BUGS` and no example. The README's two
examples run as doctests through a `#[cfg(doctest)]` item, so docs.rs does not show them, and no
public item has an `# Examples` section. The README examples call `expect` and `expect_err`, and
no example uses `?`. The [release review of 1332](1332-jh7110-watchdog-release-review.md) P1-2 and
1333 P1-2 found the same two shapes.
Change: put a worked example on the crate page, and show `?` in an example that returns a
`Result`. Add one example on each public entry point a caller starts from: `Device::at`,
`Device::is_served_by`, `Device::clock`, `Device::reset`, `Device::bring_up`, `Device::read_clock`,
`Device::read_reset` and `Device::set_rate`, the `Rate` accessors and the `Registers` methods.
Door: two-way. Effort: S.

#### P1-3. The package names the repository's own files

Verified by a run (C-METADATA).
`cargo package --list --allow-dirty` names 80 files, among them `.githooks/`, `.github/`,
`CODEOWNERS`, `CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `docs/` and
`rustfmt.toml`. The manifest has no `include` list and no `documentation` key. The
[release review of 1332](1332-jh7110-watchdog-release-review.md) P1-1 and 1333 P1-3 found the
same gap.
Change: none on a standalone package. The fold resolves it (ruled 2026-12-24 UTC):
`jh7110_clock_and_reset`'s manifest already carries `documentation` and an `include` list, and no
standalone package publishes. Door: two-way. Effort: S.

#### P1-4. `poll_limit` and `most_hertz` drop the limit's name

Verified in source (the naming rule for limits and counts).
`Device::bring_up` takes `poll_limit: u32` and passes `poll_limit.max(1)` to the dependency's
`maximum_status_reads` parameter. `Device::set_rate` takes `most_hertz: u64`.
[design/naming.md](../naming.md) opens a limit `MAXIMUM_` or `MINIMUM_` and names a count for the
things counted; the dependency names the same bound `maximum_status_reads`, and the estate writes
`maximum_reset_after_seconds` for a limit of seconds. A parameter rename is no part of a Rust
signature. partsfoundry/jh7110_clock_and_reset_devices#49 closed unmerged on 2026-12-24 (UTC) with
no name ratified; P1-4 goes to the combined crate's names round. Change: `maximum_status_reads`
and `maximum_hertz` in the signature, the documentation and the tests. Door: two-way. Effort: XS.

### P2: may follow

The P2 items are in
[the appendix](1334-jh7110-clock-and-reset-devices-release-review/later-items.md). Each is a
two-way fix or addition, and the fold resolves the first and third.

### Measured performance

Not run: the interface does not shape performance. Each public method touches at most eight words
and walks a plan of at most nine steps once at boot. The crate allocates nothing and does no I/O,
and the dependency's rate arithmetic is constant arithmetic over words the caller reads.

## One-way doors

- The combine question. Ruled 2026-12-24 (UTC) on
  [nifeos/record#832](https://github.com/nifeos/record/pull/832#issuecomment-8042867999): option
  A, the crate folds into `jh7110_clock_and_reset`. The fold is one-way at publish, because it
  adds public items to an interface already on crates.io. It meets four earlier rulings. The
  ruling of 2026-12-24 21:18 UTC settles the board setting and the register traits, and the ruling
  of 2026-12-27 (UTC) on
  [partsfoundry/jh7110_clock_and_reset#73](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/73#issuecomment-8127340382)
  settles the walk.
  - The crate moved to its own repository (ruled 2026-12-10 UTC), so the fold returns its contents
    to `jh7110_clock_and_reset`.
  - D8 of [1212](1212-jh7110-clock-and-reset-release-review.md#one-way-doors) keeps board items
    out of that crate. The device table's `gmac0` row applies the v1.3B board's transmit parent,
    and `GMAC1_BRING_UP` selects that board's transmit parent for `gmac1`. The ruling of
    2026-12-24 21:18 UTC gives the crate no built-in Ethernet transmit parent, and the caller
    states it for each port.
  - D1 of [1231](1231-jh7110-clock-and-reset-carries-out-a-bring-up-plan.md#decisions) gives
    `RegisterAccess<D>` as that crate's register trait. Decision 2 of 1330 gives `Registers` as
    this crate's. The ruling of 2026-12-24 21:18 UTC keeps both, joined by blanket implementations.
  - D4 of [1231](1231-jh7110-clock-and-reset-carries-out-a-bring-up-plan.md#decisions) stops a walk
    at the first failure, and the ruling of 2026-12-27 (UTC) on
    [partsfoundry/jh7110_clock_and_reset#73](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/73#issuecomment-8127340382)
    makes Decision 4 of 1330 stop `Device::bring_up` at its first failure too. The fold keeps one
    walk rule, and the change lands in
    [partsfoundry/jh7110_clock_and_reset#80](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/80).
- None other: every other change this review proposes is two-way.

## Names

The five names `Registers`, `is_held`, `read`, `write` and `WindowName` stand ratified by
Decision 2 of the [outside review](1330-jh7110-clock-and-reset-devices-outside-review.md#decision-2-the-methods-and-signatures-of-windows).
No later naming rule reopens one. Two module names stand ratified by the standing rule of
2026-11-20 (UTC). The combined crate's names round,
[partsfoundry/jh7110_clock_and_reset#71](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/71),
holds the rulings of 2026-12-26 (UTC) that settle the crate's other names, including `Error`,
`BringUpError` and the `Rate` accessors, and tracks applying them.
The review adds no public name; it renames two parameters, `poll_limit` to
`maximum_status_reads` and `most_hertz` to `maximum_hertz` (P1-4).
[The appendix](1334-jh7110-clock-and-reset-devices-release-review/provisional-names.md) lists them
and records the state of the names round.

## Evidence for the shared decisions

[The appendix](1334-jh7110-clock-and-reset-devices-release-review/shared-decisions.md) gives this
crate's evidence for each shared decision.

## Follow-on

- **Done.** P1-1, P1-2, P1-4, P2-2 and P2-4 are built in
  [partsfoundry/jh7110_clock_and_reset#70](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/70),
  which lands the fold; P1-3, P2-1 and P2-3 read Will not fix under it.
- **Recorded.** The crate folds into `jh7110_clock_and_reset` (ruled 2026-12-24 UTC) and does not
  publish on its own.
  [partsfoundry/jh7110_clock_and_reset#71](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/71)
  holds the rulings of 2026-12-26 (UTC) on the combined crate's names and tracks applying them,
  and the next release
  ([partsfoundry/jh7110_clock_and_reset#73](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/73))
  carries the fold and the names. The devices crate keeps `publish = false` and cuts no tag.
- **Recorded.** The fold issue
  [partsfoundry/jh7110_clock_and_reset#69](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/69)
  closed on the fold, and its follow-up
  [nifeos/nife#5267](https://github.com/nifeos/nife/issues/5267) moves nife's consumers to
  `jh7110_clock_and_reset` by version after the next release.
- **Recorded.** The walk rule, ruled 2026-12-27 (UTC) on
  [partsfoundry/jh7110_clock_and_reset#73](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/73#issuecomment-8127340382):
  `Device::bring_up` stops at its first failure, and the change lands in
  [partsfoundry/jh7110_clock_and_reset#80](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/80).

## Done when

The review closes once its P1 items read Done or Will not fix, the fold is built, and
`script/review-status --check` passes with this block BUILT. The names round is the combined
crate's, and [Follow-on](#follow-on) lists it.

## BUGS

- The review ran no Kani, mutation run, fuzz run, bare-metal build or board, and read the crate at
  `bab9ea6` (0.1.0-pre.1), not a published archive.
- The dependency in the lock file is 0.1.0, while the README and the prior-art table read 0.1.1;
  P2-3 records the gap.
- The review did not re-read FreeBSD's four drivers at `f5f924e`; it reuses 1330's reading of
  them.
- The crates.io figures are a point reading and will drift.

## Index row

The release review of `jh7110_clock_and_reset_devices` against `jh7110_clock_and_reset` 0.1.1,
`jh71xx-pac` 0.11.1, `jh71xx-hal` 0.7.2, Linux v7.4, NetBSD and OpenBSD, with two neighbors and
two integration crates in the table. The crate folds into `jh7110_clock_and_reset` (ruled
2026-12-24 UTC), because its interface is a layer over that crate and five of its eight plans are
already there. The block has four P1 items and four P2 items; five read Done by
[partsfoundry/jh7110_clock_and_reset#70](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/70)
and three read Will not fix under the fold. Every change is two-way except the fold, which is
ruled; the block reads BUILT, and both walks stop at the first failure under the ruling of
2026-12-27 (UTC) on [partsfoundry/jh7110_clock_and_reset#73](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/73#issuecomment-8127340382).
