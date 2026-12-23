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

## P2: at the release

4. The release commit of step 16 of
   [the crate move](../../../notes/crate-move.md#publication-and-consumption-by-version) carries the
   changes only it can make. Those are removing `publish = false` from `Cargo.toml`, the `cargo add`
   line in the README, and collapsing the pre-release changelog sections under the `0.1.0` heading.
   The crates.io and docs.rs badges belong to step 20.
   [The publishing rule](../../../notes/first-publish.md) reads these as the release's work, not
   open findings. XS. Two-way.
