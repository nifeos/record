---
status: BUILT
raised: 2026-12-23
built: 2026-12-28
delivered_by: partsfoundry/jh7110_audio_output#31, partsfoundry/jh7110_audio_output#32, partsfoundry/jh7110_audio_output#33, partsfoundry/jh7110_audio_output#36, partsfoundry/jh7110_audio_output#41, partsfoundry/jh7110_audio_output#43
milestone_dependencies: 1321, 1129
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1333. `jh7110_audio_output`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/jh7110_audio_output` covers commit `b8f4e21`, version
`0.1.0-pre.2`, under milestone 1129 (the combine review: each crate's interface against the best
in its space). [Its block](1129-crate-interfaces-best-in-class.md) sets the form. The baseline is
milestone 1321 (what an outside maintainer would fix before its first release),
[its block](1321-jh7110-audio-output-outside-review.md) and the cleared package
[`notes/crate-reviews/jh7110-audio-output.md`](../../notes/crate-reviews/jh7110-audio-output.md).
The crate moved to partsfoundry after 1129 measured its scope and joins at its move.

Two rulings of 2026-12-13 (UTC) stand, and this review does not reopen them: item 7 of 1321, the
caller names the pads and the duty cycle; and item 11, `DutyCycle` and `Limits` stay exhaustive.

Reuse: the prior-art table below.

## Finding status

Each line reads against `main` at `3cea3ae`.

- P0-1, register offsets: Done,
  [partsfoundry/jh7110_audio_output#31](https://github.com/partsfoundry/jh7110_audio_output/pull/31).
- P0-2, `ChainError` causes: Done,
  [partsfoundry/jh7110_audio_output#32](https://github.com/partsfoundry/jh7110_audio_output/pull/32).
- P0-3, `core_clock_hertz` and `Channel::new` answer `Option` for a refusal: Done,
  [partsfoundry/jh7110_audio_output#31](https://github.com/partsfoundry/jh7110_audio_output/pull/31) and
  [partsfoundry/jh7110_audio_output#32](https://github.com/partsfoundry/jh7110_audio_output/pull/32).
- P0-4, the bare divider: Done,
  [partsfoundry/jh7110_audio_output#31](https://github.com/partsfoundry/jh7110_audio_output/pull/31).
- P0-5, `Placement.first`: Done,
  [partsfoundry/jh7110_audio_output#41](https://github.com/partsfoundry/jh7110_audio_output/pull/41).
- P0-6, `Ring::position`: Done,
  [partsfoundry/jh7110_audio_output#41](https://github.com/partsfoundry/jh7110_audio_output/pull/41).
- P0-7, `FieldStore`: Done,
  [partsfoundry/jh7110_audio_output#31](https://github.com/partsfoundry/jh7110_audio_output/pull/31).
- P0-8, the `adjust` arguments: Done,
  [partsfoundry/jh7110_audio_output#36](https://github.com/partsfoundry/jh7110_audio_output/pull/36).
- P0-9, `LoopingChain::new`: Done,
  [partsfoundry/jh7110_audio_output#33](https://github.com/partsfoundry/jh7110_audio_output/pull/33).
- P0-10, the chain's channel: Done,
  [partsfoundry/jh7110_audio_output#32](https://github.com/partsfoundry/jh7110_audio_output/pull/32).
- P0-11, the names: Done,
  [partsfoundry/jh7110_audio_output#43](https://github.com/partsfoundry/jh7110_audio_output/pull/43).
- P0-12, the engine slot: Done,
  [partsfoundry/jh7110_audio_output#41](https://github.com/partsfoundry/jh7110_audio_output/pull/41).
- P1-1, the value types: Done,
  [partsfoundry/jh7110_audio_output#31](https://github.com/partsfoundry/jh7110_audio_output/pull/31),
  [partsfoundry/jh7110_audio_output#32](https://github.com/partsfoundry/jh7110_audio_output/pull/32),
  [partsfoundry/jh7110_audio_output#33](https://github.com/partsfoundry/jh7110_audio_output/pull/33),
  [partsfoundry/jh7110_audio_output#36](https://github.com/partsfoundry/jh7110_audio_output/pull/36) and
  [partsfoundry/jh7110_audio_output#41](https://github.com/partsfoundry/jh7110_audio_output/pull/41).
- P1-2, the examples: Done,
  [partsfoundry/jh7110_audio_output#31](https://github.com/partsfoundry/jh7110_audio_output/pull/31),
  [partsfoundry/jh7110_audio_output#32](https://github.com/partsfoundry/jh7110_audio_output/pull/32),
  [partsfoundry/jh7110_audio_output#33](https://github.com/partsfoundry/jh7110_audio_output/pull/33),
  [partsfoundry/jh7110_audio_output#36](https://github.com/partsfoundry/jh7110_audio_output/pull/36) and
  [partsfoundry/jh7110_audio_output#41](https://github.com/partsfoundry/jh7110_audio_output/pull/41).
- P1-3, the package: Done,
  [partsfoundry/jh7110_audio_output#31](https://github.com/partsfoundry/jh7110_audio_output/pull/31).
- P1-4, `Ring::write` lacks `#[must_use]`: Done,
  [partsfoundry/jh7110_audio_output#41](https://github.com/partsfoundry/jh7110_audio_output/pull/41).
- P2-1, the descriptor iterator: Will not fix: ruled 2026-12-28
  ([provisional](https://github.com/nifeos/record/pull/1025#issuecomment-8135189118)); it may follow
  0.1.0 as a two-way addition.
- P2-2, the rates: Will not fix: ruled 2026-12-28
  ([provisional](https://github.com/nifeos/record/pull/1025#issuecomment-8135189118)); it may follow
  0.1.0 as an optional adapter, once the shared feature-name ruling settles its feature name.

## Open decisions

None. The review finds that the crate stays standalone, and D1 to D12 have rulings under the
one-way doors below.

## Goal

A stranger with a JH7110 board picks this crate over porting Linux's two drivers and the Zephyr DMA
driver. Its register offsets are `u32`, and its errors name each cause. A divider cannot be zero or
past 512 in its type. The ring request and the chain layout name each quantity, and its ring and
chain values name what each part is.

## What the review read and ran

[The appendix](1333-jh7110-audio-output-release-review/what-was-checked.md) holds the files, the
commands, their results and the comparators.
[A second appendix](1333-jh7110-audio-output-release-review/api-guidelines.md) marks the 54
guideline items.

## Prior art

Measured from the crates.io API on 2026-12-23 (UTC). No Rust crate solves the same problem, so no
same-problem crate ranks. The six Rust rows are neighbors or integration targets, measured and read
as named. No BSD tree has a driver for either block (searched on 2026-12-23 UTC), so Linux and
Zephyr set the outside-Rust bar. The two `jh71xx` crates are GPL-3.0-only and were read for
interface shape only. The review recommends that the crate stays standalone: no crate on crates.io
drives the JH7110's PWMDAC, or keeps the accounts of its DMA ring.

| crate or system | role | version read | total | 90 days | reverse dependencies | version read released |
|---|---|---|---|---|---|---|
| `jh71xx-pac` | neighbor: the same chip's register blocks, including the DMA engine | 0.11.1 | 27,752 | 1,164 | 1 | 2025-03-04 |
| `jh71xx-hal` | neighbor: a HAL over that access crate, with PWM, clocks and GPIO but no audio or DMA chain | 0.7.2 | 15,787 | 1,074 | 2 | 2025-03-23 |
| `jh7110_clock_and_reset` | integration: the same chip's clock and reset generator | 0.1.1 | 28,685 | 28,685 | 1 | 2026-12-15 |
| `dasp_ring_buffer` | neighbor: an audio PCM ring buffer, with no device or DMA accounting | 0.11.0 | 7,636,496 | 1,063,258 | 16 | 2020-05-29 |
| `embedded-dma` | integration: traits for DMA buffers | 0.2.0 | 4,941,857 | 795,479 | 36 | 2022-02-02 |
| `fugit` | integration: typed rates | 0.6.0 | 7,408,061 | 1,704,433 | 156 | 2026-09-07 |
| Linux `sound/soc/starfive/jh7110_pwmdac.c`, `drivers/dma/dw-axi-dmac/dw-axi-dmac-platform.c` and `dw-axi-dmac.h` | outside Rust | v6.12 | | | | |
| Zephyr `drivers/dma/dma_dw_axi.c` | outside Rust | `ea54424bc5f4` | | | | |

### What `jh7110_audio_output` does better

- Than `jh71xx-pac`: it computes the PWMDAC control word, rate and pin-routing stores, and the DMA
  chain and ring accounting. The access crate names every register and no sequence, and has no
  PWMDAC block.
- Than `jh71xx-hal`: it drives the headphone jack's PWMDAC and the DMA chain. The HAL's `pwm`
  module drives the OpenCores PWM, and it has no audio or DMA chain.
- Than Linux v6.12: it computes any divider nearest a wanted rate. Linux's
  `jh7110_pwmdac_hw_params` switches over seven fixed rates and returns `-EINVAL` for any other.
  The crate takes the pads and the duty cycle from the caller, where Linux fixes the center duty
  cycle and reads pads through pin control. It has no `unsafe` and a proof of its range check.
- Than Zephyr at `ea54424bc5f4`: it takes the region and ring from the caller and links the last
  descriptor back to the first. Zephyr uses a fixed descriptor pool, ends the chain with `LLI_LAST`
  and checks no caller region. It has no `unsafe`, no device model and no dependency.
- Than `dasp_ring_buffer`: no allocator and no `std` or `alloc`. The ring accounts for the engine's
  block in flight and the frames played as silence, where the comparator is a generic PCM ring
  buffer with no device.
- Than `embedded-dma`: no `unsafe` trait and no raw pointer. The crate computes descriptors and
  values and moves no memory.

## The items

Effort is S (half a day), M (a day or two) or L (longer). An item is P0 here when it changes a
type, an argument list or a name that 0.1.0 would publish.

### P0: the 0.1.0 interface

#### P0-1. Register offsets are `usize`

Verified in source.
`converter::SAMPLE_PORT`, `CONTROL`, `PIN_OUTPUT_ENABLE`, `PIN_OUTPUT_SELECT` and
`FieldStore::offset` are `usize`. `direct_memory_access::CONFIGURATION`, `CHANNEL_ENABLE`, `RESET`,
the seven `channel_*` functions, and the offset half of the `LoopingChain::start` and `stop` pairs
are `usize` too. The D1 of milestone 1212 (`jh7110_clock_and_reset`: the release review's findings),
ruled 2026-12-01 (UTC), sets `u32` for every register offset in partsfoundry. The register-access
ruling of 2026-12-20 (UTC) repeats it.
Change: `u32` for every one of them. Door: settled by D1 of 1212 (recorded as D1 here). Effort: S.

#### P0-2. `ChainError` folds distinct causes into one variant

Verified in source.
`BlockSize` covers a block of no frames and a block above `MAXIMUM_BLOCK_ITEMS`. `NotAligned`
covers descriptors off 64 bytes and a ring off 4 bytes. `OutsideRegion` covers descriptors and the
ring leaving the region. Decision 0329 (one error convention for the library crates), rule 5, gives
each cause its own variant.
Change: split into `ZeroBlockFrames`, `TooManyBlockFrames`, `DescriptorsNotAligned`,
`RingNotAligned`, `DescriptorsOutsideRegion` and `RingOutsideRegion`; keep `TooFewBlocks` and
`Overlap`. Door: settled by section 329 rule 5 (recorded as D2). Effort: S.

#### P0-3. `core_clock_hertz` and `Channel::new` answer `Option` for a refusal

Verified in source.
`converter::core_clock_hertz` returns `Option<u64>` and gives `None` for a divider of 0. Its doc
says "`None` for a divider of 0", and a test calls it. `direct_memory_access::Channel::new`
returns `Option<Channel>` and gives `None` for an index of `CHANNELS` or more, where `Pad::new`
refuses the same kind of input with `Result<Self, PadError>`. Decision 0329 rule 1 reserves
`Option` for an absence with one cause, and both inputs decide a refusal.
Change: return `Result<u64, DividerError>`, `Err(DividerError::Zero)` for either divider of 0, and
`Result<Channel, ChannelError>`, `Err(ChannelError::PastChannels)` for an index of `CHANNELS` or
more; add `ChannelError` and its variant, and an `# Errors` section to each; change the doc, test
and README example. Door: settled by section 329 rule 1 (recorded as D3). Effort: S.

#### P0-4. A divider is a bare `u32` and two functions re-check it

Verified in source.
`control_word` and `sample_rate_hertz` take a `u32` divider and both re-check 1 to
`MAXIMUM_DIVIDER`. `nearest_divider` returns a bare `u32`. `jh7110_clock_and_reset` D7 made a
`ClockWord` newtype for the same reason.
Change: a `Divider` newtype with `Divider::new(u32) -> Result<Divider, DividerError>` and
`Divider::get(self) -> u32`; `control_word(divider: Divider, duty: DutyCycle) -> u32` and
`sample_rate_hertz(core_hertz: u64, divider: Divider) -> u64` become infallible, and
`nearest_divider` returns `Divider`. Door: one-way (D4), ruled 2026-12-25 (UTC): option A.
Effort: S.

#### P0-5. `Placement.first` is an unnamed pair

Verified in source.
`ring::Placement::first` is `(u32, u32)`, a frame slot and a frame count a caller can swap.
Change: a `FrameRun` type with private `slot` and `frames` fields and const accessors `slot()` and
`frames()`; `Placement::first: FrameRun`. Door: one-way (D5), ruled 2026-12-25 (UTC): option A.
Effort: S.

#### P0-6. `Ring::position` returns an unnamed pair

Verified in source.
`ring::Ring::position` returns `(u64, u64)`, the client's played frames and the silence frames,
which a caller can swap.
Change: a `Position` type with private `played_frames` and `silence_frames` fields and const
accessors of those names; `position()` returns `Position`. Door: one-way (D6), ruled 2026-12-25
(UTC): option A. Effort: S.

#### P0-7. `FieldStore` is exhaustive with public fields

Verified in source.
`converter::FieldStore` has public fields and no `#[non_exhaustive]`, so a caller can build a store
whose value is outside its mask or assign to the fields of one the crate returns. A new field
would break every literal and exhaustive pattern. Change: make the `offset`, `mask` and `value`
fields private and add const accessors `offset()`, `mask()` and `value()`. Item 11's ruling does
not name `FieldStore`. Door: one-way (D7), ruled 2026-12-25 (UTC): option B. Effort: XS.

#### P0-8. `adjust` takes four adjacent `u32` arguments

Verified in source.
`ring::adjust` takes `rate_hertz`, `frame_bytes`, `ring_frames` and `block_frames` as four adjacent
`u32` values, so a swap compiles and can silently resize the ring.
Change: a `Request` type in the shape 1212's D3 ruled, `#[non_exhaustive]` with private fields,
built by `Request::new()` and `with_rate_hertz`, `with_frame_bytes`, `with_ring_frames` and
`with_block_frames`, with const accessors of those four names; `0` keeps today's default meaning;
`adjust(&Limits, Request)`. Door: one-way (D8), ruled 2026-12-25 (UTC): option A. Effort: S.

#### P0-9. `LoopingChain::new` takes six positional arguments

Verified in source.
`LoopingChain::new` takes `region_base`, `region_size`, `descriptors`, `ring`, `block_frames` and
`blocks`, four adjacent `u64` values and two adjacent `u32` values, so a swap compiles.
Change: a `ChainLayout` in the shape 1212's D3 ruled, `#[non_exhaustive]` with private fields,
built by `ChainLayout::new()` and one `with_` method for each of
`region_base_physical_address`, `region_size_bytes`, `descriptors_physical_address`,
`ring_physical_address`, `block_frames` and `blocks`. The six const accessors return the value, or
`None` while the field is unset. `ChainLayout::new()` leaves every field
unset, and `LoopingChain::new` refuses a layout with any field unset, with its own `ChainError`
variant for each field: `MissingRegionBase`, `MissingRegionSize`, `MissingDescriptors`,
`MissingRing`, `MissingBlockFrames` and `MissingBlocks`. It refuses an unset field before its other
checks, so a caller cannot leave an address at 0 and have it accepted; and
`LoopingChain::new(layout: ChainLayout)`. Door: one-way (D9), ruled 2026-12-25 (UTC): option A.
Effort: S.

#### P0-10. `LoopingChain::start` and `stop` hard-code channel 0

Verified in source.
Both build stores for `CHANNEL`, channel 0, while `Channel` names four channels and every channel
offset takes one; a driver on channel 1 cannot use either.
Change: `start(&self, channel: Channel)` and `stop(&self, channel: Channel)`, using the argument in
each channel store. Door: one-way (D10), ruled 2026-12-25 (UTC): option A. Effort: S.

#### P0-11. Names that break the register and mask rules

Verified in source.
`design/naming.md` says a register offset ends `_REGISTER` and a mask of several bits ends `_MASK`.
The constants `SAMPLE_PORT`, `CONTROL`, `CONFIGURATION`, `CHANNEL_ENABLE`, `RESET`,
`PIN_OUTPUT_ENABLE` and `PIN_OUTPUT_SELECT` lack it. `channel_source_physical_address` returns an
offset, not an address, and the other `channel_*` offset functions also lack `_REGISTER`.
`INTERRUPT_ERRORS` is a mask without `_MASK`.
Change: `SAMPLE_PORT_REGISTER`, `CONTROL_REGISTER`, `CONFIGURATION_REGISTER`,
`CHANNEL_ENABLE_REGISTER`, `RESET_REGISTER`, `PIN_OUTPUT_ENABLE_REGISTER`,
`PIN_OUTPUT_SELECT_REGISTER`, `INTERRUPT_ERROR_MASK`, and the seven functions
`channel_source_address_register`, `channel_configuration_register`,
`channel_link_pointer_register`, `channel_interrupt_status_enable_register`,
`channel_interrupt_status_register`, `channel_interrupt_signal_enable_register` and
`channel_interrupt_clear_register`. Item 10 of milestone 1321 (what an outside maintainer would fix
before its first release) brought this list to the 2026-12-13 (UTC) round. The record does not say
why these names stayed. The suffix rule is older than the round, so this is a reopening on
comparator evidence, not a recheck against a later rule. Door: one-way naming (D11), ruled
2026-12-25 (UTC): option A, the renames above, built by partsfoundry/jh7110_audio_output#43.
Evidence: `e1000e_ethernet` and `designware_ethernet_quality_of_service` name offsets `_REGISTER`
and masks `_MASK`; Linux and Zephyr name the same registers with neither public suffix. Effort: S.
Note that
`IDLE_WAIT_MICROSECONDS` and `RESET_REGISTER` stay: one is the timeout and one the reset register a
driver needs, though no crate function reads them.

#### P0-12. `Ring::engine_at` treats a slot past the ring as no finished block

Verified in source and by a run.
On a ring of 8 blocks, `engine_at(0)` and `engine_at(99)` both answer `Finished { count: 0 }`, and a
stopped ring does the same. Rule 1 of section 329 makes what the input decides a refusal.
Change: answer `Result<Finished, EngineSlotError>` with `EngineSlotError::PastRing` for a slot at or
past the block count and an `# Errors` section. The slot is checked first, so a stopped ring refuses
a slot past the ring too. A stopped ring and the slot in flight answer `Ok(Finished { count: 0 })`
otherwise. Door: one-way (D12), ruled 2026-12-25 (UTC): option A. Effort: S.

### P1 and P2

The P1 and P2 items are in [the appendix](1333-jh7110-audio-output-release-review/later-items.md).
Each is a two-way fix or addition.

### Measured performance

Not run: the interface does not shape performance. Each public function is constant arithmetic over
a word, a loop of at most 512 dividers when a client opens the ring, or a walk of the chain's blocks
once per block interrupt. The crate allocates nothing and does no I/O. A board run measures the
audio, not this crate.

## One-way doors

- D1, the offset width (P0-1). Ruled 2026-12-01 (UTC) by D1 of
  [1212](1212-jh7110-clock-and-reset-release-review.md#one-way-doors): `u32` for every register
  offset in partsfoundry.
- D2, the error variants (P0-2). Ruled by section 329 rule 5.
- D3, the rate and channel refusals (P0-3). Ruled by section 329 rule 1.
- D4, the divider newtype (P0-4). Ruled 2026-12-25 (UTC): option A, a `Divider` newtype: a zero
  or too-wide divider cannot be passed and two functions lose their checks
  ([partsfoundry/jh7110_audio_output#31](https://github.com/partsfoundry/jh7110_audio_output/pull/31)).
- D5, the first run (P0-5). Ruled 2026-12-25 (UTC): option A, `FrameRun` with private fields and
  const accessors; built by
  [partsfoundry/jh7110_audio_output#41](https://github.com/partsfoundry/jh7110_audio_output/pull/41).
- D6, the position (P0-6). Ruled 2026-12-25 (UTC): option A, `Position` with private fields and
  const accessors; built by
  [partsfoundry/jh7110_audio_output#41](https://github.com/partsfoundry/jh7110_audio_output/pull/41).
- D7, `FieldStore` growth (P0-7). Ruled 2026-12-25 (UTC): option B, private fields with const
  accessors `offset()`, `mask()` and `value()`; built by
  [partsfoundry/jh7110_audio_output#31](https://github.com/partsfoundry/jh7110_audio_output/pull/31).
- D8, the `adjust` arguments (P0-8). Ruled 2026-12-25 (UTC): option A, `Request` in the shape
  1212's D3 ruled, with private fields, `new()`, four `with_` methods, const accessors and
  `#[non_exhaustive]`; built by
  [partsfoundry/jh7110_audio_output#36](https://github.com/partsfoundry/jh7110_audio_output/pull/36).
- D9, the chain layout (P0-9). Ruled 2026-12-25 (UTC): option A, `ChainLayout` in the shape 1212's
  D3 ruled, with private fields, `new()`, one `with_` method for each field, const accessors and
  `#[non_exhaustive]`. `LoopingChain::new` refuses a layout with any field unset, with
  `MissingRegionBase`, `MissingRegionSize`, `MissingDescriptors`, `MissingRing`,
  `MissingBlockFrames` and `MissingBlocks`, before its other checks; built by
  [partsfoundry/jh7110_audio_output#33](https://github.com/partsfoundry/jh7110_audio_output/pull/33).
- D10, the chain's channel (P0-10). Ruled 2026-12-25 (UTC): option A, pass `Channel` to `start`
  and `stop`; built by
  [partsfoundry/jh7110_audio_output#32](https://github.com/partsfoundry/jh7110_audio_output/pull/32).
- D11, the names (P0-11). Ruled 2026-12-25 (UTC): option A, the renames listed at P0-11; built by
  [partsfoundry/jh7110_audio_output#43](https://github.com/partsfoundry/jh7110_audio_output/pull/43).
- D12, the engine slot (P0-12). Ruled 2026-12-25 (UTC): option A, return
  `Result<Finished, EngineSlotError>` with `PastRing` for a slot at or past the block count,
  checked first so a stopped ring refuses such a slot too; built by
  [partsfoundry/jh7110_audio_output#41](https://github.com/partsfoundry/jh7110_audio_output/pull/41).

## Names

The names round of 2026-12-13 (UTC) ruled the names the review read. The ruling of 2026-12-25
(UTC) on [partsfoundry/jh7110_audio_output#24](https://github.com/partsfoundry/jh7110_audio_output/issues/24#issuecomment-8056098303)
ratifies the names the review adds and the renames of D11, with the six missing-field variants
named `Missing*` as P0-9 gives them. The pull requests that the finding status cites build them,
except the P2-1 names, which wait for that addition, and
[partsfoundry/jh7110_audio_output#43](https://github.com/partsfoundry/jh7110_audio_output/pull/43)
builds the renames. [The appendix](1333-jh7110-audio-output-release-review/provisional-names.md)
lists them.

## Evidence for the shared decisions

[The appendix](1333-jh7110-audio-output-release-review/shared-decisions.md) gives this crate's
evidence for each shared decision.

## Follow-on

- **Done.** The P0 and P1 findings and their names, by the pull requests that the finding status
  cites.
- **Recorded.** P2-1 and P2-2, additions that may follow 0.1.0.
- **Recorded.** The playback run on a board that
  [the review package](../../notes/crate-reviews/jh7110-audio-output.md#outstanding) names and the
  hardware rows of [1321's BUGS](1321-jh7110-audio-output-outside-review.md#bugs).

## Done when

The review is done once its P0 and P1 items read Done or Will not fix, D1 to D12 have rulings, the
names round has ratified its new names, and `script/review-status` lists BUILT.

## BUGS

- The review ran no benchmark and no board; the hardware questions in 1321's BUGS stay open.
- The review read `jh71xx-pac` and `jh71xx-hal` for interface shape only; both are GPL-3.0-only.
- No BSD driver for either block was found in OpenBSD, FreeBSD or NetBSD on 2026-12-23 (UTC); a
  search result is not proof of absence.
- The crates.io figures are a point reading and will drift.

## Index row

The release review of `jh7110_audio_output` against three neighbor crates, three integration crates,
Linux v6.12 and Zephyr. Twelve interface changes come before the first published version, and they
are on the crate's `main` for 0.1.0. They are `u32` register offsets, one error variant per cause,
refusals as `Result`, private `FieldStore` fields and a checked divider. Named types follow for
a run, a position, the request and the chain layout, and a refusal for an engine slot past the
ring. The two store sequences take a channel, and the names follow the register rules. D1 to D12
have rulings, and the names stand ratified.
