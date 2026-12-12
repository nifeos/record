# Review package: `jh7110_audio_output`

*Name: provisional, minted by lane lane/jh7110-audio-output-review-package. The `jh7110_audio_output`
package of [crate-reviews.md](../crate-reviews.md).*

## In one paragraph

Sound out of the StarFive JH7110's headphone jack, as pure logic. The crate covers the
pulse-width-modulation converter (PWMDAC) that drives the jack, with its two registers, control
word, clock rate and pin routing. It also builds a looping descriptor chain for the chip's Synopsys
DesignWare AXI DMA engine, and it sizes and accounts for the ring a client writes into. A driver
stores what it computes; the crate never touches a register. It is `no_std`, has no `unsafe` and no
dependencies, and one Kani harness proves the range check under the descriptor chain. Every name is
provisional, as journey 5 allows until the first publish. The crate's text, README, manifest and
falsification patch name no other project of this tree.

## Identity

| item | value |
|---|---|
| crate | `jh7110_audio_output`, provisional |
| version | `0.1.0`; the move's first tag is `v0.1.0-pre.1` |
| edition, `rust-version` | 2024, 1.88 |
| license | `MIT OR Apache-2.0`, both texts at the crate root |
| `publish` | `false` |
| size | 1,912 lines of `src` in five files: `direct_memory_access.rs` 714, `ring.rs` 708, `converter.rs` 399, `lib.rs` 63, `verification.rs` 28 |
| consumers in nife | `components` and `kernel`, by path until the move |

## Public API

Three modules and no crate-root items.

| module | items |
|---|---|
| `converter` | the base address, compatible string and two register offsets; the control word's bits and shifts, `MAXIMUM_DIVIDER`, `PERIOD_CLOCKS`, `DIRECT_MEMORY_ACCESS_HANDSHAKE`; the `DutyCycle` enum; `control_word`, `sample_rate_hertz`, `nearest_divider`, `core_clock_hertz`, `stereo_word`; the pin constants, `FieldStore` with `apply`, and `pin_routing` |
| `direct_memory_access` | the base address, compatible string, channel count and channel; the common and per-channel register offsets as constants and functions; `channel_enable`, `channel_disable`, `channel_is_enabled`; the interrupt bits; `playback_configuration`, `PLAYBACK_CONTROL`; `Descriptor` with `words`; `ChainError`; `LoopingChain` with `new`, the two address functions, `descriptor`, `block_at`, `block_in_flight`, `start` and `stop` |
| `ring` | `Limits`, the default block and ring lengths, `MAXIMUM_RING_BLOCKS`, `MAXIMUM_COUNT`; `Geometry` with `ring_frames`; `adjust`; `Placement`, `Finished`; `Ring` with `new`, `geometry`, `is_running`, `free_frames`, `write`, `start`, `in_flight_slot`, `engine_at`, `stop` and `position` |

No public signature names a type from another crate. `FieldStore`, `Descriptor`, `Limits`,
`Geometry`, `Placement` and `Finished` have public fields; `LoopingChain` and `Ring` keep theirs
private. No type is `#[non_exhaustive]`, which the architect's reading at the first publish may
revisit.

## Proofs and falsification patches

One harness, with one patch, both written for the move.

| harness | what it proves |
|---|---|
| `an_accepted_range_lies_inside_the_region` | for every region and range of 64-bit addresses and lengths, the range check accepts exactly the ranges whose ends, summed without overflow, lie inside the region |

The patch drops the check on the range's end, and the harness fails under it.

The crate first borrowed this check from a crate of this tree. nifeos/nife#4793 gave it a private,
overflow-checked copy, with the harness, the patch and a host test of the wrapping cases, so the
crate leaves with no dependency (decided 2026-12-12 UTC, provisional, by the maintainer).

Not proved: the converter's arithmetic, the descriptor contents and the ring's accounting. 29 host
tests pin them, and the README's example runs as a doctest. Neither QEMU nor any board has run the
converter or this DMA engine, so nothing about the silicon is checked.

## Names

`python3 helpers/name_release.py --draft jh7110_audio_output` lists 96 names. The module name
`verification` is ratified as a standing name; the other 95 (the crate, its three modules and every
public item) are provisional. `DesignWare AXI DMA` and `PWMDAC` stay in the docs as the vendors'
names; the identifiers spell their words out.

## Result of the gates

All at nife `48a3dd0ad`, the merge of nifeos/nife#4793.

- `script/crate-standalone jh7110_audio_output`: the build on 1.88 for the host and the three
  bare-metal targets, the tests, the harness and its falsification all pass. It reports only names,
  which stay provisional until the first publish.
- `script/crate-move --dry-run`: clean, with the template's checks at `11d6d6bbf760`. The crate
  keeps its own `_typos.toml`, the template's with entries for `Synopsys` and the pin-mux field
  names `doen` and `dout`.

## Recommendation

Ready to move, with the README's stated limits. Nothing has run on a board, so the stereo word's
halves, the converter's queue depth, the silence value and the engine's mid-chain registers are
unconfirmed. The ring cannot see an engine that lapped it between two interrupts. The chain
assumes the engine is coherent with the processors' caches, and the converter's register meanings
come from one driver alone.

## Outstanding

| item | owner |
|---|---|
| The architect's reading and the names, at the first publish (step 16 of the crate-move runbook). | architect |
| A playback run on a board that settles the BUGS entries above. | maintainers, at the bench |
