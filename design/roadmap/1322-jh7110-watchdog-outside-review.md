---
status: PARTIAL
raised: 2026-12-12
milestone_dependencies: 857
decision_dependencies: 329
machine_requirements: none for the items; a VisionFive 2 for the board runs the review leaves open
specific_machine: none
needs_person: yes
---
# 1322. `jh7110_watchdog`: what an outside maintainer would fix before its first release

Raised by the outside review of step 11a of [the crate move](../../notes/crate-move.md) (run the
outside review), read-only on `partsfoundry/jh7110_watchdog` at `d31aedd`. The review left the
crate repository as it found it. What follows is work for the next lanes, plus one design fork that
needs the architect's ruling before a publish. When the review ran, `check` and `proofs` were still queued.
Both have since finished green on that commit: `check` in run 49037326800 and `proofs` in run
49037326815.

The baseline is [the review package](../../notes/crate-reviews/jh7110-watchdog.md)
(nifeos/record#600). The review reopens none of what it settles: `WDOGMIS` (ruled 2026-11-01 UTC),
`ClocksAndResets` and `Discovered` as `#[non_exhaustive]` with `Access` exhaustive, the two renames,
the overflow fixes and the stated limits.

Reuse: the template `partsfoundry/crate-workflows` at v18 (`c1720490bbfd`) and its nine workflows,
its `standalone.py`, Kani, cargo-mutants 27.1.0, and the crate's own harnesses and host tests. No
new tool.

## Goal

A stranger who finds `jh7110_watchdog` can run its proofs from the README alone. A board tree that
disables the watchdog never yields one to arm. Every refusal, in discovery and in the timeout
arithmetic, says which cause it is, in an error type of the crate.

## What was checked, and how

- Clippy and `cargo doc` with `-D warnings` run clean, and the library builds for each of the
  three targets that milestone 1321 (`jh7110_audio_output`: what an outside maintainer would fix
  before its first release) names.
- 19 host tests and 1 doctest pass, where the package counted 18 tests.
- Five Kani harnesses pass in 39 seconds at about 175 MB. Each falsification patch turns its own
  harness red at its own assertion: an overflow on multiply, `loaded`, `both_countdowns <= ticks`,
  an overflow on add, and `load_for(..).is_some()`.
- With `publish = false` removed, the template's `standalone.py` passes.
- cargo-mutants 27.1.0 made 88 mutants: 57 caught and 8 unviable. The one survivor outside the proof
  module, `>` to `>=` in `measured_hertz`, is equivalent.
- `docs/stranger-test.md` reads `Last run: none`. That is step 12, so it is no finding here.

Not run: anything on a board.

## Prior art

| where | shape | what a reader coming from it will miss here |
|---|---|---|
| `arm-sp805` 0.3.0 (183,937 downloads, 24,561 recent) | Arm's SP805 driver over `safe_mmio`; its examples build pointers with unsafe code; no proofs | nothing at the register level: the JH7110 block uses the SP805 layout, LOAD at `0x0` through LOCK at `0xc00` |
| `jh71xx-pac` 0.11.1 | an svd2rust `wdt` register block | no rate check, discovery or arm order |
| `jh71xx-hal` 0.7.2 | a HAL over that access crate | no watchdog module |

The verdict: best in class for the JH7110. It adds rate checking, discovery from the device tree, a
proven arm order, and no unsafe code. Its overlap with `arm-sp805` at the register level is not a defect; [1332](1332-jh7110-watchdog-release-review.md) (`jh7110_watchdog`: the release review's findings) weighs it and finds that the crate stays standalone.

## The items

Each item below follows [the form of milestone 1321's
items](1321-jh7110-audio-output-outside-review.md#the-items), with its effort scale and doors.

### P0: before the first tag

1. The README's "What is proven" says the crate has no Kani harness, yet it has five, each with its
   falsification patch. The section also lacks what the audio and PCIe READMEs give a stranger. They
   give the Kani version and setup and the timings, how to run one harness with `--exact`, a word
   on the alarming output, and how to replay a patch. The stranger test of step 12 cannot run the proofs from this
   README, so the gate before the tag stays red. Fix: write the section on the model of the PCIe
   README. S. Two-way.

### P1 and P2

Items 2 to 5 come before 0.1.0, and items 6 and 7 may follow it. They are in
[the appendix](1322-jh7110-watchdog-outside-review/before-the-release.md).

## Open decisions

### Item 3: what `discover` answers when a node is malformed

`discover` returns `Result<Option<Discovered>, device_tree_blob::Error>`. Its error is a type of
another crate, which §329 (one error convention for the library crates) refuses in rule 1. Its
`None` covers three causes: no watchdog node, a node with no `reg`, and clocks the crate refuses,
which it passes over without a word. A caller cannot tell a board with no watchdog from a board
with a malformed one.

Ruled A on 2026-12-13 (UTC), and `partsfoundry/jh7110_watchdog#8` builds it as `DiscoverError`.

Recommendation: A, from the review, as the restrictive choice.

- A. An error type of the crate wraps the blob's error and names each malformed-node case. `None`
  then means only that the tree has no watchdog. The review proposes the name `DiscoverError` for
  the names round.
- B. Keep passing over malformed nodes, and state in the documentation that `None` covers them.

Door: one-way at publish. A new error type changes the signature, and so would breaking up `None`
after 0.1.0. Under A a caller can still treat every error as "no watchdog", while under B no caller
can recover the cause.

Prior art: §329 rule 1 lets `Option` answer only an absence with one cause. Two crates moved under
that rule, and each gained an error type of its own. One is `pci`, in milestone 1105 (`pci`: what
an outside maintainer would fix before it leaves). The other is `jh7110_clock_and_reset`, in
milestone 1072 (`jh7110_clock_and_reset`: what an outside maintainer would fix before the move). Example under A: a tree whose watchdog node lacks `reg` gets an
error that names the missing `reg`, where today it gets `Ok(None)`.

Effort: M.

## Finding status

- Item 1 (P0), the README's proof section: Done, `partsfoundry/jh7110_watchdog#7`.
- Item 2 (P1), a disabled node: Done, `partsfoundry/jh7110_watchdog#7`.
- Item 3 (P1), the error of `discover`: Done by option A, ruled 2026-12-13 (UTC),
  `partsfoundry/jh7110_watchdog#8`.
- Item 4 (P1), `load_for` answers `Option`: Done, `partsfoundry/jh7110_watchdog#7`.
- Item 5 (P1), names: Done. The names rounds of 2026-12-15 and 2026-12-16 (UTC) ruled every public
  name of the time (`partsfoundry/jh7110_watchdog#17`), and `partsfoundry/jh7110_watchdog#18` builds
  the six renames. The ruling of 2026-12-25 (UTC) on `partsfoundry/jh7110_watchdog#27` ratifies the
  later names and ends the register offsets in `_REGISTER`, and `partsfoundry/jh7110_watchdog#42`
  builds it; `partsfoundry/jh7110_watchdog#27` released them in 0.2.0 on 2026-12-27 (UTC).
  `partsfoundry/jh7110_watchdog#7` restates the two phrases that spoke for nife.
- Item 6 (P2), types of other 0.x crates in signatures: Waiting on the 1.0 release.
- Item 7 (P2), `unsafe_code = "forbid"` and a fuzz target: Done, `partsfoundry/jh7110_watchdog#7`.

## Done when

- Item 1 closes before the first tag.
- Items 2 to 5 close, or have a ruling, before 0.1.0.
- The open decision above has a ruling.

## BUGS

- No board has run the crate. A reset into a boot from a memory card, and a pet while a first
  expiry is pending, both wait for one.
- The review knows of no register that tells the cause of the last reset.
- The crates.io figures are a point reading and will drift.

## Follow-on

- **Outstanding.** The two board runs [the review
  package](../../notes/crate-reviews/jh7110-watchdog.md#outstanding) names, which settle the first
  row of BUGS above.

## First publish

Each condition of [the publishing rule](../../notes/first-publish.md), met or open, with its source:
[the first-publish appendix](1322-jh7110-watchdog-outside-review/first-publish.md).

## Index row

An outside review of `jh7110_watchdog` before its first tag. One P0 item: the README says the crate
has no proof, yet it has five. Four P1 items follow: a disabled node still found, refusals that hide
their cause, names, and one design fork for the architect: whether `discover` gets an error type of
its own. Two P2 items complete it.
