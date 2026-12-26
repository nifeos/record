# The system initializer: the interactive system, built once

*Name: provisional, minted 2026-10-23 (UTC) by comments/929-crates-08. Named for the crate it
describes. calef names files.*

`crates/system_initializer` is everything the progenitor does after its kernel starts it.
`components/src/progenitor.rs` is the one first process on every architecture, and all it holds is
the table of slot numbers its kernel granted (`BootEndowment`). From that table alone `boot` parses
the archive, builds the interactive system and then serves the shell's `run` requests for the rest
of the boot. Nothing host-side can run the crate, because it reaches `user_mode_runtime`'s EL0
`asm!`. `script/swish-check`, which boots and types at the prompt, is what proves it.

The crate's modules share this note. Each section covers one part, and the crate's doc comments
link to the section that carries their design.

## What the boot builds

`boot`, in `crates/system_initializer/src/boot_sequence.rs`, builds the console, the input driver,
the line discipline, the shell, the terminal's sink adapter when the archive has one, and
`job_undertaker`. It calls the steps in the order they run. Most steps are in `boot_steps.rs`;
`announce_outcomes` and `start_undertaker` are in `boot_sequence.rs`. Everything the boot builds
comes out of the construction root the kernel granted, wired with endpoints and pages the progenitor
retypes from it. Why the steps run in that order is in
[`system-initializer/the-boot-order.md`](system-initializer/the-boot-order.md). The console is the
UART, plus the firmware screen's terminal when the kernel grants one. The spawn service keeps the
GPU and virtio keyboard grants untouched, because graphics is launched from the prompt and never at
boot.

Before the shell starts, the progenitor splits the console session's arena from the construction
root and builds the shell from it. The giveaway then carves the kept pools off the root,
`PROGENITOR_RESERVED_PAGES`, `JOBS_BUDGET_PAGES` and `TABLE_GENERATIONS_PAGES`, and the rest less
the growth margin becomes the remainder pool. The root is then deleted. The negative control after
the delete must see `NoSuchSlot`, not `NotPermitted`. The progenitor gives up the UART capabilities once
the drivers hold them, so no later child can get the UART. It keeps the file service for the life of
the boot: a caretaker must hold it to attenuate a directory grant, and the shell's copy carries no
`GRANT`.

## The measured load

The progenitor grants nothing of its own to what it cannot vouch for, per §219 (how the shell names
an installed program to the spawner). Every archive program is looked up in
`measured_boot::PROGRAM_MEASUREMENTS`, which the kernel's trust root vouches for. A mismatch or an
unlisted name is a refusal, treated as a missing entry. A refused core component (console, input,
`line_editor`, swish, `job_undertaker`) traps, a refused sink adapter costs that feature, and a
refused spawnable program is left out of the spawn service's table. Logging a mismatch and loading
anyway is refused, because an advisory link is not a chain.

The three-way answer itself is `measured_boot::verdict`, beside `verify_in_manifest`, where host
tests reach it. `measurement::measured` is only an archive read and that call, and
`script/swish-check` proves on both ISAs that the boot makes the call with the table the kernel
measured.

## The spawn service

`spawn_loop::spawn_service` is the loop `boot` ends in. The progenitor is the ELF loader the shell
directs, and it inserts only what the shell endows, so a spawned program reaches nothing its command
line did not name. For the rest of the boot it holds `Channels`: two channels, one supervision
endpoint it only delegates from, the console arena and session ledger, the progenitor reserve, the
job pool, the table generations, and the remainder pool. It also holds the boot's shared pages and
services. The root construction budget is not among them; it is gone.

The spawn service's details are in two appendices.
[`system-initializer/the-spawn-service.md`](system-initializer/the-spawn-service.md) has the requests,
images, `graphical_terminal`, a normal job's grants and the tidy-up after a build.
[`system-initializer/the-child-layouts.md`](system-initializer/the-child-layouts.md) has the native
and `std` layouts of a child's table.

## BUGS

- A refused `console` or `line_editor`, or an absent core component, traps silently.
- Measurement is checked once, at load; nothing re-measures a running process.
- Pages return LIFO: a reclaimed job region below a live one is a hole until that job ends.
- A `graphical_terminal` session takes its 648 pages (`GRAPHICAL_TERMINAL_SESSION_PAGES`) from the
  remainder pool. While one runs, the spawn service refuses a second with `SPAWN_DISPLAY_BUSY`
  before it splits any pages. `^C` cannot end a session, and an ended session's pages wait for the
  next spawn request, which destroys its region. A keyboard session whose line discipline cannot be
  built traps the progenitor (`build_terminal`), where every other failed session is a refused
  spawn.
- Scratch windows are unmapped through slot 28 once a child holds them; a kernel that grants no
  slot 28 leaves them all mapped.
- The capability table is finite, and exhausting it inside `build_child` halts in silence.
  `kernel::cap::CAPABILITY_TABLE_PEAK_MEASURED` records the peak and the headroom rule, and the
  buy-backs for another permanent capability are in `notes/shared-page-audit.md`.
- A screen-narrowed child, for its short life, and a `graphical_terminal` session are outside
  `deaths`'s domain, so a concurrent `ps` or `pgrep` does not show them.
- A native child's slot 1 is the input source when there is one and otherwise the `--mem` budget.
  That is safe only because no manifest declares both, and `grant_plan` is where it would stop being
  true (`notes/pipes.md`'s BUGS).
- A `std` child holds `WRITE` on the region it is built in, because that region is its heap. `WRITE`
  on a region is also `SPLIT`, and a split region cannot be destroyed until its children are. So a
  program that splits its own heap pins its job region: `job_undertaker` never reclaims it, and the
  pool is one region smaller until reboot. nife's `std` never splits (its allocator only `MAP`s), so
  this takes a program written to do it. Closing it needs a right that allows `MAP` and not `SPLIT`,
  which is the system call surface and an architect's call.
- A grant the name resolver refuses (its answer to the grant's last piece, which the spawner
  `CALL`s) fails the job's spawn, and the shell sees only "could not spawn". The resolver sends the
  reason, and the spawner reads it, but nothing writes a line from this process once the shell is
  running: `announce` is for before the shell starts, and the system log has no writers yet. The
  reason waits for this process to have somewhere to write it.
