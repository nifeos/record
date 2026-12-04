---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: none
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1224. A terminal read that ends at a time

*(The number, title and slug are provisional, and so is every name this block introduces.)*

Reuse: the kernel's `Timer` and bound notifications (§147 (a timer a userspace service cannot
hold)), which end a wait without a new system call.

A raw read blocks until a key arrives. An editor needs one that gives up, for two reasons: to wait
for the answer to a cursor query without hanging, and to tell a lone Escape from the first byte of
an arrow key. The port measured for this journey used a thread that read ahead. `std`'s timed wait
on nife spins, and an Escape arriving 2 ms or more before its `[A` read as three keys.

## The fork

Every terminal client shares how the wait ends, as a wire format or a kernel surface. So the
architect rules it before any building:

- a timeout argument on a new terminal operation, where the server arms the timer;
- a raw read the client ends, through its bound notification. The ruled `CALL_BOUND`
  (`design/roadmap/proposals/a-caller-gives-up-on-a-call-at-a-deadline.md`) has that shape and is
  not built. Milestone 371 (a reply capability that names a call), which it waited on, is BUILT;
- a read that never blocks, paired with a notification when bytes arrive.

Whichever wins, a key that arrives as the wait ends goes to the next read. Nothing that
spins is an option. The prior art to compare is `poll` on a terminal with `VMIN` and `VTIME`, and
how long the strongest BSD's `libedit` waits after an Escape.

## Done when

Under QEMU on aarch64, riscv64 and x86_64:

1. A read that sees no key ends within its time, at no more than a stated processor cost.
2. Ten thousand keys sent across read boundaries arrive once each, in order.
3. A lone Escape is one key. An arrow key whose bytes arrive up to 20 ms apart is one key, with the
   wait as a named constant.
4. The terminal's badges admit the new operation exactly where they admit a raw read.

## BUGS

- On a line whose gaps are longer than the wait, an arrow key still reads as Escape and two
  letters. No editor can tell them apart.

## Index row

A program reads keys with a time limit, loses none, and can tell a lone Escape from an arrow key.
