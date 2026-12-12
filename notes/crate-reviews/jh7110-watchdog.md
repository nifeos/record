# Review package: `jh7110_watchdog`

*Name: provisional, minted by lane lane/jh7110-watchdog-review-package. The `jh7110_watchdog`
package of [crate-reviews.md](../crate-reviews.md).*

## In one paragraph

The StarFive JH7110's watchdog timer as pure logic. It holds the register offsets and control bits,
the arm, pet and disarm sequences as lists of register accesses, the arithmetic that turns seconds
into a count, a check that a measured counter rate agrees with the expected one, and the
device-tree query that finds the watchdog and its clocks and resets. It never touches a register;
the caller maps the window and walks each sequence. It is `no_std` with no `unsafe`, it depends on
`device_tree_blob` 0.1.0 and `jh7110_clock_and_reset` 0.1.0 from crates.io, and five Kani harnesses
prove its arithmetic and the arm order. Every name is provisional, as journey 5 allows until the
first publish. The crate's text, README, manifest and falsification patches name no other project
of this tree.

## Identity

| item | value |
|---|---|
| crate | `jh7110_watchdog`, provisional |
| version | `0.1.0`; the move's first tag is `v0.1.0-pre.1` |
| edition, `rust-version` | 2024, 1.88 |
| license | `MIT OR Apache-2.0`, both texts at the crate root |
| `publish` | `false` |
| size | `src/lib.rs` of about 400 lines, `src/tests.rs` of 235, `src/verification.rs` of 89 |
| consumers in nife | `kernel` (riscv64 only), by path until the move |

## Public API

One module: 13 constants, 8 functions, the `Access` enum, and the `ClocksAndResets` and
`Discovered` structs with `ClocksAndResets::plan` and `discover`.

| group | items |
|---|---|
| registers | `LOAD`, `VALUE`, `CONTROL`, `INTERRUPT_CLEAR`, `WDOGMIS`, `LOCK`, `UNLOCK_KEY`, `CONTROL_ENABLE`, `CONTROL_RESET_ENABLE`, `WINDOW_USED` |
| sequences | `Access`, `arm_sequence`, `pet_sequence`, `disarm_sequence` |
| timing | `CORE_CLOCK_HERTZ`, `load_for`, `reset_after_tenths`, `maximum_reset_after_seconds`, `measured_hertz`, `rate_agrees` |
| discovery | `COMPATIBLE_MAINLINE`, `COMPATIBLE_VENDOR`, `discover`, `Discovered`, `ClocksAndResets` |

Types from other crates in public signatures: `device_tree_blob::DeviceTreeBlob` and
`device_tree_blob::Error` (in `discover`), and `jh7110_clock_and_reset::Plan` and `System` (in
`ClocksAndResets::plan`). All four are published crates.

Decided by the maintainer, provisional until the first publish: `ClocksAndResets` and `Discovered`
are `#[non_exhaustive]`, since only the crate builds them. `Access` stays exhaustive, so a caller
walks a sequence with three match arms and no wildcard; adding a kind of access later is a breaking
change, which a register-access list is unlikely to need.

## Proofs and falsification patches

Five harnesses, each with one patch, all written for the move.

| harness | what it proves |
|---|---|
| `the_count_never_resets_later_than_asked` | for every time and rate, an answer of `load_for` is nonzero and its two countdowns fill the ticks asked for, less at most one |
| `the_longest_reset_can_always_be_armed` | for every rate that can count one second, `load_for` accepts `maximum_reset_after_seconds` |
| `a_measured_rate_never_overflows` | for every input, `measured_hertz` answers without overflow, and zero when the counter did not fall |
| `the_exact_rate_always_agrees` | for every rate, `rate_agrees` accepts the rate itself without overflow, and refuses zero from 20 hertz up |
| `arming_starts_the_count_only_after_loading_it` | for every count, the arm sequence unlocks first, locks last, writes that count, and sets the enable bit only after it |

Two harnesses found overflows that a stranger's input reaches: `measured_hertz` multiplied a
counter delta by the timer rate in 64 bits, and `rate_agrees` added 5 % to the expected rate in
64 bits. Both are fixed in nife before the move (128-bit product saturated to `u64::MAX`, and a
saturating add), and their patches restore the defects.

Not proved: discovery over device-tree bytes, the pet and disarm sequences (fixed three-access
lists, pinned by host tests), and anything about the silicon. 18 host tests cover discovery over
three device trees and pin every offset and sequence; the README's example runs as a doctest.

## Names

`python3 helpers/name_release.py --draft jh7110_watchdog` lists 27 names. Two module names are
ratified as standing names; the other 25 (the crate and every public item) are provisional.
`WDOGMIS` keeps Arm's spelling under the ruling of 2026-11-01 (UTC).

Renamed for the move by the template's standing rules, provisional:

| was | rule | now |
|---|---|---|
| `max_reset_after_seconds` | spelled-out words | `maximum_reset_after_seconds` |
| `Discovered::size` | a size carries its unit | `Discovered::size_bytes` |

## Result of the gates

- `script/crate-standalone jh7110_watchdog`: build on 1.88 for the host and the three bare-metal
  targets, all five harnesses, and all five falsifications pass. It fails only on names, which
  stay provisional until the first publish.
- `script/crate-move --dry-run`: clean, with the template's checks at `11d6d6bbf760`. The crate
  keeps its own `_typos.toml`, the template's with one entry for NetBSD's `JH7110_WDT_MIS`.

## Recommendation

Ready to move, with the README's stated limits: the reset has run on one board, netbooted only;
no reset-cause register is known; and a pet that clears a pending first expiry has not been seen
on hardware.

## Outstanding

| item | owner |
|---|---|
| The architect's reading and the names, at the first publish (journey 5, step 16). | architect |
| A reset into a memory-card boot, and a pet during a pending first expiry, on a board. | maintainers, at the bench |
