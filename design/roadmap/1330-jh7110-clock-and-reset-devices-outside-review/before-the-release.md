# P1 and P2: before and after the first release

An appendix to [the milestone](../1330-jh7110-clock-and-reset-devices-outside-review.md), whose
item form, effort scale and doors this follows.

## P1: before 0.1.0

1. The weekly `settings-drift` job is red. The ten workflow callers pin `partsfoundry/crate-workflows`
   at v34 (`cc7b36fa`), whose `check-settings` reads a `crates-io` environment. This repository uses
   the `unpublished-crate` profile (`publish = false`), so the environment is absent and the job
   fails (partsfoundry/jh7110_clock_and_reset_devices#30). Fix: move all ten pins to v35
   (`17ebcb54a2e5`), whose profile matches this repository, and dispatch the weekly workflow on
   `main`. XS. Two-way.

2. The pull request template lacks the `## Blocked on` section. A draft opened with
   `.github/pull_request_template.md` fails `check / supply-chain` at "a draft says what it is
   blocked on", because no line begins `Blocked on:`
   (partsfoundry/jh7110_clock_and_reset_devices#33). Fix: copy the section from the
   `partsfoundry/crate-workflows` v35 scaffold template. XS. Two-way.

3. The README's comparison and its BUGS section are stale.
   - The comparison names Linux v6.19, read on 2026-12-15, and Linux has tagged v7.4 since
     (partsfoundry/jh7110_clock_and_reset_devices#29 and
     partsfoundry/jh7110_clock_and_reset_devices#35).
   - The comparison says no crate on crates.io holds a table of the clocks and resets a JH7110
     device needs. `jh7110_clock_and_reset` 0.1.1, this crate's dependency, holds the plans of five
     of the eight devices as constants, with no lookup by address.
   - The README's `## BUGS` says only the audio converter's plan and the DMA engine's plan are this
     crate's. The `gmac1` plan is also this crate's.

   Fix: re-read the Linux drivers at v7.4, record the versions and read dates in
   `docs/compared-crates.toml` and beside Linux in the README, name `jh7110_clock_and_reset` in the
   comparison, and account for the `gmac1` plan in BUGS. S. Two-way.

6. `RateRefusal`, `read_clock` and `read_reset` disagree with §329 (one error convention for the
   library crates). `RateRefusal` has no `Display` or `core::error::Error`, is exhaustive, and its
   name does not end `Error`; its `NoRatedClock` variant covers four causes, and its documentation
   names three. `read_clock` and `read_reset` answer `Option` for more than one cause: an index past the
   device's own, and a clock or reset identifier its domain does not hold. Fix: give `RateRefusal`
   `Display`, `core::error::Error` and `#[non_exhaustive]`, give each refusal its own variant,
   return `Result` with an error of the crate from the two reads, and bring the new names to the
   names round (partsfoundry/jh7110_clock_and_reset_devices#37). S. Two-way.

### Open

5. The README's proof section is wrong in three places. It names the first Ethernet port's two read
   lookups as the slowest harnesses, at about 7.5 minutes and 11 GB each, where
   `.github/kani-harness-seconds` at `3aa519c` gives the walk 528 seconds and those two lookups 251
   and 244 seconds. Its proof and minimum-Rust-version sections list the warnings of
   partsfoundry/jh7110_clock_and_reset_devices#4 as expected, and that issue closed on 2026-12-12
   with the source carrying its fix. It says each harness carries a falsification patch and does
   not say how to apply and revert one, which
   `docs/stranger-test.md` requires. Fix: state the measured timings, remove the closed warnings,
   and give the replay and revert commands (partsfoundry/jh7110_clock_and_reset_devices#36). S.
   Two-way.

7. The `Device::bring_up` documentation says it polls each reset at most `poll_limit` times, and
   the code polls `poll_limit.max(1)`, so a `poll_limit` of zero polls once. Fix: make the code and
   the documentation agree, for example by saying a zero limit polls once
   (partsfoundry/jh7110_clock_and_reset_devices#36). XS. Two-way.

The decoded-input rule also decides one change before 0.1.0:

9. `Rate` has public fields. It holds `before` and `after`, the clock's words read from the
   registers, and `parent_hertz` and `hertz`, which it computes from registers. The rule that
   decoded input has accessors, not public fields, keeps such fields private with one accessor for
   each value. Item 8 of milestone 1323 (`jh7110_pci_express`: what an outside maintainer would
   fix before its first release) made `BroughtUp`'s fields private under it. Fix: make `Rate`'s
   fields private with accessors
   (partsfoundry/jh7110_clock_and_reset_devices#37). S. Two-way.

## P2: at the release

4. The release commit of step 16 of
   [the crate move](../../../notes/crate-move.md#publication-and-consumption-by-version) carries the
   changes only it can make. Those are removing `publish = false` from `Cargo.toml`, the `cargo add`
   line in the README, and collapsing the pre-release changelog sections under the `0.1.0` heading.
   The crates.io and docs.rs badges belong to step 20.
   [The publishing rule](../../../notes/first-publish.md) reads these as the release's work, not
   open findings. XS. Two-way.

## P2: may follow 0.1.0

8. `Cargo.toml` lacks the `no-std::no-alloc` category and `unsafe_code = "forbid"`, and the
   repository has no fuzz target under its `fuzz.yml` caller. Fix: add the category and the lint,
   and a fuzz target that drives the table, the lookups, `bring_up` and `set_rate` with arbitrary
   inputs (partsfoundry/jh7110_clock_and_reset_devices#36). S. Two-way.
