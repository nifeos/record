# Review package: `jh7110_clock_and_reset_devices`

*Name: provisional, minted by lane lane/jh7110-clock-and-reset-devices-review-package. The
`jh7110_clock_and_reset_devices` package of [crate-reviews.md](../crate-reviews.md).*

## In one paragraph

A table of eight StarFive JH7110 devices, with the clocks and resets each one needs. It also holds
the walk that brings one device up, reads its clocks and resets, and sets a rated clock's rate. The
table finds a device by the physical address its own registers start at. Every read and store goes
through a `Windows` trait the caller implements, so the crate never touches a register itself. It is
`no_std` with no `unsafe` and no pointer, and it depends only on `jh7110_clock_and_reset` 0.1.0 from
crates.io. It has no Kani harness. Six names stand ratified ([Names](#names)); the others are
provisional, as journey 5 allows until the first publish. The crate's text, README and manifest name
no other project of this tree.

## Identity

| item | value |
|---|---|
| crate | `jh7110_clock_and_reset_devices`, provisional |
| version | `0.1.0`; the move's first tag is `v0.1.0-pre.1` |
| edition, `rust-version` | 2024, 1.88 |
| license | `MIT OR Apache-2.0`, both texts at the crate root |
| `publish` | `false` |
| size | `src/lib.rs` of 585 lines, `src/tests.rs` of 616 |
| consumers in nife | `components` (the clock and reset server and its wire answer), by path until the move |

## Public API

One module: the `Windows` trait, the `Device` table and its methods, and the types they return.

| group | items |
|---|---|
| table | `DEVICES`, `Device`, `Part`, `Device::at`, `Device::clock`, `Device::reset` |
| windows | `Windows`, `WindowName`, `USED_WINDOW_BYTES`, `Device::is_served_by` |
| walk | `Device::bring_up`, `Counts`, `Device::read_clock`, `Device::read_reset` |
| rate | `Device::set_rate`, `Rate`, `RateRefusal` |
| plans | `SECOND_ETHERNET_PORT_BRING_UP`, `PULSE_WIDTH_MODULATION_AUDIO_BRING_UP`, `AUDIO_DIRECT_MEMORY_ACCESS_BRING_UP` |

Types from other crates in public signatures: `jh7110_clock_and_reset::ClockId` and `System` (in
`Device::rated_clock`), and `Plan`, `System` and `SystemTopGroup` (in the three plan constants).
All come from a published crate.

For [Decision 1 of the outside review](../../design/roadmap/1330-jh7110-clock-and-reset-devices-outside-review.md#decision-1-the-shape-of-devices-and-which-public-types-take-non_exhaustive),
ruled 2026-12-23 (UTC): the crate publishes `DEVICES` as `&'static [Device]`, `Part`,
`WindowName`, `RateRefusal` (since replaced by `Error`), `Device` and `Counts` take
`#[non_exhaustive]`, and `Device` and `Counts` keep their public fields. Item 9 makes `Rate`'s
fields private with accessors.

For [Decision 2 of the outside review](../../design/roadmap/1330-jh7110-clock-and-reset-devices-outside-review.md#decision-2-the-methods-and-signatures-of-windows),
ruled 2026-12-23 (UTC): the ruling renames the trait `Windows` to `Registers`, keeps its three
methods `is_held`, `read` and `write`, and adds none. Its `read` and `write` methods take a `u32`
offset, and `USED_WINDOW_BYTES` is `u32`. The ruling ratifies the names `Registers`, `is_held`,
`read`, `write` and `WindowName`; the crate's other names stay in its names review.

Decided by the maintainer on 2026-12-12, provisional: the wire-word answer (`answer`, which turned
a request's words into a status and a reply word) stays with the clock and reset server in nife, so
the crate carries no wire format. That removed its dependencies on
`jh7110_clock_and_reset_contract` and `moho_abi` (nifeos/nife#4794).

## Proofs

None. 22 host tests drive every device's walk against arrays that behave as the silicon does. They
cover clocks before resets across domains, idempotence, an address that names no device, an index
past the device's own, no store outside the device's own words, and both set-rate refusals. The
README's example runs as a doctest. Nothing has run on silicon.

The hostile input here is small: a register base, an index and a rate, each checked against the
fixed table. A harness that every walk stores only inside the device's own words is the first
candidate, tracked as an issue in the crate's repository.

## Names

`python3 helpers/name_release.py --draft jh7110_clock_and_reset_devices` lists 22 names. One module name is
ratified as a standing name, and
[Decision 2 of the outside review](../../design/roadmap/1330-jh7110-clock-and-reset-devices-outside-review.md#decision-2-the-methods-and-signatures-of-windows)
ratifies five more names. The crate's other names are provisional.

## Result of the gates

- `script/crate-standalone jh7110_clock_and_reset_devices`: build and manifest pass. It fails on
  names, which stay provisional until the first publish, and on "no Kani harnesses".
- `script/crate-move --dry-run`: clean, with the template's checks at `11d6d6bbf760`.

## Recommendation

Ready to move, with the README's stated limits: each device's plan is a constant, never the device
tree's `clocks` and `resets`, and nothing has run on silicon.

## Outstanding

| item | owner |
|---|---|
| The architect's reading and the names, at the first publish (journey 5, step 16). | architect |
| `Device::bring_up` walks a plan itself; `jh7110_clock_and_reset` 0.1.0 has its own walk, which it should use before the first publish. | the crate's repository |
| A Kani harness for the walk's store bounds, with a falsification patch. | the crate's repository |
| A bring-up of each device on a board. | maintainers, at the bench |
