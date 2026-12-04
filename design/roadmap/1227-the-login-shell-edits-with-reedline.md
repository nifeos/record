---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: 1219, 1220, 1223, 1224, 1225, 1226
decision_dependencies: unwritten
machine_requirements: silicon with a serial console
specific_machine: none
needs_person: yes
---
# 1227. The login shell edits its line with `reedline`

*(The number, title and slug are provisional, and so is every name this block introduces.)*

Reuse: `crates/swish` for the language, `grant_plan` for the plan and `reedline` for the line.

## What it builds

A `std` program that puts `reedline` in front of the shared language and that the greeter starts at
login. The parser and the planner stay one crate used by both shells. History, completion and
highlighting read the same names `swish::complete` does.

`reedline` ends its program when memory runs out. The boot shell may never panic (`notes/heap.md`)
because it is the owner's root console. This shell ends in a login prompt instead. Recommended, not
ruled: that the rule exempts it for that reason. That reading of the rule is the ruling this block
waits on.

## Done when

Under QEMU on aarch64, riscv64 and x86_64:

1. Logging in gives a prompt with history search, a completion menu, hints and highlighting.
2. Filling the shell's memory kills it. The login prompt returns, and everything outside that
   session keeps running.
3. The shell cannot use an authority its login did not grant.
4. A test types the same lines at both shells and gets the same plans.
5. The record holds each key's time to the screen, beside `swish`'s.

And on one board, over its serial line, a person types at the shell and judges it usable.

## BUGS

- No one has measured a shell. The port's 1,097,584-byte release image was an editor with a test
  loop, not a shell, so it says little beside 814,472 bytes for all of `swish`. Its 34 KB of live
  heap already passes `swish`'s 32 KiB limit.

## Index row

The shell a login starts is a `std` program with `reedline` in front of the shared language.
