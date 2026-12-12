---
status: PARTIAL
raised: 2026-12-12
milestone_dependencies: 857
decision_dependencies: 329
machine_requirements: none for the items; a VisionFive 2 for the playback run the review leaves open
specific_machine: none
needs_person: yes
---
# 1321. `jh7110_audio_output`: what an outside maintainer would fix before its first release

Raised by the outside review of step 11a of [the crate move](../../notes/crate-move.md) (run the
outside review), read-only on `partsfoundry/jh7110_audio_output` at `ffa124d`, where `check` and
`proofs` are green. It changes nothing in the crate repository; it lists what the next lanes
change, and the one design fork the architect must rule before the crate publishes.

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

## Open decisions

### Item 7: the board's pads and the duty cycle become parameters

`converter::pin_routing` returns the routing for GPIO33 and GPIO34, the pads a VisionFive 2 wires to
its jack, and takes no parameter. The crate is named for the chip, not the board. A JH7110 board
that wires the jack to other pads cannot use the function. Separately, `converter::control_word`
always writes `DutyCycle::Center`, yet `DutyCycle` is public, so a caller sees a choice it cannot
make.

Recommendation: A, from the review.

- A. `pin_routing` takes the two pads, with a VisionFive 2 constant beside it, and `control_word`
  takes a `DutyCycle`. The chip's facts stay in the crate, and the board's facts become the
  caller's.
- B. Keep both as built, and state the VisionFive 2 pads and the fixed duty cycle under BUGS.

Door: one-way at publish. Adding a parameter after 0.1.0 breaks every caller, while a constant for
one board costs nothing to keep. §329 (one error convention for the library crates) states the
house reason for the stricter choice on a close call.

Prior art: milestone 1072 (`jh7110_clock_and_reset`: what an outside maintainer would fix before
the move) drew the same line between chip and board. Its decision 5 took one board's transmit
parent out of a chip constant and read it from the board's device tree. Example under A: a call
with the VisionFive 2 constant gives today's routing, and a board with the jack on other pads passes
its own two. The constant's name goes to the names round of item 10.

Effort: S.

## Finding status

- Item 1 (P0), the README's proof claim: Open.
- Item 2 (P0), the README example as a doctest: Open.
- Item 3 (P1), `ChainError`: Open.
- Item 4 (P1), `Option` for refusals with more than one cause: Open.
- Item 5 (P1), unchecked arithmetic on caller input: Open.
- Item 6 (P1), validate descriptor fields at construction: Open.
- Item 7 (P1), pin routing and duty cycle: Waiting on the architect's ruling of the open decision above.
- Item 8 (P1), terms of a contract the crate does not define: Open.
- Item 9 (P1), mutation gaps: Open.
- Item 10 (P1), names: Waiting on the names round at the first publish.
- Item 11 (P1), `#[non_exhaustive]`: Waiting on the names round at the first publish.
- Item 12 (P2), `unsafe_code = "forbid"`: Open.
- Item 13 (P2), `no-std::no-alloc`: Open.
- Item 14 (P2), a fuzz target: Open.

## Done when

- Items 1 and 2 are closed before the first tag.
- Items 3 to 11 are closed, or ruled, before 0.1.0.
- A full `mutation` run is green, and every exemption in `.github/mutants-exempts` carries its
  reason.
- The open decision above has a ruling.

## BUGS

- The review checked the DMA engine's bit layout against its memory of the Linux driver, not
  against the source text: the destination peripheral at bit 11 of CFG2, flow control at bit 32,
  handshake select at bit 36, interrupt on completion at bit 58, link valid at bit 63 and the
  error mask `0x3f7fe0`. That check is unverified.
- Most survivors where `|` became `^` join disjoint bits and look equivalent. The review did not
  verify them one by one.
- No board has run the crate. The halves of the stereo word, the converter's queue depth, the
  silence value, the link-pointer and source-address readings in the middle of a chain, and cache
  coherence all wait for one.
- The crates.io figures are a point reading and will drift.

## Follow-on

- **Outstanding.** A playback run on a board, the one [the review
  package](../../notes/crate-reviews/jh7110-audio-output.md#outstanding) names, which settles the
  hardware rows of BUGS above.

## First publish

Each condition of [the publishing rule](../../notes/first-publish.md), met or open, with its source:
[the first-publish appendix](1321-jh7110-audio-output-outside-review/first-publish.md).

## Index row

An outside review of `jh7110_audio_output` before its first tag. Two P0 items: a README proof claim
wider than the one harness, and an example that never runs as a doctest. Nine P1 items follow, among
them unchecked arithmetic on caller input, refusals that hide their cause, and one design fork for
the architect: whether the board's pads and the duty cycle become parameters. Three P2 items
complete it.
