---
status: BUILT
raised: 2026-12-20
built: 2026-12-24
delivered_by: partsfoundry/jh7110_clock_and_reset_devices#31, partsfoundry/jh7110_clock_and_reset_devices#32, partsfoundry/jh7110_clock_and_reset_devices#34, partsfoundry/jh7110_clock_and_reset_devices#40, partsfoundry/jh7110_clock_and_reset_devices#41, partsfoundry/jh7110_clock_and_reset_devices#45, partsfoundry/jh7110_clock_and_reset_devices#46, partsfoundry/jh7110_clock_and_reset_devices#47, partsfoundry/jh7110_clock_and_reset_devices#48
milestone_dependencies: 857
decision_dependencies: 329
machine_requirements: none for the items; a VisionFive 2 for the board bring-ups the review leaves open
specific_machine: none
needs_person: yes
---
# 1330. `jh7110_clock_and_reset_devices`: what an outside maintainer would fix before its first release

An outside review of step 11a of [the crate move](../../notes/crate-move.md) (run the outside
review), read-only on `partsfoundry/jh7110_clock_and_reset_devices` at `79cd15c`, where `check` and
`proofs` are green. The review changed nothing there. Items 1 to 3 had already merged there when
it ran, and [Finding status](#finding-status) says where each stands.

The baseline is [the review package](../../notes/crate-reviews/jh7110-clock-and-reset-devices.md).
The review reopens none of what it settles. The wire-word answer stays with the clock and reset
server in nife, so the crate carries no wire format (decided provisionally 2026-12-12 UTC,
nifeos/nife#4794). Each device's plan is a constant, not the device tree's `clocks` and `resets`.

Reuse: the template `partsfoundry/crate-workflows` at v35 (`17ebcb54a2e5`, after item 1), its
`standalone.py`, Kani 0.68.0, cargo-mutants, and the crate's own harnesses and host tests. No new
tool.

## Goal

A stranger who finds `jh7110_clock_and_reset_devices` sees in one screen which eight devices it
serves and what clocks and resets each needs, and can build, test and prove the crate from its
README. The table's eight devices match the JH7110 technical reference and the Linux v7.4 binding
headers, and the crate keeps every store inside the device's own words.

## What was checked, and how

- The review read the crate at `79cd15c`, the commit its brief named, which was `main` on
  2026-12-20. When it ran, `main` was `d034eb8`, with items 1 to 3 merged and items 5 to 9 holding
  there. At `79cd15c`, `check` (run
  [50580795428](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/actions/runs/50580795428))
  and `proofs` (run
  [50580795430](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/actions/runs/50580795430))
  are green. The host gates ran at `d034eb8`, whose `src/` and `Cargo.toml` are unchanged from
  `79cd15c`, where `check` (run
  [51205516355](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/actions/runs/51205516355))
  and `proofs` (run
  [51205516352](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/actions/runs/51205516352))
  are also green.
- Clippy with `-D warnings` and `cargo doc --no-deps` run clean. The library builds for three
  bare-metal targets: `riscv64imac-unknown-none-elf`, `aarch64-unknown-none-softfloat` and
  `x86_64-unknown-none`.
- 22 host tests and 1 doctest pass.
- All 34 Kani harnesses pass, 30 and 4 across the two shards of the proofs run. The 34
  falsification patches each apply, and the 12 falsify shards replay all 34.
- With `publish = false` removed, the template's `standalone.py` passes, and `compared_crates.py
  check` passes.
- The last full `mutation` run, at `3aa519c` (run
  [49090079782](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/actions/runs/49090079782)),
  tested 135 mutants: 111 caught, 15 unviable, 5 missed and 4 timeouts. All nine survivors carry a
  reason in `.github/mutants-exempts`, and `src/` differs from `3aa519c` only by renames. The later
  scheduled run at `ed1f02e` ([49881066118](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/actions/runs/49881066118))
  was deferred and tested no mutant.
- `docs/stranger-test.md` reads `Last run: 2026-12-12`, from a run at `e9ea187` before the
  harnesses existed. That belongs to step 12, so it is no finding here.
- The review read each of the eight rows against the JH7110 technical reference (preliminary V2,
  2023-04-24) and the Linux v7.4 binding headers, `starfive,jh7110-crg.h` and the reset headers.
  All eight match. The eight bases agree in both published device trees. The order within each
  bring-up comes from the plans and waits for a board.

| device | base | clocks | resets | rated clock |
|---|---|---|---|---|
| TRNG | `0x1600_c000` | STG 15, 16 | STG 3 | none |
| GMAC0 | `0x1603_0000` | SYS 108, 111, 109; AON parent 5 to input 1; AON 3, 2, 5 | AON 0, 1 | none |
| GMAC1 | `0x1604_0000` | SYS 107, 102, parent 105 to input 1, 98, 97, 105; SYS 100 is a divider with no gate | SYS 66, 67 | none |
| SD0 | `0x1601_0000` | SYS 91, 93 | SYS 64 | SYS 93 |
| SD1 | `0x1602_0000` | SYS 92, 94 | SYS 65 | SYS 94 |
| I2C5 | `0x1205_0000` | SYS 143 | SYS 81 | none |
| PWMDAC | `0x100b_0000` | SYS 157, 158 | SYS 96 | none |
| DMA | `0x1605_0000` | STG 27, 28 | STG 5, 6 | none |

Not run: anything on a board, and a full `mutation` run at `79cd15c`. Not verified: each device's
bring-up order on silicon, and the rates the rated clocks produce.

## Prior art

| where | shape | what a reader coming from it will miss here |
|---|---|---|
| `jh7110_clock_and_reset` 0.1.1 (29,280 downloads, published 2026-12-15) | this crate's dependency: register offsets and bit fields of five domains, bring-up and teardown plans for five of the eight devices, and a rate tree for every clock | no lookup by a device's register base and no eight-device table; its 28 Kani harnesses prove the plans and the walk, not a device's own words |
| `jh71xx-pac` 0.11.1 (27,767 downloads, 1,179 recent) | svd2rust register blocks for the clocks and resets, with unsafe MMIO accessors | no plan or order, no rate arithmetic, and no device lookup |
| `jh71xx-hal` 0.7.2 (15,802 downloads, 1,089 recent) | a hardware abstraction over `jh71xx-pac`, with clocks and PLL setup | no device table keyed by base, no bring-up plans, and no proofs |

The review found no other crate on crates.io that holds bring-up plans for more than one device.
Two older register crates from the `jh71xx-pac` repository, `jh7110-vf2-12a-pac` and
`jh7110-vf2-13b-pac`, both 0.2.0, publish the `syscrg`, `stgcrg` and `aoncrg` register blocks.
The strongest BSD model is NetBSD's
`jh7110_clkc.c` at `9a62250b4c30`: one table-driven driver for the sys, stg, aon and vout domains,
with an isp table that the driver does not compile in, and a mux, divider and gate description per
clock. It is
the only BSD driver that polls a reset's status bit (`jh7110_clkc_reset_set`, 1,000 retries).
FreeBSD's four drivers at `f5f924e` separate the domains and expose resets through `hwreset`
without a status poll, and cover no isp or vout. OpenBSD's `stfclock.c` at `67bfa48` is the
smallest and switch-based, covers sys, aon, stg and pll, sets bit 31 of the `GMAC1_GTXCLK` word at
clock 100, and waits for no reset. Linux v7.4 is the
cross-check: its `clk-starfive-jh7110-{sys,stg,aon,isp,vout,pll}.c` drivers sit over
`clk-starfive-jh71x0.c`, and `reset-starfive-jh71x0.c` polls status with
`readl_poll_timeout_atomic` and a 1 ms timeout.

The verdict: the only Rust crate in this space that answers by register base, with eight devices
and the clocks-before-resets order. Its 35 Kani harnesses cover its own table and the device's own
words; the dependency's 28 prove its plans and its walk. [1334](1334-jh7110-clock-and-reset-devices-release-review.md) (`jh7110_clock_and_reset_devices`:
the release review's findings) weighs it under milestone
[1129](1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against
the best in its space) and records the ruling that the crate folds into
`jh7110_clock_and_reset` (ruled 2026-12-24 UTC).

## The items

Each item follows [the form of 1321's items](1321-jh7110-audio-output-outside-review.md#the-items),
its effort scale and its doors. The review raised no P0 item. Items 1 to 3, 5 to 7 and 9 come
before 0.1.0, item 4 is the release commit's own, and item 8 may follow 0.1.0. They are in
[the appendix](1330-jh7110-clock-and-reset-devices-outside-review/before-the-release.md).

## Decisions

### Decision 1: the shape of `DEVICES` and which public types take `#[non_exhaustive]`

Ruled 2026-12-23 (UTC) on [nifeos/record#781](https://github.com/nifeos/record/issues/781): option
C, because a ninth device can then join as an addition. The crate publishes `DEVICES` as
`&'static [Device]`, so the length leaves the type. `Part`, `WindowName`, `RateRefusal`, `Device`
and `Counts` take `#[non_exhaustive]`. The crate's `Error` has since replaced `RateRefusal` and
carries the attribute
([partsfoundry/jh7110_clock_and_reset_devices#41](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/41)).
`Device` and `Counts` keep their public fields, so a field joins later, and a caller can no longer
build either with a struct literal, though `Counts` has `Default`. An implementation that matches
`WindowName` needs a wildcard arm, such as `false` in
`is_held` for a window it does not hold. Item 9 makes `Rate`'s fields private, with the accessors
`before`, `after`, `parent_hertz` and `hertz`. The change landed before 0.1.0 in
[partsfoundry/jh7110_clock_and_reset_devices#47](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/47),
which also closes item 9.

Door: one-way at publish. A caller's exhaustive match, struct literal or array length compiles
today and breaks on a new variant, field or device after 0.1.0.

### Decision 2: the methods and signatures of `Windows`

Ruled 2026-12-23 (UTC) on [nifeos/record#782](https://github.com/nifeos/record/issues/782): option
A, with two corrections before 0.1.0. The trait keeps three methods and adds none, because a method
with a default body can join later. The ruling renames the trait `Windows` to `Registers`, the
ratified name of the trait with the same shape in `jh7110_pci_express`. `read` and `write` take a
`u32` offset, as in the `RegisterAccess` trait of `jh7110_clock_and_reset`, which this crate wraps,
and `USED_WINDOW_BYTES` becomes `u32` to match. The ruling ratifies these five names: `Registers`,
`is_held`, `read`, `write` and `WindowName`. The crate's other names stay in its names review. The
trait is:

```rust
pub trait Registers {
    fn is_held(&self, window: WindowName) -> bool;
    fn read(&mut self, window: WindowName, offset: u32) -> u32;
    fn write(&mut self, window: WindowName, offset: u32, value: u32);
}
```

The change landed before 0.1.0 in
[partsfoundry/jh7110_clock_and_reset_devices#46](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/46).

Door: one-way at publish. Callers implement the trait, so a required method, a removal or a changed
signature breaks every implementation after 0.1.0.

### Decision 3: the bring-up order and the refusals of `Device::set_rate`

Ruled 2026-12-23 (UTC) on [nifeos/record#783](https://github.com/nifeos/record/issues/783): option
B. `Device::set_rate` also refuses, with no store, when `bus_root` selects PLL2 and the PLL2 words
name no valid mode (DACPD and DSMPD differ) or a feedback divider of 0. At `d034eb8` it assumes
1,188 MHz there, and a faster PLL2 exceeds the requested rate. The change landed before 0.1.0 in
[partsfoundry/jh7110_clock_and_reset_devices#45](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/45).
The bring-up order stays: every clock of every part before any reset, and each parent
selected before its clock's enable. The Linux reset driver warns that a deassert against a gated
clock can hang. The refusal variants were split and renamed under §329 (one error convention for the
library crates), which is item 6, in
[partsfoundry/jh7110_clock_and_reset_devices#41](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/41).

Door: one-way at publish. A caller relies on the order and the refusal conditions after 0.1.0.

### Decision 4: the return type of `Device::bring_up`

Ruled 2026-12-24 (UTC) on [nifeos/record#786](https://github.com/nifeos/record/issues/786): option
A, because rule 1 of §329 says a refusal is a `Result`. Ruled 2026-12-27 (UTC) on
[partsfoundry/jh7110_clock_and_reset#73](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/73#issuecomment-8127340382):
option B, so `Device::bring_up` stops at its first failure, as the plan walks do. Clocks and
parents still run before resets across the whole device. It keeps the `Result<Counts, BringUpError>`
return. It returns `Ok(Counts)` when every clock in the plan runs, every reset releases and
`steps_refused` is zero. Otherwise `Err(BringUpError)` names the failed step and carries the
`Counts` of the steps taken up to and including the failure. The rulings of 2026-12-26 (UTC) on
[partsfoundry/jh7110_clock_and_reset#71](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/71)
settle the name `BringUpError`. The return type landed before 0.1.0 in
[partsfoundry/jh7110_clock_and_reset_devices#48](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/48);
the stopping rule lands in
[partsfoundry/jh7110_clock_and_reset#80](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/80).

Door: one-way at publish. Changing `Device::bring_up`'s return type or a walk's failure rule
breaks every caller after 0.1.0.

## Open decisions

None.

## Finding status

- Item 1 (P1), the weekly workflow: Done,
  [partsfoundry/jh7110_clock_and_reset_devices#32](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/32).
  The ten callers pin crate-workflows at v35, and weekly run
  [51017056866](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/actions/runs/51017056866)
  is green at `2f4f3a0`.
- Item 2 (P1), the pull request template: Done,
  [partsfoundry/jh7110_clock_and_reset_devices#34](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/34).
  The template carries the `## Blocked on` section, and `draft_blocked_on.py` accepts a body made
  from it.
- Item 3 (P1), the README's comparison: Done,
  [partsfoundry/jh7110_clock_and_reset_devices#31](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/31).
  The README compares at Linux v7.4, names `jh7110_clock_and_reset` 0.1.1, and accounts for the
  `gmac1` plan; `docs/compared-crates.toml` records the versions and dates.
- Item 4 (P2), the release's own changes: At the release, in the release commit of step 16 of [the
  runbook](../../notes/crate-move.md#publication-and-consumption-by-version). It removes `publish =
  false`, adds the `cargo add` line and collapses the changelog; the crates.io and docs.rs badges
  belong to step 20.
- Item 5 (P1), the README's proof section: Done,
  [partsfoundry/jh7110_clock_and_reset_devices#40](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/40).
  The README states the measured timings, drops the warnings that
  partsfoundry/jh7110_clock_and_reset_devices#4 closed, and gives the replay and revert commands.
- Item 6 (P1), `RateRefusal`, `read_clock` and `read_reset` against §329 (one error convention for
  the library crates): Done,
  [partsfoundry/jh7110_clock_and_reset_devices#41](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/41).
  The crate's `Error` replaces `RateRefusal` and both reads' `Option`: it implements `Display` and
  `core::error::Error`, carries `#[non_exhaustive]`, gives each refusal its own variant, and the
  two reads return `Result` with it.
- Item 7 (P1), the `poll_limit` sentence of `Device::bring_up`: Done,
  [partsfoundry/jh7110_clock_and_reset_devices#40](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/40).
  The documentation and the code agree that a `poll_limit` of zero polls once.
- Item 8 (P2), the `no-std::no-alloc` category, `unsafe_code = "forbid"` and a fuzz target: Done,
  [partsfoundry/jh7110_clock_and_reset_devices#40](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/40).
  `Cargo.toml` carries the category and the lint, and a fuzz target drives the table, the lookups,
  `bring_up` and `set_rate`.
- Item 9 (P1), the public fields of `Rate` against the decoded-input rule: Done,
  [partsfoundry/jh7110_clock_and_reset_devices#47](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/47).
  `Rate`'s fields are private, with the accessors `before`, `after`, `parent_hertz` and `hertz`.
- Decision 1 (P1), the shape of `DEVICES` and which public types take `#[non_exhaustive]`: Done,
  [partsfoundry/jh7110_clock_and_reset_devices#47](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/47),
  which builds the ruling of 2026-12-23 (UTC).
- Decision 2 (P1), the methods and signatures of `Windows`: Done,
  [partsfoundry/jh7110_clock_and_reset_devices#46](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/46),
  which builds the ruling of 2026-12-23 (UTC).
- Decision 3 (P1), the bring-up order and the refusals of `Device::set_rate`: Done,
  [partsfoundry/jh7110_clock_and_reset_devices#45](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/45),
  which builds the ruling of 2026-12-23 (UTC).
- Decision 4 (P1), the return type of `Device::bring_up`: Done,
  [partsfoundry/jh7110_clock_and_reset_devices#48](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/pull/48),
  which builds the ruling of 2026-12-24 (UTC).

## Done when

- The review ran at a named commit of `partsfoundry/jh7110_clock_and_reset_devices`, and its
  findings replaced the brief in this block, in the sibling form.
- Items 1 to 3, 5 to 7 and 9 close before 0.1.0, item 4 in the release commit, and item 8 may
  follow 0.1.0.
- Every finding reads Done, At the move, At the release or Will not fix.
- Decisions 1 to 4 each carry a ruling, and the crate carries what each ruling changes.
- Condition 1 of the first-publish appendix reads met: items 1 to 3, 5 to 7 and 9 closed,
  Decisions 1 to 4 carry rulings, and the crate carries what each ruling changes.

## BUGS

- No board has run the crate. The bring-up order of all eight devices, the reset status bits, the
  rated-clock rates and the parents wait for a VisionFive 2, under
  partsfoundry/jh7110_clock_and_reset_devices#25.
- The table matches the technical reference and the Linux v7.4 headers, not silicon.
- `Part`, `Device::rated_clock` and the three plan constants carry types of
  `jh7110_clock_and_reset` at 0.1.0, so a move to its 0.2 breaks a caller.
- The crates.io figures are a point reading and will drift.

## Follow-on

- **Recorded.** The hardware rows of BUGS above, a VisionFive 2 bring-up of each device
  (partsfoundry/jh7110_clock_and_reset_devices#25).

## First publish

Each condition of [the publishing rule](../../notes/first-publish.md), met or open, with its source:
[the first-publish appendix](1330-jh7110-clock-and-reset-devices-outside-review/first-publish.md).

## Index row

An outside review of `jh7110_clock_and_reset_devices` before its first release, with no P0 item.
Seven P1 items have closed. Four are a red weekly workflow, a pull request template that fails the
draft check, a README comparison that named Linux v6.19 when v7.4 was out, and the §329 errors.
The other three are the README's proof section, the `poll_limit` sentence and the public fields of
`Rate`. Of the two P2 items, the manifest and fuzz gaps closed in
partsfoundry/jh7110_clock_and_reset_devices#40 and the release commit's own changes wait for the
release. Decisions 1 to 4, its one-way doors, carry rulings and the crate carries their changes,
except that Decision 4's stopping rule, ruled 2026-12-27 (UTC) on
[partsfoundry/jh7110_clock_and_reset#73](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/73#issuecomment-8127340382),
lands in [partsfoundry/jh7110_clock_and_reset#80](https://github.com/partsfoundry/jh7110_clock_and_reset/pull/80).
Decision 1 landed in partsfoundry/jh7110_clock_and_reset_devices#47, Decision 2 in
partsfoundry/jh7110_clock_and_reset_devices#46, Decision 3 in
partsfoundry/jh7110_clock_and_reset_devices#45, and Decision 4's return type in
partsfoundry/jh7110_clock_and_reset_devices#48. The eight-device table matches the technical
reference and the Linux v7.4 binding headers, and the crate stands on 35 Kani harnesses.
