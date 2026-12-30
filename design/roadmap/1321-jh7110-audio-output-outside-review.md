---
status: BUILT
raised: 2026-12-12
built: 2026-12-17
delivered_by: partsfoundry/jh7110_audio_output#1
milestone_dependencies: 857
decision_dependencies: 329
machine_requirements: none for the items; a VisionFive 2 for the playback run the review leaves open
specific_machine: none
needs_person: yes
---
# 1321. `jh7110_audio_output`: what an outside maintainer would fix before its first release

Raised by the outside review of step 11a of [the crate move](../../notes/crate-move.md) (run the
outside review), read-only on `partsfoundry/jh7110_audio_output` at `ffa124d`, where `check` and
`proofs` are green. The review changed nothing in the crate repository; later lanes built its items
in [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1),
and [Finding status](#finding-status) says where each stands.

The baseline is [the review package](../../notes/crate-reviews/jh7110-audio-output.md)
(nifeos/record#606). The review reopens none of what it settles: the crate's private range check
(decided 2026-12-12 UTC), the six limits its README states, and the provisional names. The package
left `#[non_exhaustive]` open, so this review treats it as open.

Reuse: the template `partsfoundry/crate-workflows` at v18 (`c1720490bbfd`) and its nine workflows,
its `standalone.py`, Kani, cargo-mutants 27.1.0, and the crate's own harness and host tests. No new
tool.

## Goal

A stranger who finds `jh7110_audio_output` can trust every sentence its README states about proofs,
and can see its example compile under `cargo test`. No input a caller passes, whether a geometry, a
channel or a descriptor index, panics the crate or makes it program the wrong channel or block. A
board other than the VisionFive 2 can use the pin routing, and every refusal says which cause it
is.

## What was checked, and how

- Clippy and `cargo doc` with `-D warnings` run clean. The library builds for
  `riscv64imac-unknown-none-elf`, `aarch64-unknown-none-softfloat` and `x86_64-unknown-none`.
- 29 host tests pass, and no doctest runs (item 2).
- The one Kani harness, `an_accepted_range_lies_inside_the_region`, passes in 1.4 seconds at about
  145 MB, and its falsification patch turns it red at its own assertion. The review replayed the
  patch with the harness's full `verification::` name.
- With `publish = false` removed, the template's `standalone.py` passes.
- cargo-mutants 27.1.0 made 404 mutants: 354 caught, 9 unviable and 2 timeouts, where `+=` became
  `*=` in a loop that then never ends. About 30 survive outside the proof module, which
  cargo-mutants counts as missed and the figures leave out.
- Probe tests reproduced every arithmetic finding of item 5.
- `docs/stranger-test.md` reads `Last run: none`. That is step 12, so it is no finding here.

Not run: anything on a board. Not verified: the bit layout of the DesignWare AXI DMA engine's
registers (BUGS).

## Prior art

| where | shape | what a reader coming from it will miss here |
|---|---|---|
| `jh71xx-pac` 0.11.1 (27,462 downloads, 927 recent) | an svd2rust `dma` register block | nothing for the PWMDAC; no chain, ring or rate arithmetic |
| `jh71xx-hal` 0.7.2 (15,508 downloads, 831 recent) | a HAL over that access crate | no DMA and no audio module |

The review found no PWMDAC crate and no DesignWare AXI DMA chain crate on crates.io. The verdict:
the only crate in its space, with no unsafe code, one proof, and a chip-level PWMDAC model plus a
looping chain. It becomes best in class once the P1 hardening lands; today the arithmetic of item
5 falls short of its sister crates.

## The items

Each item: what is wrong, where, why it matters, the fix, effort (XS under an hour, S under a day,
M a few days), and the door. A name or a signature is two-way until the first publish and one-way
after it.

### P0: before the first tag

1. The README's "What is proven" overstates the proof. It says a chain that `LoopingChain::new`
   accepts "keeps its descriptors and its ring inside the DMA region". The one harness proves the
   private range check `region_contains` in `src/direct_memory_access.rs`, and nothing about `new`,
   `descriptor` or `block_physical_address`. A reader relies on a proof that does not exist. Fix:
   narrow the sentence to what the harness proves, or add a harness over `new` and `descriptor(i)`
   for every `i` below the block count. S. Two-way.

2. The README's example never runs. `src/lib.rs` has no `#[doc = include_str!("../README.md")]`,
   so `cargo test` runs no doctest, though the package says the example runs as one. The example
   can drift with no gate; it compiles today. `jh7110_watchdog` and `jh7110_pci_express` both carry
   the line. Fix: add it. XS. Two-way.

### P1 and P2

Items 3 to 11 come before 0.1.0, and items 12 to 14 may follow it. They are in
[the appendix](1321-jh7110-audio-output-outside-review/before-the-release.md).

## Decisions

### Item 7: the board's pads and the duty cycle become parameters

Ruled 2026-12-13 (UTC): option A, built by
[partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1).
`converter::pin_routing` takes a `StereoPads` pair, with `VISIONFIVE_2_JACK` for the VisionFive 2
jack, and `converter::control_word` takes a `DutyCycle`. The chip's facts stay in the crate, and the
board's facts become the caller's.

Door: one-way at publish. Adding a parameter after 0.1.0 breaks every caller, while a constant for
one board costs nothing to keep. §329 (one error convention for the library crates) states the
house reason for the stricter choice on a close call.

## Finding status

- Item 1 (P0), the README's proof claim: Done,
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1). The README now states that Kani proves the range check
  alone, and a host test checks every descriptor of chains of 2, 3 and 64 blocks.
- Item 2 (P0), the README example as a doctest: Done,
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1). `src/lib.rs` includes `README.md` under
  `#[cfg(doctest)]`, and `cargo test` runs the one doctest.
- Item 3 (P1), `ChainError`: Done,
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1). It implements `Display` and `core::error::Error`, is
  `#[non_exhaustive]`, and gives overlap its own variant.
- Item 4 (P1), `Option` for refusals with more than one cause: Done,
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1). `control_word`, `sample_rate_hertz` and `adjust`
  return `Result` with error enums of the crate.
- Item 5 (P1), unchecked arithmetic on caller input: Done,
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1). Constructors and accessors refuse a zero divider, a
  channel at or above `CHANNELS`, a zero-frame block, too few blocks, a zero rate and an index past
  the ring, and use checked or saturating arithmetic.
- Item 6 (P1), validate descriptor fields at construction: Done,
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1). `Descriptor`'s fields are private.
- Item 7 (P1), pin routing and duty cycle: Done, ruled A (see [Decisions](#decisions)) and built by
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1).
- Item 8 (P1), terms of a contract the crate does not define: Done,
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1). The documentation states each term in the crate's own
  words.
- Item 9 (P1), mutation gaps: Done,
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1). Tests cover a three-block chain and the boundaries,
  and every exemption in `.github/mutants-exempts` carries its reason.
- Item 10 (P1), names: Done, ruled in the names round of 2026-12-13 (UTC) and applied by
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1). `DividerError`, `Channel`, `ChainError::Overlap`,
  `GeometryError`, `AdjustError`, `Pad`, `PadError`, `LAST_PAD`, `StereoPads` and
  `VISIONFIVE_2_JACK` are the new public names.
- Item 11 (P1), `#[non_exhaustive]`: Done, ruled 2026-12-13 (UTC) and built by
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1). Every error enum and `Placement` and `Finished` are
  `#[non_exhaustive]`; `DutyCycle` and `Limits` stay exhaustive.
- Item 12 (P2), `unsafe_code = "forbid"`: Done,
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1). The manifest carries the lint.
- Item 13 (P2), `no-std::no-alloc`: Done,
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1). The manifest carries the category.
- Item 14 (P2), a fuzz target: Done,
  [partsfoundry/jh7110_audio_output#1](https://github.com/partsfoundry/jh7110_audio_output/pull/1). `fuzz/fuzz_targets/jh7110_audio_output_ring.rs`
  drives the ring state machine.

## Done when

- Items 1 and 2 closed before the first tag.
- Items 3 to 11 closed before 0.1.0.
- The full `mutation` run passed, and every exemption in `.github/mutants-exempts` carries its
  reason.
- The open decision is ruled (see [Decisions](#decisions)).

## BUGS

- The review checked the DMA engine's bit layout against its memory of the Linux driver, not
  against the source text. The bits: the peripheral at bit 11 of CFG2,
  flow control at bit 32, handshake select at bit 36, the completion interrupt at bit 58, link valid
  at bit 63, and the error mask `0x3f7fe0`. No one has verified that check.
- Most survivors where `|` became `^` join disjoint bits and look equivalent. The review did not
  verify them one by one.
- No board has run the crate. The halves of the stereo word, the converter's queue depth, the
  silence value, the link-pointer and source-address readings in the middle of a chain, and cache
  coherence all wait for one.
- The crates.io figures are a point reading and will drift.

## Follow-on

- **Recorded.** A playback run on a board, the one [the review
  package](../../notes/crate-reviews/jh7110-audio-output.md#outstanding) names, which settles the
  hardware rows of BUGS above.

## First publish

Each condition of [the publishing rule](../../notes/first-publish.md), met or open, with its source:
[the first-publish appendix](1321-jh7110-audio-output-outside-review/first-publish.md). The soak judgment reads the pre-release tag `v0.1.0-pre.3`, at `3cea3ae`.

## Index row

An outside review of `jh7110_audio_output` before its first tag. Two P0 items: a README proof claim
wider than the one harness, and an example that never runs as a doctest. Nine P1 items follow, among
them unchecked arithmetic on caller input, refusals that hide their cause, and one design fork for
the architect: whether the board's pads and the duty cycle become parameters. Three P2 items
complete it.
