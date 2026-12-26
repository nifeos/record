# Review package: `jh7110_clock_and_reset_devices`

*Name: provisional, minted by lane lane/jh7110-clock-and-reset-devices-review-package. The
`jh7110_clock_and_reset_devices` package of [crate-reviews.md](../crate-reviews.md).*

## In one paragraph

A table of eight StarFive JH7110 devices, with the clocks and resets each one needs. It also holds
the walk that brings one device up, reads its clocks and resets, and sets a rated clock's rate. The
table finds a device by the physical address its own registers start at. Every read and store goes
through a `Registers` trait the caller implements, so the crate never touches a register itself. It
is `no_std` with no `unsafe` and no pointer. By the ruling of 2026-12-24 (UTC), the
crate's code moved into `jh7110_clock_and_reset`, including `Device::bring_up` and the walk it uses,
and this crate has no release of its own. The tables below describe the crate before the fold. Its
Kani harnesses came after this review (Proofs). The combined crate's names round, not this crate's,
settles its names ([Names](#names)). The crate's text, README and manifest name no other project of
this tree.

## Identity

| item | value |
|---|---|
| crate | `jh7110_clock_and_reset_devices`, provisional |
| version | `0.1.0`; the move's first tag is `v0.1.0-pre.1` |
| edition, `rust-version` | 2024, 1.88 |
| license | `MIT OR Apache-2.0`, both texts at the crate root |
| `publish` | `false` |
| state | folds into `jh7110_clock_and_reset` (ruled 2026-12-24 UTC) and does not publish on its own |
| size | `src/lib.rs` of 997 lines, `src/tests.rs` of 861 |
| consumers in nife | `components` (the clock and reset server and its wire answer), by git revision |

## Public API

One module: the `Registers` trait, the `Device` table and its methods, and the types they return.

| group | items |
|---|---|
| table | `DEVICES` (`&'static [Device]`), `Device`, `Part`, `Device::at`, `Device::clock`, `Device::reset` |
| registers | `Registers`, `WindowName`, `USED_WINDOW_BYTES`, `Device::is_served_by` |
| walk | `Device::bring_up`, `Counts`, `BringUpError`, `Device::read_clock`, `Device::read_reset` |
| rate | `Device::set_rate`, `Rate` (with the accessors `before`, `after`, `parent_hertz` and `hertz`), `Error` |
| plans | `GMAC1_BRING_UP`, `PULSE_WIDTH_MODULATION_AUDIO_BRING_UP`, `AUDIO_DIRECT_MEMORY_ACCESS_BRING_UP` |

Types from `jh7110_clock_and_reset` in this crate's public signatures: `ClockId` and `System` (in
`Device::rated_clock`), and `Plan`, `System` and `SystemTopGroup` (in the three plan constants).
The fold makes them the combined crate's own types, and there `GMAC1_BRING_UP` is a `Gmac1BringUp`.

For [Decision 1 of the outside review](../../design/roadmap/1330-jh7110-clock-and-reset-devices-outside-review.md#decision-1-the-shape-of-devices-and-which-public-types-take-non_exhaustive),
ruled 2026-12-23 (UTC): the crate publishes `DEVICES` as `&'static [Device]`, `Part`,
`WindowName`, `Error`, `Device` and `Counts` take `#[non_exhaustive]`, and `Device` and `Counts`
keep their public fields. `BringUpError` also carries `#[non_exhaustive]`. `Rate`'s fields are
private, with the accessors `before`, `after`, `parent_hertz` and `hertz`.

For [Decision 2 of the outside review](../../design/roadmap/1330-jh7110-clock-and-reset-devices-outside-review.md#decision-2-the-methods-and-signatures-of-windows),
ruled 2026-12-23 (UTC): the trait is `Registers`, with its three methods `is_held`, `read` and
`write`, and no others. Its `read` and `write` methods take a `u32` offset, and
`USED_WINDOW_BYTES` is `u32`. The ruling ratifies the names `Registers`, `is_held`, `read`, `write`
and `WindowName`; the crate's other names stay in its names review.

Decided by the maintainer on 2026-12-12, provisional: the wire-word answer (`answer`, which turned
a request's words into a status and a reply word) stays with the clock and reset server in nife, so
the crate carries no wire format. That removed its dependencies on
`jh7110_clock_and_reset_contract` and `moho_abi` (nifeos/nife#4794).

## Proofs

The crate's 35 Kani harnesses came after this review, in `src/verification.rs`, each with a
falsification patch under `falsifications/`. They prove, for every device in the table, that its
walk stores only to the device's own words. `Device::clock` and `Device::reset` answer `None` for an
index past the device's own. `Device::read_clock` and `Device::read_reset` refuse that index with
an error and store nothing. A rate is at or below the request or refused with no store, including
PLL2's mode and feedback-divider refusals.

28 host tests drive every device's walk against arrays that behave as the silicon does. They cover
clocks before resets across domains, idempotence, an address that names no device, an index past
the device's own, no store outside the device's own words, and every set-rate refusal. The README's
example runs as a doctest. Nothing has run on silicon.

The hostile input here is small: a register base, an index and a rate, each checked against the
fixed table.

## Names

nife's `python3 helpers/name_release.py --draft jh7110_clock_and_reset_devices`, run with the crate
at `bab9ea6` copied under nife's `crates/`, lists 37 names: the two modules `tests` and
`verification`, ratified by the standing rule of 2026-11-20 (UTC), and 35 items. The list leaves
out the crate's own name, the methods of `Registers`, the public fields of `Device` and `Counts`,
the variants of `Part` and `WindowName`, and `NoRatedClock` and `NoRateAtOrBelow` of `Error`.
[Decision 2 of the outside review](../../design/roadmap/1330-jh7110-clock-and-reset-devices-outside-review.md#decision-2-the-methods-and-signatures-of-windows)
ratifies five more names: `Registers`, `is_held`, `read`, `write` and `WindowName`. This review left
the crate's other names provisional, including `Error`, `BringUpError` and the `Rate` accessors
`before`, `after`, `parent_hertz` and `hertz`. The combined crate names round replaces the
provisional names round: the rulings of 2026-12-26 (UTC) on
[partsfoundry/jh7110_clock_and_reset#71](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/71)
settle those names, `before` and `after` with new spellings, and that issue tracks applying them.

## Result of the gates

- `script/crate-standalone jh7110_clock_and_reset_devices`, run at the move: build and manifest
  pass. It failed on names, which stay provisional until the first publish, and on "no Kani
  harnesses", which the crate has since added (Proofs).
- `script/crate-move --dry-run`: clean, with the template's checks at `11d6d6bbf760`.

## Recommendation

Ready to move, with the README's stated limits: each device's plan is a constant, never the device
tree's `clocks` and `resets`, and nothing has run on silicon.

## Outstanding

| item | owner |
|---|---|
| The architect's reading, at the combined crate's next release ([partsfoundry/jh7110_clock_and_reset#73](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/73)). | architect |
| A bring-up of each device on a board. | maintainers, at the bench |
