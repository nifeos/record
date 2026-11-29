---
status: PROPOSED
raised: 2026-11-29
milestone_dependencies: 813
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# `file_allocation_table`: a ready clock, and conversions to `chrono` and `jiff` times

Raised by a lane that compared `partsfoundry/file_allocation_table` at `7dd0ffb` with `fatfs`
0.3.6, read from its crates.io package. It is one of six proposals that close the gaps a `fatfs`
user meets on switching; [the `std::io` traits](file-allocation-table-std-io-traits.md) lists the
other five.

Reuse: the `Clock` trait and `CivilDateTime` in `src/time.rs`, and the `HostClock` in
`examples/image.rs`, which becomes the library's system clock. The `std` feature comes from the
`std::io` proposal. Two new third-party dependencies, each optional, each needing a ruling.

## What and why

Every writer here needs a `Clock`, and the crate ships only `NoClock`, which stamps nothing. A
host tool must write a clock before its first write. `examples/image.rs` shows one in about thirty
lines, from `SystemTime` and a days-to-civil conversion. A `fatfs` 0.3.6 user never writes one:
its default features include `chrono`, and its default `TimeProvider` reads `chrono::Local::now`.
Its `Date` and `DateTime` also convert to and from `chrono`'s types, so a caller passes times
between the two without arithmetic.

That user, on switching, wants two things. One is a clock that works on a host with no code. The
other is a way to hand a `chrono` or `jiff` time to the crate and take one back.

## Design sketch

The finding that shapes this proposal: the ready clock needs neither `chrono` nor `jiff`. Both
crates read the system time only with their `std` feature, and `std` alone gives that time. So
the work splits in three, behind three optional features, all off by default.

- Under `std`: a `SystemClock` (provisional name) whose `now` reads `SystemTime::now`, converts to
  Coordinated Universal Time (UTC) with the conversion `examples/image.rs` uses, and returns
  `None` before 1970 or past 2107. No third-party dependency.
- Under `chrono-04` (provisional): `TryFrom<chrono::NaiveDateTime> for CivilDateTime`, and
  `From<CivilDateTime> for chrono::NaiveDateTime`, with `chrono` at `default-features = false`.
  That build is `no_std`. A `DateTime<Utc>` converts through `naive_utc`.
- Under `jiff-1` (provisional): the same pair with `jiff::civil::DateTime`, with `jiff` at
  `default-features = false`, also `no_std`. A `jiff::Timestamp` converts through
  `jiff::tz::Offset::UTC.to_datetime`, which needs no time zone database.

A `TryFrom` fails for a year outside what `CivilDateTime` holds and drops fractions of a second.
The feature names follow `embedded-io-07`: the crate name, then the major version that breaks.

### What each dependency costs

| Feature | Crate | License | Rust floor | Adds | Downloads, all time | Last 90 days |
|---|---|---|---|---|---|---|
| `chrono-04` | `chrono` 0.4.45 | MIT OR Apache-2.0 | 1.62 | `num-traits` | 1,035,027,208 | 263,931,457 |
| `jiff-1` | `jiff` 1.0.3 | Unlicense OR MIT | 1.85 | `jiff-core` | 315,219,527 | 140,095,584 |

Both licenses pass the crate's `deny.toml` through their MIT arm, and both floors sit under the
crate's 1.88. Each is a third-party dependency. The crate's standing rule holds third-party
dependencies for an architect's ruling, one per crate, so this milestone does not presume either.
The ruling may take one, both or neither, and the `std` clock stands without them.

### Prior art

`fatfs` reads `chrono::Local::now`, which is local time. FAT stores no zone, and this crate expects
UTC throughout, so its clock reads UTC; the README already says why. `fatfs` turns `chrono` on by
default and pulls its `std` with it, so its `no_std` build must opt out. Here every feature starts
off. Without `chrono`, `fatfs` stamps 1980-01-01; this crate's `NoClock` stamps nothing, which
reads back as no time.

`embedded-sdmmc` 0.10.0 takes a `TimeSource` trait and ships no clock. Milestone 1114 (the calendar
becomes `jiff`) chose `jiff` 0.2 for nife over `chrono` 0.4 and `time` 0.3, since `jiff` formats
and parses with neither `std` nor an allocator.

## Acceptance

- Tests: `SystemClock` returns a time within a second of `SystemTime::now`. Each conversion
  round-trips the first and last legal second, the leap day of 2000, and 2100, which is not a
  leap year. It refuses 1979 and 2108.
- CI builds every feature alone, every pair, and all of them, and a `no_std` target build with
  `chrono-04` and `jiff-1` on and `std` off.
- `cargo deny` passes with each dependency on.
- Kani: a harness proves the days-to-civil conversion that `SystemClock` uses against
  `CivilDateTime::new` for every day from 1970 to 2107. Fuzzing: none, since nothing here parses a
  disk.
- `examples/image.rs` uses `SystemClock` in place of its own.
- README: "How it compares" no longer lists a time provider as only `fatfs`'s. A "Clocks" section
  shows the three features. `src/lib.rs`'s `# Features` lists each.

## Not included

- A local-time clock. It would need a time zone, which is the reason `chrono` and `jiff` need
  `std` to read one.
- A `Clock` built on `chrono::Utc::now` or `jiff::Timestamp::now`. Both need `std`, and the
  `std` clock already does the same work.
- Conversions for `time` or other date crates, unless users ask.

## Dependencies

It follows the first publish of milestone 813 (a proven FAT crate, released on its own) and blocks
none of it: every feature is new and off. The `std` clock follows the `std::io` proposal, which
adds the feature. The `chrono-04` and `jiff-1` parts wait on two rulings: whether each dependency
comes in, and the feature names of milestone 1129 (the combine review). Neither ruling is written
yet, so `decision_dependencies` reads unwritten.

## Index row

`file_allocation_table` ships a UTC system clock behind `std`, and converts times to and from
`chrono` and `jiff` behind optional features that wait on a dependency ruling.
