---
status: BUILT
raised: 2026-12-20
built: 2026-12-23
delivered_by: partsfoundry/jh7110_clock_and_reset_devices#31, partsfoundry/jh7110_clock_and_reset_devices#32, partsfoundry/jh7110_clock_and_reset_devices#34
milestone_dependencies: 857
decision_dependencies: none
machine_requirements: none for the items; a VisionFive 2 for the board bring-ups the review leaves open
specific_machine: none
needs_person: yes
---
# 1330. `jh7110_clock_and_reset_devices`: what an outside maintainer would fix before its first release

An outside review of step 11a of [the crate move](../../notes/crate-move.md) (run the outside
review), read-only on `partsfoundry/jh7110_clock_and_reset_devices` at `79cd15c`, where `check` and
`proofs` are green. The review changed nothing in the crate repository. Later pull requests built
its findings, and [Finding status](#finding-status) says where each stands.

The baseline is [the review package](../../notes/crate-reviews/jh7110-clock-and-reset-devices.md).
The review reopens none of what it settles. The wire-word answer stays with the clock and reset
server in nife, so the crate carries no wire format (decided by the maintainer on 2026-12-12 UTC,
provisional, nifeos/nife#4794). Each device's plan is a constant, not the device tree's `clocks`
and `resets`.

Reuse: the template `partsfoundry/crate-workflows` at v35 (`17ebcb54a2e5`, after item 1), its
`standalone.py`, Kani 0.68.0, cargo-mutants, and the crate's own harnesses and host tests. No new
tool.

## Goal

A stranger who finds `jh7110_clock_and_reset_devices` sees in one screen which eight devices it
serves and what clocks and resets each needs, and can build, test and prove the crate from its
README. The table's eight devices match the JH7110 technical reference and the Linux v7.4 binding
headers, and the crate keeps every store inside the device's own words.

## What was checked, and how

- The review read the crate at `79cd15c`, where `check` (run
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
- All 34 Kani harnesses pass, 30 and 4 across the two shards of the proofs run. Each of the 34
  falsification patches applies to its harness, and the 12 falsify shards of the proofs run replay
  all 34.
- With `publish = false` removed, the template's `standalone.py` passes, and `compared_crates.py
  check` passes.
- The last full `mutation` run, at `3aa519c` (run
  [49090079782](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/actions/runs/49090079782)),
  tested 135 mutants: 111 caught, 15 unviable, 5 missed and 4 timeouts. All nine survivors carry a
  reason in `.github/mutants-exempts`, and `src/` differs from `3aa519c` only by renames. The later
  scheduled run at `ed1f02e` ([49881066118](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/actions/runs/49881066118))
  was deferred and tested no mutant (BUGS).
- `docs/stranger-test.md` reads `Last run: 2026-12-12`, from a run at `e9ea187` before the
  harnesses existed. That belongs to step 12, so it is no finding here.
- The review read each of the eight rows against the JH7110 technical reference (preliminary V2,
  2023-04-24) and the Linux v7.4 binding headers, `starfive,jh7110-crg.h` and the reset headers.
  All eight match; no row is unverified against the documents. The eight bases agree in both
  published device trees. The order within each bring-up comes from the plans and waits for a
  board.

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
| `jh7110_clock_and_reset` 0.1.1 (29,280 downloads, published 2026-12-15) | this crate's dependency: register offsets and bit fields of five domains, bring-up and teardown plans for five of the eight devices, and a rate tree for every clock | no lookup by a device's register base, no eight-device table, and no Kani proof |
| `jh71xx-pac` 0.11.1 (27,767 downloads, 1,179 recent) | svd2rust register blocks for the clocks and resets, with unsafe MMIO accessors | no plan or order, no rate arithmetic, and no device lookup |
| `jh71xx-hal` 0.7.2 (15,802 downloads, 1,089 recent) | a hardware abstraction over `jh71xx-pac`, with clocks and PLL setup | no device table keyed by base, no bring-up plans, and no proofs |

The review found no other crate on crates.io in this space. The strongest BSD model is NetBSD's
`jh7110_clkc.c` at `9a62250b4c30`: one table-driven driver for the sys, stg, aon, isp and vout
domains, with a mux, divider and gate description per clock. It is the only BSD driver that polls a
reset's status bit (`jh7110_clkc_reset_set`, 1,000 retries). FreeBSD's four drivers at `f5f924e`
separate the domains and expose resets through `hwreset` without a status poll, and cover no isp or
vout. OpenBSD's `stfclock.c` at `67bfa48` is the smallest and switch-based, covers sys, aon and
stg, sets bit 31 of the `GMAC1_GTXCLK` word at clock 100, and waits for no reset. Linux v7.4 is the
cross-check: its `clk-starfive-jh7110-{sys,stg,aon,isp,vout,pll}.c` drivers sit over
`clk-starfive-jh71x0.c`, and `reset-starfive-jh71x0.c` polls status with
`readl_poll_timeout_atomic` and a 1 ms timeout.

The verdict: the only Rust crate in this space that answers by register base, with eight devices,
the clocks-before-resets order, and 34 Kani harnesses. The release review under milestone
[1129](1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against
the best in its space) will judge whether it stays standalone, and
partsfoundry/jh7110_clock_and_reset_devices#27 tracks that review.

## The items

Each item follows [the form of 1321's items](1321-jh7110-audio-output-outside-review.md#the-items),
its effort scale and its doors. The review raised no P0 item. Items 1 to 3 come before 0.1.0,
and item 4 is the release commit's own. They are in
[the appendix](1330-jh7110-clock-and-reset-devices-outside-review/before-the-release.md).

## Open decisions

None. The review raised no design fork. The names round is
partsfoundry/jh7110_clock_and_reset_devices#26, and the combine review is
partsfoundry/jh7110_clock_and_reset_devices#27.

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

## Done when

- The review ran at a named commit of `partsfoundry/jh7110_clock_and_reset_devices`, and its
  findings replaced the brief in this block, in the sibling form.
- Items 1 to 3 closed before 0.1.0; item 4 closes in the release commit.
- Every finding reads Done or At the release.
- Condition 1 of the first-publish appendix reads met.

## BUGS

- No board has run the crate. The bring-up order of all eight devices, the reset status bits, the
  rated-clock rates and the parents wait for a VisionFive 2, under
  partsfoundry/jh7110_clock_and_reset_devices#25.
- The table matches the technical reference and the Linux v7.4 headers, not silicon.
- The README's proof section says the first Ethernet port's two read lookups are the slowest at
  about 7.5 minutes each and need about 11 GB. `.github/kani-harness-seconds` at `3aa519c` records
  the walk at 528 seconds and those two lookups at 251 and 244 seconds.
- The README's proof and minimum-Rust-version sections list the warnings of
  partsfoundry/jh7110_clock_and_reset_devices#4 as expected and point to that issue for the fix.
  That issue closed on 2026-12-12, and the source carries its fix.
- The README says each harness carries a falsification patch and does not say how to apply and
  revert one, which `docs/stranger-test.md` lists as required.
- `RateRefusal` has no `Display` or `core::error::Error`, is exhaustive, and its name does not end
  `Error`. `read_clock` and `read_reset` return `Option` for more than one cause. The release
  review under milestone [1129](1129-crate-interfaces-best-in-class.md) (the combine review: each
  crate's interface against the best in its space) settles these under §329 (one error convention
  for the library crates), tracked by partsfoundry/jh7110_clock_and_reset_devices#27.
- `Cargo.toml` lacks the `no-std::no-alloc` category and `unsafe_code = "forbid"`, and the
  repository has no fuzz target under its `fuzz.yml` caller.
- `Device::bring_up` documentation says it polls each reset at most `poll_limit` times; the code
  passes `poll_limit.max(1)`, so a `poll_limit` of zero polls once.
- The crates.io figures are a point reading and will drift.

## Follow-on

- **Recorded.** The hardware rows of BUGS above, a VisionFive 2 bring-up of each device
  (partsfoundry/jh7110_clock_and_reset_devices#25).
- **Recorded.** The README timing, warning and falsification-replay corrections, and the manifest's
  P2 lint, category and fuzz gap, wait in the crate repository for the first-publish work.
- **Recorded.** The §329 (one error convention for the library crates) errors wait for the release
  review under milestone [1129](1129-crate-interfaces-best-in-class.md) (the combine review: each
  crate's interface against the best in its space), tracked by
  partsfoundry/jh7110_clock_and_reset_devices#27.

## First publish

Each condition of [the publishing rule](../../notes/first-publish.md), met or open, with its source:
[the first-publish appendix](1330-jh7110-clock-and-reset-devices-outside-review/first-publish.md).

## Index row

An outside review of `jh7110_clock_and_reset_devices` before its first release, with no P0 item.
Three P1 items: a red weekly workflow, a pull request template that fails the draft check, and a
README comparison two versions stale. One P2 item is the release commit's own changes. The
eight-device table matches the technical reference and the Linux v7.4 binding headers, and the
crate stands on 34 Kani harnesses, with its open README and manifest notes in BUGS.
