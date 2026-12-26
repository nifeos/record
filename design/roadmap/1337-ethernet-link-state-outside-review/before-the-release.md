# P1 and P2: before the first release

An appendix to [the milestone](../1337-ethernet-link-state-outside-review.md), whose item form,
effort scale and doors this follows.

## P1: before 0.1.0

1. The README's virtio example is wrong. Under "What it does", `README.md` says the virtio network
   device reports its speed in megabits per second with 0xffffffff for unknown, and that a driver
   maps that value to `None` and every other value to `Some`. The virtio specification,
   `device-types/net/description.tex` at `oasis-tcs/virtio-spec@bb1dd2e1fe89`, lets the device
   state a speed from 0 to 0x7fffffff and makes a driver treat any value above 0x7fffffff as
   unknown. Door E2 of milestone
   [1201](../1201-shared-network-driver-pieces/doors.md#door-e-the-link-vocabulary) (the shared
   network-driver pieces) rules the same: a virtio driver maps 0x80000000 through 0xffffffff to
   `None`. A driver author who follows the README maps 0x80000000 through 0xfffffffe to `Some`, a
   known rate of more than two petabits per second. Fix: say the driver maps 0x80000000 through
   0xffffffff to `None` and every value up to 0x7fffffff to `Some`. The sentence before it says that
   only a device that states that it does not know gives `None`, and the documentation of
   `MegabitsPerSecond` in `src/lib.rs` says the same. Correct both with it. XS. Two-way.

## P2: before 0.1.0, after item 1

2. The falsification records and the `proofs` caller do not match the template scaffold the
   repository pins. `falsifications/` holds two patches without `Region:` lines, and
   `.github/workflows/proofs.yml` sets `exact-falsification-patches: true` where the v35 scaffold
   sets `require-falsification-regions: true` and says a crate started from the scaffold records
   its first patch so that every hunk carries a `Region:` line. With no `Region:` line, the proof
   workflow holds a patch to its line numbers and cannot find it when the line moves;
   `exact-falsification-patches` only refuses a patch that applies at a shifted line. Fix: record both
   patches with
   `python3 <template>/helpers/falsify.py --record verification::<harness>`, run from the crate's
   root with `<template>` a checkout of the template at v35, replace the `with:` entry with
   `require-falsification-regions: true`, and let `proofs` pass. S. Two-way.

3. The repository's files have drifted from the template scaffold at v35
   (`17ebcb54a2e5`). `.github/ISSUE_TEMPLATE/work.yml` and
   `.github/workflows/stale-pull-requests.yml` are absent. `.githooks/lane-owner` is the older
   hook that reads the clone's shared `lane.owner`, where v35 reads only the worktree's value and
   ignores a shared one (nifeos/agent_workflow#59). `SECURITY.md`, `.github/mutants-exempts`,
   `CONTRIBUTING.md` and `.gitignore` differ from the scaffold's text, and `.github/workflows/fuzz.yml`
   carries the older comment on public crash inputs. `docs/stranger-test.md` carries the older
   steps, without the clean host or the committed report.
   Fix: bring each file named here level with v35, keeping the repository's filled values (the pins,
   targets, `allow-unpublished: true` and mutation cron) and, in `docs/stranger-test.md`, the
   `Last run:` line and the record under it. S. Two-way.

4. `Cargo.toml` lacks the `no-std::no-alloc` category and an `unsafe_code = "forbid"` lint, and the
   repository has no fuzz target. The crate's README says it is `no_std` and contains no `unsafe`
   code; `unsafe_op_in_unsafe_fn = "warn"` holds nothing to that claim. Its API decodes no bytes,
   so no fuzz target applies unless one drives a caller's decode. Fix: add the category and
   `unsafe_code = "forbid"`, and either add a fuzz target or state in `CONTRIBUTING.md` why none
   applies. XS. Two-way.

5. The README's "What is proven" says "The derived traits lie outside the proofs; the unit tests
   cover them". `src/tests.rs` asserts `PartialEq` and `Eq` for each type, the ordering of
   `MegabitsPerSecond`, and `Hash` for `Duplex` and equal `Up`s. It compiles only with `Debug` on
   each type and `Copy` on `Up` and `Duplex`, and asserts nothing more about either trait. It never
   calls `clone`, and never hashes a `Link` or a `MegabitsPerSecond` by itself. A reader relies on
   tests that do not exist. Fix: narrow the sentence to what the tests assert, or add tests for the
   derived traits. XS. Two-way.

## P2: at the release

6. The release commit of step 16 of
   [the crate move](../../../notes/crate-move.md#publication-and-consumption-by-version) carries
   the changes only it can make. Those are removing `publish = false` from `Cargo.toml` and
   `allow-unpublished: true` from `.github/workflows/ci.yml`, the `cargo add` line in the README,
   and collapsing the pre-release changelog section under the `0.1.0` heading. The crates.io and
   docs.rs badges belong to step 20.
   [The publishing rule](../../../notes/first-publish.md) reads these as the release's work, not
   open findings. XS. Two-way.
