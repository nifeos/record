---
status: BUILT
raised: 2026-12-23
built: 2026-12-25
delivered_by: partsfoundry/jh7110_watchdog#39, partsfoundry/jh7110_watchdog#40, partsfoundry/jh7110_watchdog#41, partsfoundry/jh7110_watchdog#42
milestone_dependencies: 1129, 1322
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1332. `jh7110_watchdog`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/jh7110_watchdog` at commit `0157be70`, version 0.2.0-pre.1,
under milestone 1129 (the combine review), whose [block](1129-crate-interfaces-best-in-class.md)
sets its form. The crate published 0.1.0 on 2026-12-15 (UTC), and `main` carries the six ruled
renames of [partsfoundry/jh7110_watchdog#17](https://github.com/partsfoundry/jh7110_watchdog/issues/17)
for 0.2.0. The baseline is milestone 1322 (`jh7110_watchdog`: what an outside maintainer would fix
before its first release), [its block](1322-jh7110-watchdog-outside-review.md), and the cleared
package [`notes/crate-reviews/jh7110-watchdog.md`](../../notes/crate-reviews/jh7110-watchdog.md).
The package, the 52 ratified public names, `Access` as an exhaustive enum, `WDOGMIS`'s
replacement and the overflow fixes stay closed. The review reopens two shapes that the package
left provisional and one that a later shared rule settles, as D1 to D3 below.

Reuse: the prior-art table weighs each watchdog crate and kernel driver a stranger could take.

The verdict of the combine question is that the crate stays standalone. `arm-sp805` 0.3.0 drives
the same SP805 register layout through an owned `UniqueMmioPointer`, which its caller creates with
`unsafe` code. It takes a raw load count and offers `enable`, `disable` and `update`. This crate
holds no pointer, maps no window, and gives the caller `Access` values to walk. It adds seconds
arithmetic, the pet and disarm sequences, the rate check, the device-tree query and six Kani
proofs. Neither crate replaces the other, and the two need no shared interface.

## Finding status

Each line reads against `main` at `2cfa193`.

- P0-1, register offsets are `usize`: Done,
  [partsfoundry/jh7110_watchdog#41](https://github.com/partsfoundry/jh7110_watchdog/pull/41).
- P0-2, a node with more steps than the plan holds or a specifier that is not a SYS-domain step
  returns `Ok` with a flag: Done by option A of D2,
  [partsfoundry/jh7110_watchdog#39](https://github.com/partsfoundry/jh7110_watchdog/pull/39).
- P0-3, `Discovered` and `ClocksAndResets` expose public fields: Done,
  [partsfoundry/jh7110_watchdog#41](https://github.com/partsfoundry/jh7110_watchdog/pull/41).
- P1-1, the package ships the repository's own files: Done,
  [partsfoundry/jh7110_watchdog#41](https://github.com/partsfoundry/jh7110_watchdog/pull/41).
- P1-2, the crate page has no example, and ten of eleven public functions have none: Done,
  [partsfoundry/jh7110_watchdog#41](https://github.com/partsfoundry/jh7110_watchdog/pull/41).
- P1-3, value types lack `Hash`, and `DiscoverError` lacks `Copy`: Done,
  [partsfoundry/jh7110_watchdog#41](https://github.com/partsfoundry/jh7110_watchdog/pull/41).
- P1-4, two `rate_agrees` parameters drop their unit: Done,
  [partsfoundry/jh7110_watchdog#41](https://github.com/partsfoundry/jh7110_watchdog/pull/41).
- P1-5, the README names no crate peer: Done,
  [partsfoundry/jh7110_watchdog#41](https://github.com/partsfoundry/jh7110_watchdog/pull/41).
- P2-1, types of other 0.x crates appear in signatures: Will not fix: ruled 2026-12-25
  ([provisional](https://github.com/nifeos/record/pull/875#issuecomment-8074172132)); condition 3 of
  [the 1.0.0 rule](../../notes/first-publish.md#from-0x-to-100) holds it for the 1.0 release.
- P2-2, rates are bare `u64`s: Will not fix: ruled 2026-12-25
  ([provisional](https://github.com/nifeos/record/pull/875#issuecomment-8074172132)); it may follow
  0.2.0 as a two-way addition.

## Open decisions

None. The review finds that the crate stays standalone, and D1 to D3 have rulings under the one-way
doors below. `discover` also refuses a node whose `reg` gives a second register window, as
`DiscoverErrorKind::DuplicateRegisterWindow`
([partsfoundry/jh7110_watchdog#40](https://github.com/partsfoundry/jh7110_watchdog/pull/40)).

## Goal

A stranger with a JH7110 board picks this crate over porting Linux's or NetBSD's driver or using
`arm-sp805` directly. It turns seconds into a count with a refused cause and yields the arm, pet
and disarm orders as values a host test checks. It finds the block in a device tree and proves its
timing and arm order with Kani, with no `unsafe`.

## What the review read and ran

[The appendix](1332-jh7110-watchdog-release-review/what-was-checked.md) lists the files, commands,
comparators and the comparison on each axis.
[The guidelines table](1332-jh7110-watchdog-release-review/api-guidelines.md) marks the 54 items.

## Prior art

Measured from the crates.io API on 2026-12-23 (UTC). A stranger wants the logic of the JH7110
watchdog in a bare-metal program. No crate for the same block draws 10,000 downloads in 90 days,
so the review reads the systems outside Rust as well. The two `jh71xx` crates are GPL-3.0-only and
the review read them for their interface shape only.

| crate or system | role | version read | total | 90 days | reverse dependencies | version read released |
|---|---|---|---|---|---|---|
| `arm-sp805` | ranked 1: another chip's driver for the same block layout | 0.3.0 | 184,119 | 5,640 | 1 | 2026-11-13 |
| `jh71xx-pac` | measured and read, not ranked: the same chip's typed registers, no logic | 0.11.1 | 27,752 | 1,164 | 1 | 2025-03-04 |
| `jh71xx-hal` | measured and read, not ranked: the same chip's HAL, no watchdog module | 0.7.2 | 15,787 | 1,074 | 2 | 2025-03-23 |
| `watchdog-device` | neighbor: the Linux `/dev/watchdog` userspace API, measured, not read | 0.2.0 | 103,074 | 21,646 | 0 | 2023-12-16 |
| `sdwd` | neighbor: the systemd watchdog protocol, measured, not read | 1.0.0 | 106,652 | 13,500 | 0 | 2019-06-15 |
| `fugit` | integration: typed rates (`HertzU32`, `HertzU64`) | 0.6.0 | 7,408,061 | 1,704,433 | 156 | 2026-09-07 |
| `embedded-hal` | integration: measured, no watchdog trait | 1.0.0 | 44,772,916 | 11,980,072 | 1,931 | 2024-01-09 |
| NetBSD `sys/arch/riscv/starfive/jh7110_wdt.c` | outside Rust: the block's BSD driver | revision 1.2, commit `e1ebb1113568` | | | | |
| Linux `drivers/watchdog/starfive-wdt.c` (read for behavior only) | outside Rust | v6.12 | | | | |

OpenBSD's `sys/arch/riscv64/dev/` directory has no watchdog driver, by a directory listing on
2026-12-23 (UTC).

### What `jh7110_watchdog` does better

- Than `arm-sp805`: it is pure logic with no `unsafe` in its interface. The caller maps the window
  and walks the sequences. It computes the count from seconds, refuses zero and overflow, checks a
  measured rate, and finds the window, clocks and resets in a device tree. Six model-checked proofs
  cover the arithmetic and the arm order.
- Than `jh71xx-pac`: it decides the sequences, timing and discovery, where the access crate names
  fields and computes nothing. Its license is permissive, where `jh71xx-pac` is GPL-3.0-only.
- Than `jh71xx-hal`: it has a watchdog module and the logic; `jh71xx-hal` has no watchdog module.
- Than Linux v6.12 and NetBSD 1.2: it is a reusable `no_std` library with proofs and no `unsafe`.
  Both kernel drivers map and write the registers directly.
- Than every comparator: it performs no volatile access and leaves the window to the caller.

## The items

Effort is S (half a day), M (a day or two) or L (longer). A P0 changes a signature, a type or a
refusal that a caller of 0.1.0 compiles against. The crate published 0.1.0 on 2026-12-15 (UTC)
before this review, so the next release carries each P0 change under the crate's semver rules.

### P0: the 0.1.0 interface

#### P0-1. Register offsets are `usize`

Verified in source.
`RELOAD_COUNT`, `REMAINING_COUNT`, `CONTROL`, `INTERRUPT_CLEAR`, `MASKED_INTERRUPT_STATUS` and
`LOCK` are `usize`, and so are the `offset` fields of `Access::Write`, `Access::Set` and
`Access::Clear`. The pointer width changes with the target. The ruling of
2026-12-01 (UTC) on [the one-way doors of 1212](1212-jh7110-clock-and-reset-release-review.md#one-way-doors)
sets `u32` for every register offset in partsfoundry. `jh71xx-pac` types each register accessor.
Change: `u32` for the six constants and the three `offset` fields. `WINDOW_USED_BYTES` stays
`u64`, because it is a size. No non-breaking form exists. Door: one-way (D1). Effort: S.

#### P0-2. A node with more steps than the plan holds, or a specifier that is not a SYS-domain step, returns `Ok` with a flag

Verified in source and by the crate's test
`a_step_of_another_domain_is_skipped_and_a_step_past_the_maximum_is_truncated`.
`ClocksAndResets` holds four steps in a private array and exposes `truncated` and `skipped_count`.
`discover` returns `Ok(Some(Discovered))` with `truncated` set when a node names more than four
SYS-domain steps, and `plan()` returns the first four alone. It counts each specifier that is not a
SYS-domain step in `skipped_count` and continues; the crate's test asserts `(skipped_count,
truncated) == (1, false)` for an always-on clock. A caller that does not read the count walks an
incomplete plan.
P0-4 of the [release review of 1212](1212-jh7110-clock-and-reset-release-review.md)
found the same shape in `jh7110_clock_and_reset`. That crate removed the capacity: an iterator over
the specifiers yields each step, so nothing is truncated.
[1212 D4](1212-jh7110-clock-and-reset-release-review.md#one-way-doors), ruled 2026-12-03 (UTC),
makes `DeviceSpecifier` `#[non_exhaustive]` and says a caller's catch-all arm refuses. This crate
is such a caller, and its catch-all arm counts and continues.
`arm-sp805` has no discovery, and Linux and NetBSD
read each clock and reset without a capacity flag.
Change: `discover` returns `Err(DiscoverError)` with a new `DiscoverErrorKind` variant,
`TooManySteps`, when the node names more SYS-domain steps than `ClocksAndResets` holds. It refuses a
clock or reset that is not a SYS-domain step with a second variant, `UnsupportedSpecifier`.
`ClocksAndResets::truncated` and `ClocksAndResets::skipped_count` leave
the interface. Each new variant's `Display` names the cause in lower case, and `source` is `None`.
`DiscoverErrorKind` is `#[non_exhaustive]`, so the variants break no caller. Removing `truncated`
and `skipped_count` does, and so does `Err` for a node that gave `Ok`. Door: one-way (D2).
Effort: S.

#### P0-3. `Discovered` and `ClocksAndResets` expose public fields

Verified in source.
`discover` decodes both structs from the device-tree node: `Discovered` carries the window base
and size, the matching binding and the steps, and `ClocksAndResets` carries the skipped count and
the truncation flag. Those six fields are public, so a later release cannot make one private
without a break. The rule of 2026-12-07 (UTC) in [the documentation standard](../tenets/documentation-standard.md#decoded-input-has-accessors-not-public-fields)
requires private fields and one accessor for each value of a decoded struct. `jh71xx-pac` gives
each register an accessor on its `RegisterBlock`, and `arm-sp805` keeps its register fields
private.
Change: private fields on `Discovered`, with `#[must_use]` accessors named
`base_physical_address`, `size_bytes`, `compatible` and `clocks_and_resets`.
`ClocksAndResets::truncated` and `ClocksAndResets::skipped_count` leave under P0-2. No non-breaking
form exists for a caller that reads a field. Door: one-way (D3). Effort: S.

### P1 and P2

The P1 and P2 items are in [the appendix](1332-jh7110-watchdog-release-review/later-items.md). Each
P1 is a two-way fix, and each P2 is an addition or a later change.

### Measured performance

Not run: the interface does not shape performance. Each public function is constant arithmetic
over one or two words or returns a fixed array, and `discover` walks a few nodes once at boot. The
review marks no measurement and estimates none.

## One-way doors

- D1, the offset width (P0-1). Ruled 2026-12-01 (UTC): `u32` for every register offset in
  partsfoundry, as [1212 D1](1212-jh7110-clock-and-reset-release-review.md#one-way-doors)
  records.
- D2, refusals inside `Ok` (P0-2). Ruled 2026-12-24 (UTC): option A. Under rule 1 of §329 (one error
  convention for the library crates), `discover` returns `Err(DiscoverError)` for a node that names
  more SYS-domain steps than `ClocksAndResets` holds and for a specifier that is not a SYS-domain
  step. [1212 D4](1212-jh7110-clock-and-reset-release-review.md#one-way-doors) rules that a caller's
  catch-all arm refuses. The `DiscoverErrorKind` variants are `TooManySteps` and
  `UnsupportedSpecifier`, and `truncated` and `skipped_count` leave the interface. The steps stay in
  a private array, so a later release can raise the limit without breaking a caller. A published
  device tree whose watchdog names more than four steps, found before 0.2.0, would reverse the
  ruling. [nifeos/record#771](https://github.com/nifeos/record/issues/771) holds the ruling and the
  options it weighed.
- D3, the decoded struct fields (P0-3). Ruled 2026-12-07 (UTC) for decoded structs: private fields
  with accessor methods, as [1210 D3](1210-static-elf-release-review.md#one-way-doors) and
  [1211 D5](1211-pci-configuration-space-release-review.md#one-way-doors) record.

## Names

[partsfoundry/jh7110_watchdog#17](https://github.com/partsfoundry/jh7110_watchdog/issues/17)
ratified the 52 public names that the review read. The ruling of 2026-12-25 (UTC) on
[partsfoundry/jh7110_watchdog#27](https://github.com/partsfoundry/jh7110_watchdog/issues/27#issuecomment-8055729160)
ratifies the names that came after them, and it ends each of the six register offsets in
`_REGISTER`.
[partsfoundry/jh7110_watchdog#42](https://github.com/partsfoundry/jh7110_watchdog/pull/42) builds
it. The review also renames two parameters, `measured_hertz` and `expected_hertz` (P1-4), which no
caller compiles against. [The appendix](1332-jh7110-watchdog-release-review/provisional-names.md)
lists the names.

## Evidence for the shared decisions

[The appendix](1332-jh7110-watchdog-release-review/shared-decisions.md) gives this crate's
evidence for each shared decision.

## Follow-on

- **Done.** The P0 and P1 findings, the refusal of a second register window and the names, by the
  pull requests that the finding status and the sections above cite.
- **Recorded.** P2-1, which the 1.0 release needs, and P2-2, an addition that may follow 0.2.0.
- **Recorded.** The release of 0.2.0, which
  [partsfoundry/jh7110_watchdog#26](https://github.com/partsfoundry/jh7110_watchdog/issues/26) and
  [partsfoundry/jh7110_watchdog#27](https://github.com/partsfoundry/jh7110_watchdog/issues/27) hold.

## Done when

The review closes once its P0 and P1 items read Done or Will not fix, D1 to D3 have rulings, the
names round has ratified its new names, and `script/review-status` lists BUILT.

## BUGS

- The review ran nothing on a board, and it did not run Kani, mutation or the fuzz target.
- It read `main` at `0157be70` (0.2.0-pre.1), not the published 0.1.0 archive.
- Crates.io figures move after the measurement date.

## Index row

The release review of `jh7110_watchdog` against `arm-sp805` 0.3.0, `jh71xx-pac`, `jh71xx-hal`, Linux
v6.12 and NetBSD's driver, with `watchdog-device`, `sdwd`, `fugit` and `embedded-hal` in the table.
It weighs the SP805 register-level overlap and finds that the crate stays standalone. Three P0
changes are on the crate's `main` for 0.2.0: `u32` register offsets, refusals for a node with too
many steps or a specifier that is not a SYS-domain step, and accessors for the decoded structs. The
five P1 items are on `main` too, and two P2 items may follow; D1 to D3 have rulings, and the names
are ratified.
