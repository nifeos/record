---
status: NOT-STARTED
raised: 2026-11-30
promoted_from: a-release-swish-check-kills-a-user-program-at-a-trap
milestone_dependencies: none
decision_dependencies: none
machine_requirements: QEMU on three architectures
specific_machine: none
needs_person: no
---
# 1294. A release swish-check sometimes kills a user program at a trap instruction

Raised by the lane for milestone 1192 (a lost reschedule in a release image reports itself). It ran
release `script/swish-check` under emulation (TCG) to measure scheduling waits, and saw runs fail in
a way that had nothing to do with its change. It reproduced on unmodified `main` at
nifeos/nife@1ecde042e6.

Name: provisional. The lane mints no name.

Reuse: none exists; searched the roadmap, its proposals and nifeos/nife's issues for `abort`,
`BRK`, `ud2`, `ebreak` and a killed user thread, and nothing tracks this defect.

## What was seen

In a release build, after the guided script has installed and run several packages, the kernel
kills one user thread with the trap a Rust abort compiles to, at a low address in the program's
text. swish-check then fails the run, as it should, because a program died.

| architecture | cores | kill line | pc | script line just before or after |
|---|---|---|---|---|
| riscv64 | 4 | `scause 0x3` (breakpoint) | `0x600000b8` | `servant: installed` (also on unmodified `main`) |
| aarch64 | 4 | `BRK instruction`, `esr 0xf2000000` | `0x60000174` | `jig rollback` |
| x86_64 | 2 (`NIFE_SMP=2`) | `vector 6` (invalid opcode, `ud2`) | `0x600001d0` | `jig install ./noteless.nifepkg`, then `jig rollback` |

Each architecture's trap is its abort instruction (`ebreak`, `brk`, `ud2`). The likeliest reading
is a user program that panicked or aborted early in its code, not a kernel fault, and the kernel
says "the kernel is fine." after every kill. Nobody has yet named the program that owns the thread.
It strikes at different script lines, and not on every run. The x86_64 leg boots one core by
default, and no one-core run failed this way.

## The work

1. Name the program: map the thread to its image when the kernel kills it (the kill line names a
   thread, not a program), or symbolize the pc against each candidate package's binary.
2. Find why it aborts, and whether a scheduling order only more than one core produces is what
   exposes it.
3. Fix it in its owner, and add the regression where the owner's tests can see it.

## Index row

Release swish-check under emulation sometimes kills one user program at its abort trap, on all
three architectures, at different script lines; reproduced on unmodified main. The program and the
cause are unknown.
