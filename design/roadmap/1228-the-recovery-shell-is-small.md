---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: 1227
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1228. The recovery shell is small

*(The number, title and slug are provisional, and so is every name this block introduces.)*

Reuse: `swish` itself, reduced, with `partsfoundry/line_editor`. Nothing replaces it.

## What it builds

Today's `swish`, reduced to what recovery needs: the shared language, the `package` verbs and the
small editor, with the never-panic rule and the 32 KiB heap kept. It is what a recovery boot starts.
`reedline` and `std` stay out of it. The `package` verbs are provisional until the architect rules
what a recovery shell holds.

§241 (a threadbare base) lists `swish` in the slot because it holds the `package` verbs, and notes a
recovery shell without ruling it. The lane lists the features that
leave before it removes any, with what a person at a recovery boot would miss.

This milestone also settles milestone 657 (a live history search at the prompt). It stays wanted in
the small editor, or it becomes REFUSED because `reedline` answers it.

## Done when

1. Under QEMU on aarch64, riscv64 and x86_64, a recovery boot reaches a shell that links neither
   `reedline` nor `std`, checked over its dependency graph.
2. Filling its heap is a refusal with a sentence, not an exit.
3. *Provisional, with the `package` verbs.* From it, a person rolls back a package.
4. The record holds its image size, beside `swish` before this milestone.
5. Milestone 657's status matches.

## BUGS

- The recovery shell asks for no password, by §221 (the boot prompt is the owner's console). Whoever
  can choose a recovery boot is the owner.

## Index row

The shell a recovery boot starts is `swish` reduced to what recovery needs, with the small editor
and no `std`.
