---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: 1220
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1225. A `std` program can be a shell

*(The number, title and slug are provisional, and so is every name this block introduces.)*

Reuse: `std_runtime_contract`, `grant_plan` and the shared language in `crates/swish`, taken as they are.

`swish` keeps its terminal in slot 0, its spawn endpoint in slot 1, its results in 2, its budget in
3 and its directory in 4 (`components/src/swish` at `nifeos/nife@2bf2a38cab`). A `std` program's
slots 0 to 30 are the runtime's, so a `std` program cannot hold today's shell contract.

## What it builds

- Room for a shell's capabilities beside `std`'s: a spawn endpoint, a job budget, a directory and a
  result endpoint, each at a slot the contract reserves. The
  progenitor fills them only for a program it starts as a shell.
- The `std` side that spawns a job, waits for it and reports its death, over the same presentation
  `swish` uses.

The layout is a contract two programs share and the starter fills, so the architect rules its form
before any building: reserved slots, a delivered table, or a second startup contract.

## Done when

Under QEMU on aarch64, riscv64 and x86_64, a `std` test program started as a shell runs a program
and reports its exit. An activation verb from it fails by name. It holds only what the ruling names
beyond an ordinary `std` program's capabilities.

## BUGS

- A shell running out of memory ends, because `std` aborts. That is what the greeter is for.

## Index row

A `std` program can hold a shell's capabilities beside its own and run programs.
