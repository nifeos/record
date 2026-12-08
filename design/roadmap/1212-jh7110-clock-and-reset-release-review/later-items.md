# P1 and P2: before the first release, and what may follow

An appendix to [the milestone](../1212-jh7110-clock-and-reset-release-review.md).

## P1: before the first release

### P1-1. A plan from a tree covers the SYS domain alone

Verified in source.
`DevicePlan::from_specifiers` classifies each specifier against `SYSTEM` and the SYS providers'
`compatible` strings. A specifier that names the STG or the always-on controller counts in
`skipped`. So the nodes of the random number generator, `gmac0` and the PCI Express ports, whose
clocks sit in those two domains, get an empty or partial plan, and the crate serves them from
constants. Linux resolves a specifier against whichever provider its phandle names.
Change: the reader of P0-4 recognizes all three controllers and yields each step with its domain,
which P0-2's plan type holds. Door: two-way (it yields more). Effort: M.

### P1-2. 18 of 23 public functions appear in no example

Verified in source (C-EXAMPLE, C-QUESTION-MARK).
The crate has one doc example, on `ENTROPY_BRING_UP`, and the README's, which runs as a doctest.
Together they call `clock_offset`, `reset_bit`, `is_deasserted`, `from_regions` and `fallback`.
No example reads a node's `clocks`, reads a transmit parent, computes a rate or walks a plan, and
both examples call `unwrap`.
Change: an example on `DevicePlan::from_specifiers`, `PowerManagementChipBus::from_nodes`,
`gmac0_transmit_parent` and the rate functions, each over a provider closure that answers from a
table, and one that performs P0-6's walk against a fake register file. Door: two-way. Effort: S.

### P1-3. The package leaves out the changelog and the patches the README points at

Verified by a run.
The manifest's `include` list is `/src/**`, `/README.md`, `/LICENSE-*` and `/clippy.toml`. `cargo
package --list` names ten files. `CHANGELOG.md` is not one of them, and neither is
`falsifications/`, which the README's "What is proven" section tells a reader to apply.
Change: add `/CHANGELOG.md` and `/falsifications/**`, or have the README say the patches are in
the repository. Door: two-way. Effort: S.

### P1-4. `BringUpReport` has no `PartialEq`, and `Step` no `Hash`

Verified in source (C-COMMON-TRAITS).
`BringUpReport` derives `Clone`, `Copy`, `Debug` and `Default`, so a host test compares two
reports field by field. `Step` and the other value types derive `PartialEq` and `Eq` and not
`Hash`.
Change: `Hash` on the value types, and `PartialEq` and `Eq` on the report while it stays; under
D6's provisional ruling the report leaves. Door: two-way. Effort: S.

### P1-5. `with_transmit_parent` takes any `Step<AlwaysOn>`

Verified in source, at partsfoundry/jh7110_clock_and_reset@9df12302a2b3.
`Gmac0BringUp::with_transmit_parent` stores whatever always-on step a caller gives it, and its
documentation says so. A caller can therefore add a step that is not a transmit parent.
Change: before the first tag, a parent type that only the two real inputs can make, or a refusal of
any other step. Provisional, by the maintainer on 2026-12-07 (UTC): a compile-time `TransmitParent`
enum of the two inputs, in place of a `Result`. Door: two-way before the first
release, and one-way after it, because a tighter type breaks callers. Effort: S.

## P2: may follow

### P2-1. Seven of 390 identifiers are public

Verified in source and in Linux's binding header.
The crate's three domains count 233 clocks and 157 resets. Six clock identifiers and one reset
identifier are `pub`; the rest that the crate knows are `pub(crate)`. A caller that brings up a
serial port from a tree without `clocks` cannot name its gate. Linux's
`include/dt-bindings/clock/starfive,jh7110-crg.h` defines 236 clock identifiers for the three
domains, and `jh71xx-pac` has an accessor for each register.
Change: a public table of identifiers for each domain, each name by the naming rules with the
binding's spelling as an alias. Door: two-way (an addition, with many names to ratify). Effort: L.

### P2-2. No step gates a clock or asserts a reset

Verified in source and in the comparators' source.
`Step` has `EnableClock`, `DeassertReset` and `SelectParent`. The crate says why nothing asserts:
one reset is shared with a neighbor. Linux has `jh71x0_clk_disable` and `jh71x0_reset_assert`, and
OpenBSD's `stfclock_enable_jh7110_sys` and `stfclock_reset_jh7110_sys` take the direction as an
argument. `Step` is `#[non_exhaustive]`, so both can arrive later.
Change: none before the first release. Door: two-way (an addition). Effort: S.

### P2-3. No attribute states that the crate has no `unsafe`

Verified in source.
The manifest's comment says the crate has no unsafe code, `grep -rn unsafe src` finds none, and
`src/lib.rs` does not enforce it. Change: `#![forbid(unsafe_code)]`. Door: two-way. Effort: S.

### P2-4. Rates are bare `u64`s

Verified in source.
The rate functions take and return hertz as `u64`, and each name carries the unit. `fugit` 0.6.0
has `HertzU32` and `HertzU64`, which the embedded HAL crates take. Change: none before the first
release; an optional adapter would be the crate's first feature. Door: two-way (an addition).
Effort: S.

### P2-5. The rate arithmetic covers one chain

Verified in source and in the comparators' source.
The crate computes the rate of `axi_cfg0` and of I2C5's input clock, and a divider for the two
card clocks. Linux's `jh71x0_clk_recalc_rate` and `jh71x0_clk_set_rate` serve every clock, and
OpenBSD has a `get_frequency` and a `set_frequency` function for each domain. Change: none before
the first release. Door: two-way (an addition). Effort: L.

## P0-6 prior art

Linux has the walk as code: `jh71x0_clk_enable`, and `jh71x0_reset_update`, which polls the status word
for up to 1000 microseconds. OpenBSD has `stfclock_enable_jh7110_sys` and
`stfclock_reset_jh7110_sys`, and `jh71xx-hal` owns the registers.
