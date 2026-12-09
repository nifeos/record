---
status: PROPOSED
raised: 2026-12-09
milestone_dependencies: none
decision_dependencies: 336
machine_requirements: none
specific_machine: none
needs_person: no
---
# The block roster is a run of frames

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`, recording the ruling on the one-page lists
in [§336 (nife grows with the hardware)](../../decisions/0336-nife-grows-with-the-hardware.md#the-one-page-lists).
It is the first of three proposals that carry that ruling, and the other two follow it. Name:
provisional.

Reuse: `moho_abi`'s `block_roster` already writes and reads a page of any length, with
`entry_capacity` sized from the slice it is given.

## The work

1. The writer that publishes the roster sizes a run of frames to the devices present, and stops
   assuming one 4 KiB frame. The run's size word leads it.
2. The reader maps the whole run and reads every entry the size word covers.
3. The layout does not change: the header, the 8-byte entries, `MAGIC` and `VERSION` stay. A run
   that is one frame long is today's page.

The roster writer's silent drop past one page is fixed in nife under its own lane, nifeos/nife#4652,
and this proposal does not repeat it.

## What "done" looks like

A QEMU guest with more block devices than one frame of entries holds lists every one of them on the
roster, and a reader built against today's layout reads a one-frame roster unchanged.
