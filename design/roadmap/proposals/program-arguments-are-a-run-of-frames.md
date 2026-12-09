---
status: PROPOSED
raised: 2026-12-09
milestone_dependencies: none
decision_dependencies: 336
machine_requirements: none
specific_machine: none
needs_person: no
---
# Program arguments are a run of frames

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`, recording the ruling on the one-page lists
in [§336 (nife grows with the hardware)](../../decisions/0336-nife-grows-with-the-hardware.md#the-one-page-lists).
It is the last of three proposals that carry that ruling, after [boot information version
2](boot-information-version-2-is-a-run-of-frames.md). Name: provisional.

Reuse: `moho_abi`'s `program_argument` keeps its encoding of each argument.

## The work

1. `moho_abi`'s `ArgumentPage::parse` takes a slice whose length the size word gives, in place of
   one 4,096-byte page.
2. The spawn carries the arguments as a run of frames, placed in the program-placed area above
   4 GiB and handed over the way a thread page's address is. The fixed `ARGS_PAGE` at `0x1400_0000`
   goes, so the gap below the resolver page sets no ceiling.
3. The limit on arguments is unpublished: 256 KiB, charged to the job's budget, a provisional
   number the maintainer set. A spawn past it is refused with an error the spawner sees.
4. std's `args` (`patches/std-nife/overlay/std/src/sys/args/nife.rs`) stops reading a page that
   does not parse as no arguments. A refused run is an error the program can see, not an empty
   `argv`.

## What "done" looks like

A program spawned with 200 KiB of arguments receives every one through `std::env::args`, and a
spawn with more than 256 KiB is refused with its own error.
