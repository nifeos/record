---
status: NOT-STARTED
raised: 2026-12-09
promoted_from: program-arguments-are-a-run-of-frames
milestone_dependencies: none
decision_dependencies: 336
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1314. Program arguments are a run of frames

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`. It is the third and last step of [§336
(nife grows with the hardware)](../../decisions/0336-nife-grows-with-the-hardware.md#the-one-page-lists)'s
ruling on the one-page lists, after [boot information version
2](1311-boot-information-version-2-is-a-run-of-frames.md). Name: provisional.

Reuse: `moho_abi`'s `program_argument` keeps its encoding of each argument.

## The work

1. `moho_abi`'s `ArgumentPage::parse` takes a slice whose length the size word gives, in place of
   one 4,096-byte page.
2. The spawn carries the arguments as a run of frames, which the spawner places above 4 GiB inside
   the band it reports through the startup page
   ([§336's placement rule](../../decisions/0336-nife-grows-with-the-hardware.md#placement-above-4-gib)),
   and hands over the way a thread page's address is. The fixed `ARGS_PAGE` at `0x1400_0000`
   goes, so the gap below the resolver page sets no ceiling.
3. The spawner enforces the limit §336 sets on arguments, and refuses a spawn past it with an
   error of its own.
4. std's `args` (`patches/std-nife/overlay/std/src/sys/args/nife.rs`) stops reading a page that
   does not parse as no arguments. A refused run is an error the program can see, not an empty
   `argv`.

## What "done" looks like

A program spawned with 200 KiB of arguments receives every one through `std::env::args`, and the
spawner refuses a spawn with more than 256 KiB with its own error.

## Index row

Program arguments are a run of frames, so one page no longer bounds an argument list.
