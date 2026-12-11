---
status: NOT-STARTED
raised: 2026-12-09
promoted_from: boot-information-version-2-is-a-run-of-frames
milestone_dependencies: none
decision_dependencies: 336
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1311. Boot information version 2 is a run of frames

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`. It is the second step of [§336 (nife grows
with the hardware)](../../decisions/0336-nife-grows-with-the-hardware.md#the-one-page-lists)'s
ruling on the one-page lists, after [the block roster as a run](1315-the-block-roster-is-a-run-of-frames.md). Name: provisional, and so is `BOOTINF2`.

Reuse: the roster's run, from the first proposal, is the pattern; `crates/boot_information_contract`
keeps its record format.

## The work

1. A version 2 of the boot information page, with the magic `BOOTINF2`: a size word, then the
   records, in a run of frames of any length.
2. `MAXIMUM_RECORDS` leaves `crates/boot_information_contract/src/lib.rs`. No published constant
   says how many records a run holds.
3. The kernel stops staging at most 16 records (`MAXIMUM_STAGED` in
   `kernel/src/user/boot_information.rs`). It stages what the machine has, and `stage` and `grant`
   lose the `expect`s that panic past the staging limit and past one page.
4. The kernel places the run above 4 GiB, inside the band it reports through the startup page
   ([§336's placement rule](../../decisions/0336-nife-grows-with-the-hardware.md#placement-above-4-gib)),
   and hands over its address the way it hands over a thread page's, never at a fixed low address.

## What "done" looks like

A QEMU guest that stages more than 102 records boots, and its first program reads every record from
a version 2 run.

## Index row

Boot information version 2 is a run of frames, so the boot path scales past one page.
