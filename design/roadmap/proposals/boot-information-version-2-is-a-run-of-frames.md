---
status: PROPOSED
raised: 2026-12-09
milestone_dependencies: none
decision_dependencies: 336
machine_requirements: none
specific_machine: none
needs_person: no
---
# Boot information version 2 is a run of frames

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`, recording the ruling on the one-page lists
in [§336 (nife grows with the hardware)](../../decisions/0336-nife-grows-with-the-hardware.md#the-one-page-lists).
It is the second of three proposals that carry that ruling, after [the block roster as a
run](the-block-roster-is-a-run-of-frames.md). Name: provisional, and so is `BOOTINF2`.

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
4. The run is placed in the program-placed area above 4 GiB, and its address is handed over the
   way a thread page's is, never at a fixed low address.

## What "done" looks like

A QEMU guest that stages more than 102 records boots, and its first program reads every record from
a version 2 run.
