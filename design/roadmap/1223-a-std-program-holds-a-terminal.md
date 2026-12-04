---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1223. A `std` program holds a terminal and knows its size

*(The number, title and slug are provisional, and so is every name this block introduces.)*

Reuse: `partsfoundry/terminal_contract`, whose raw mode and raw read this builds on, and the size probe
every terminal emulator answers. No existing program gives nife's `std` a terminal.

Split from milestone 170 (`nano`), whose rulings this builds: a terminal grant declared in the
manifest, and one operation that answers the window's size. That block keeps the C library's half
(`termios.h`, `isatty` and `TIOCGWINSZ`).

## What it builds

- A program's manifest (`grant_plan::Manifest`) gains a `terminal` declaration, carried by
  `capability_manifest_note` in a new version word, since that crate takes no tolerated extensions.
- `std_runtime_contract` reserves `TERMINAL_SLOT` after its last slot (31, at
  `nifeos/nife@2bf2a38cab`). The progenitor fills it only for a program that declares a terminal,
  and `std` reads an empty slot as no terminal.
- With the slot filled, nife's `std` reads keys from the terminal and says it is one. It answers end
  of file otherwise, as it does for every read today.
- `terminal_contract` gains `Operation::WINDOW_SIZE`, the next free opcode (11), answering rows and
  columns. It lands in that crate first, and nife's pin follows.
- The terminal server learns the size from its medium: from the surface it draws on a screen, and
  from an `ESC [6n` probe on a serial line. A probe nobody answers falls back to 80 columns by 24
  rows. It runs once per terminal and never holds up a prompt.

*Names: provisional.* `terminal` is the word §21 (the terminal is a userspace component) uses for
the same endpoint. The alternatives were `console` and `tty`. `WINDOW_SIZE` follows POSIX's `winsize`;
`SIZE` does not say what it measures.

What `TERM` such a program sees is a question this step asks. The kernel grants `TERM=dumb` today,
which turns color off.

## Done when

Under QEMU on aarch64, riscv64 and x86_64:

1. A `std` program that declares a terminal reads one raw key and prints the window's size, at two
   window sizes. A program that does not declare one holds an empty slot and reads end of file.
2. A terminal that never answers the probe gives 80 by 24, and the program starts within half a
   second.
3. The manifest note's reader refuses a `terminal` declaration under an old version word.

## BUGS

- Nothing tells a program about a resized window. It learns when it asks again.
- A client that exits in raw mode leaves the terminal raw, which milestone 1165 (the
  `terminal_contract` release review) lists as P2-3.

## Index row

A `std` program whose manifest declares a terminal gets one, with raw keys and the window's size.
