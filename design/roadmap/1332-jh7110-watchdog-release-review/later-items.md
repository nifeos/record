# P1 and P2: before the next release, and what may follow

An appendix to [the milestone](../1332-jh7110-watchdog-release-review.md).

## P1: before the next release

### P1-1. The package ships the repository's own files

Verified by a run (C-METADATA).
The manifest has no `include` list and no `documentation` key. `cargo package --list` names 60
files, among them `.github/`, `.githooks/`, `CONTRIBUTING.md`, `SECURITY.md`, `deny.toml`,
`_typos.toml` and `docs/`. `device_tree_blob` 0.2.0 and `static_elf` name both keys.
Change: an `include` list of `/src/**`, `/tests/**`, `/README.md`, `/CHANGELOG.md`,
`/LICENSE-APACHE`, `/LICENSE-MIT` and `/falsifications/**`, and
`documentation = "https://docs.rs/jh7110_watchdog"`. Door: two-way. Effort: S.

### P1-2. The crate page has no example, and ten public functions have none

Verified in source (C-CRATE-DOC, C-EXAMPLE, C-QUESTION-MARK).
The crate-level docs give the overview, sources and limits and no code example. The README's
example runs as a doctest, through a `#[cfg(doctest)]` item, and docs.rs does not show it. Only
`discover` has an `# Examples` section; `arm_sequence`, `pet_sequence`, `disarm_sequence`,
`load_for`, `reset_after_tenths`, `maximum_reset_after_seconds`, `measured_hertz`, `rate_agrees`,
`ClocksAndResets::plan` and `DiscoverError::kind` have none. The README example calls `expect`
and the `discover` example matches and panics, so neither uses `?`.
Change: put a worked example on the crate page, add one to each of the ten functions, and show
`?` in an example that returns a `Result`. Door: two-way. Effort: S.

### P1-3. Value types lack `Hash`, and `DiscoverError` lacks `Copy`

Verified in source (C-COMMON-TRAITS, and rule 9 of §329 (one error convention for the library
crates)).
`Access`, `LoadError`, `ClocksAndResets`, `Discovered` and `DiscoverError` do not derive `Hash`;
`DiscoverErrorKind` does. `DiscoverError` wraps only `device_tree_blob::Error` and
`jh7110_clock_and_reset::Error<device_tree_blob::Error>`, and both types are `Copy` and `Hash`,
so `DiscoverError` can be too. Rule 9 asks every error type for `Clone`, `PartialEq`, `Eq` and
`Copy` unless it holds a refused value. The [release review of 1212](../1212-jh7110-clock-and-reset-release-review.md)
found the same missing `Hash` on value types (P1-4).
Change: derive `Hash` on the five types and `Copy` on `DiscoverError` and its private cause.
Door: two-way, because the impls are additive. Effort: S.

### P1-4. Two `rate_agrees` parameters drop their unit

Verified in source (the naming rule for units).
`rate_agrees(measured: u64, expected: u64)` compares two rates in hertz, and neither parameter
name ends with its unit. [design/naming.md](../../naming.md) ends a name that holds a quantity
with its unit and applies the rules to parameters. The [release review of 1212](../1212-jh7110-clock-and-reset-release-review.md)
changed `clock_frequency` to `clock_hertz` for the same reason (P0-10).
Change: `measured_hertz` and `expected_hertz`, and refresh the falsification patch that carries
the signature. A parameter name is no part of a Rust signature. Door: two-way. Effort: S.

### P1-5. The README names no crate peer

Verified in source.
The README's comparison section says that no crate peer exists. `docs/compared-crates.toml`
says that its list holds no crate because no crate compares. `arm-sp805` 0.3.0 drives the same
SP805 register layout, and [the appendix](what-was-checked.md) lists the register-level
differences. The README limits its claim to the count a duration becomes and the query that
finds the block in a device tree, so it is incomplete and not false.
Change: name `arm-sp805` 0.3.0 in the README's comparison section and in
`docs/compared-crates.toml`, with the register-level differences from
[the appendix](what-was-checked.md). Door: two-way. Effort: S.

## P2: may follow

### P2-1. Types of other 0.x crates appear in signatures

Verified in source (C-STABLE).
`discover` takes `&device_tree_blob::DeviceTreeBlob<'_>` and returns errors whose `source` wraps
`device_tree_blob::Error` or `jh7110_clock_and_reset::Error<device_tree_blob::Error>`, and
`ClocksAndResets::plan` returns `jh7110_clock_and_reset::Plan<'_, System>`. Both dependencies are
0.x, so a breaking release of either changes this crate's public interface.
Item 6 of milestone 1322 (`jh7110_watchdog`: what an
outside maintainer would fix before its first release), [its block](../1322-jh7110-watchdog-outside-review.md), keeps this P2 item, and it waits on the
1.0 release. The versions read are `device_tree_blob` 0.2.0 and `jh7110_clock_and_reset` 0.1.0.
Change: none before 1.0. Door: two-way for a later adapter feature. Effort: L.

### P2-2. Rates are bare `u64`s

Verified in source.
`load_for`, `reset_after_tenths`, `maximum_reset_after_seconds`, `measured_hertz` and
`rate_agrees` take or return hertz as `u64`, and `CORE_CLOCK_HERTZ` is a `u64`. Each name carries
its unit. `fugit` 0.6.0 has `HertzU32` and `HertzU64`, which the embedded HAL crates take. The
[release review of 1212](../1212-jh7110-clock-and-reset-release-review/later-items.md) ruled its
own rate functions P2-4 as bare `u64` until the crate adds an optional adapter.
Change: none before the release; an optional `fugit` adapter would be the crate's first feature.
Door: two-way, an addition. Effort: S.
