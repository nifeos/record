---
status: NOT-STARTED
raised: 2026-12-20
milestone_dependencies: 857
decision_dependencies: none
machine_requirements: none for the review; a VisionFive 2 for the bring-up of each device
specific_machine: none
needs_person: yes
---
# 1330. `jh7110_clock_and_reset_devices`: an outside review before its first release

The number, title and slug are provisional. The branch that wrote this block is
`lane/journey-5-tasks`, and the block answers
[nifeos/record#720](https://github.com/nifeos/record/issues/720).

`jh7110_clock_and_reset_devices` is step 34 of
[journey 5](../journeys/05-crates-released-on-their-own.md). It moved out of nife's `crates/` to
its own repository (ruled 2026-12-10 UTC), and condition 1 of
[the publishing rule](../../notes/first-publish.md) needs its outside review milestone closed. Its
sibling crates on the JH7110 have theirs: 1321 (`jh7110_audio_output`), 1322 (`jh7110_watchdog`)
and 1323 (`jh7110_pci_express`). This block is that milestone for this crate. It holds the brief
the review runs under, and the review's output then becomes this block, in the form 1321 takes: a
`## Finding status` list that `script/review-status` reads.

Reuse: the scope and safeguards of step 11a of [the crate move](../../notes/crate-move.md) (the
outside review). The review also uses the template `partsfoundry/crate-workflows`
and its gates, the crate's own host tests, Kani harnesses and falsification patches, and
[the review package](../../notes/crate-reviews/jh7110-clock-and-reset-devices.md). No new tool.

## Goal

A stranger with a JH7110 board can find in one screen which eight devices the crate serves, which
clocks and resets each one needs, and what the crate leaves to the caller. That stranger can bring a
device up through the crate's own `Windows` trait without reading nife, and can build, test, prove
and falsify the crate from its README alone. No input a caller passes, whether a register base, an
index or a rate, makes the crate store outside the device's own words.

## Before the review

- The baseline is [the review package](../../notes/crate-reviews/jh7110-clock-and-reset-devices.md).
  The review leaves two of its points closed. The wire-word answer stays with the clock and reset
  server in nife, so the crate carries no wire format (decided by the maintainer on 2026-12-12 UTC,
  provisional, nifeos/nife#4794). Each device's plan is a constant, not the device tree's `clocks`
  and `resets`.
- Two items of the package's outstanding list have landed in the crate's repository: the walk of
  `jh7110_clock_and_reset` replaces the crate's own, and a Kani harness bounds the walk's stores.
  The review checks both at its commit.
- The reviewer is a fresh lane on the most capable model available, never a lane that wrote or
  moved the crate.

## The reviewers' brief

The scope is the whole of step 11a of [the crate move](../../notes/crate-move.md). The review changes
nothing in the crate repository. Two things are particular to this crate.

1. Judge the table against the silicon, not against nife's call sites. For each of the eight
   devices, the review checks the table's clocks and resets, and their order, against the
   JH7110 technical reference and the device tree bindings, and marks each row it could not check
   as unverified.
2. Read the prior art at source. The strongest of OpenBSD, FreeBSD and NetBSD for the JH7110 clock
   and reset controllers is the model, with the reason it is the strongest; Linux is a
   cross-check. Starting points, named from memory, which the review reads before it cites them:
   OpenBSD's `stfclock(4)` driver, FreeBSD's JH7110 clock drivers, Linux's
   `drivers/clk/starfive/`, and the `jh71xx-pac` and `jh71xx-hal` crates.

## How the findings are recorded

The review's output replaces the brief above with the sibling form that 1321 shows, each finding
in the form step 11a gives it. A lane that fixes a finding moves
its bullet in the same pull request. The block turns BUILT when every finding reads Done, At the
move, At the release or Will not fix. Condition 1 of
[the first-publish appendix](1330-jh7110-clock-and-reset-devices-outside-review/first-publish.md)
then reads met.

Step 11a's three safeguards hold. A lane checks each finding against the code before it acts on
it. The review marks a claim it could not verify as unverified. A possible vulnerability goes to
the maintainer alone and stays out of the block.

## The one-way doors

A door is one-way when somebody outside the repository acts on it after the first release. These go
to calef, one at a time, each with background first and a recommendation:

- Names: the crate's name and its 21 provisional public names.
- The table's shape: `DEVICES` as a fixed array of eight, and whether a device joins it later as an
  addition or a break.
- The `Windows` trait, which every caller implements: its methods and their signatures.
- Published behavior: the order of a bring-up, clocks before resets, and the refusals of
  `Device::set_rate`.

Everything else is two-way, and the maintainer rules it provisionally and records it here.

## The combine question

This review does not give the crate's verdict for milestone 1129 (the combine review: each crate's
interface against the best in its space). The crate builds on `jh7110_clock_and_reset`, and a
release review under 1129 settles whether it stays standalone or joins it, taking these findings as
its baseline. Condition 3 of the appendix waits for that release review.

## Done when

- The review ran at a named commit of `partsfoundry/jh7110_clock_and_reset_devices`, and its
  findings replaced the brief in this block, in the sibling form.
- Every finding reads Done, At the move, At the release or Will not fix, and every one-way door
  above carries a ruling.
- Condition 1 of the first-publish appendix reads met.

## BUGS

- The prior-art list names its entries from memory. A reviewer who cites it without reading the
  source repeats whatever it gets wrong.
- Nothing in the crate has run on silicon. The review reads the table against documents, and the
  bring-up of each device on a board stays outside its end condition.

## First publish

Each condition of [the publishing rule](../../notes/first-publish.md), met or open, with its source:
[the first-publish appendix](1330-jh7110-clock-and-reset-devices-outside-review/first-publish.md).

## Index row

`jh7110_clock_and_reset_devices`, step 34 of journey 5, had a repository and no outside review
milestone, so condition 1 of its first publish had no path to met. This block is the review's
brief: the table of eight JH7110 devices and their clocks and resets, read against the silicon's
documents and the strongest BSD driver, before the crate's first tag.
