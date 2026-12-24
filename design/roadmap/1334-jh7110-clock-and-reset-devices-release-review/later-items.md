# P2: may follow

An appendix to [the milestone](../1334-jh7110-clock-and-reset-devices-release-review.md).

## P2-1. Types of another 0.x crate appear in signatures

Verified in source (C-STABLE).
`Part` holds `Plan<'static, SystemTopGroup>`, `Plan<'static, System>` and `Gmac0BringUp`;
`Device::rated_clock` is `Option<ClockId<System>>`; and the three plan constants have type `Plan`.
All come from `jh7110_clock_and_reset`, a 0.1.0 dependency. A breaking release of that crate
changes this crate's public interface, as 1330's BUGS records. The crate folds into
`jh7110_clock_and_reset` (ruled 2026-12-24 UTC), which resolves it: no 0.x dependency crosses a
crate boundary. Change: no work on a standalone package; the fold removes the boundary. Door:
two-way. Effort: L.

## P2-2. Rates are bare `u64` hertz

Verified in source.
`Device::set_rate` takes `most_hertz: u64`, and `Rate::parent_hertz` and `Rate::hertz` return
`u64`. Each name carries its unit. `fugit` 0.6.0 has `HertzU32` and `HertzU64`, which the
embedded HAL crates take. The [release review of 1212](../1212-jh7110-clock-and-reset-release-review/later-items.md)
ruled its own rate functions P2-4 as bare `u64` until the crate adds an optional adapter, and the
[release review of 1332](../1332-jh7110-watchdog-release-review.md) kept the same item for its
crate. Change: none before the fold or the release; an optional `fugit` adapter would be the
crate's first feature, with a name that carries the dependency and its version. Door: two-way, an
addition. Effort: S.

## P2-3. The lock file pins 0.1.0 while the README names 0.1.1

Verified by a run.
`cargo tree` resolves `jh7110_clock_and_reset` 0.1.0 from `Cargo.lock`. The manifest requires
`"0.1.0"`, which accepts 0.1.1, and the README says "The closest crate on crates.io is
`jh7110_clock_and_reset` 0.1.1, which this crate depends on." `docs/compared-crates.toml` records
0.1.1 read on 2026-12-22. In a copy of the clone, `cargo update -p jh7110_clock_and_reset
--precise 0.1.1` followed by `cargo test` passes 28 unit tests and 7 doctests. The crate folds
into `jh7110_clock_and_reset` (ruled 2026-12-24 UTC), which resolves it: the crate's lock file
goes with the package, and the fold carries the code into the dependency. Change: none on a
standalone package; the fold carries the code and lock file into the dependency. Door: two-way.
Effort: XS.

## P2-4. The combined walk's clocks-before-resets order has no Kani harness

Verified in source.
`Device::bring_up` walks every clock and parent step of every part before it walks any reset
step. `src/tests.rs` checks that order for every device in
`no_reset_is_released_before_every_clock_is_enabled`. The 35 Kani harnesses cover the walk's
store bounds (`a_walk_stores_only_to_the_devices_own_words`), the four index lookups per device
and the two rate properties; none asserts the order. The dependency's plans have their own order
proofs from milestone 1231 (`jh7110_clock_and_reset` carries out a bring-up plan),
[its block](../1231-jh7110-clock-and-reset-carries-out-a-bring-up-plan.md). The
combined walk is the code that puts resets after clocks across parts, so its order is the
invariant a harness should hold. Change: one Kani harness over `DEVICES` that asserts every clock
word store precedes every reset word store, with its falsification patch. Door: two-way, an
addition. Effort: M.
