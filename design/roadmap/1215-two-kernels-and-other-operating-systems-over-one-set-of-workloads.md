---
status: NOT-STARTED
raised: 2026-12-02
milestone_dependencies: 991, 1208, 1214
decision_dependencies: 323, unwritten
machine_requirements: riscv64 silicon with a wired network port; x86_64 silicon with NVMe
specific_machine: none
needs_person: yes
---
# 1215. Two kernels and other operating systems, over one set of workloads

Raised 2026-12-02 (UTC) by lane `roadmap/1208-the-capability-monokernel`, as step G of journey 8 (a
second kernel serves Moho, with its services in the kernel). The systems, the workloads and the
milestone that covers each are in
[the benchmark appendix](../journeys/08-a-second-kernel-for-moho/benchmark.md); the method is in
[the reference columns](../../notes/cross-os-reference-columns.md).

Reuse: the ports and instruments of milestones 826 to 834 (the cross-OS suite's programs), the
installs of milestone 991 (the reference operating-system columns) and the bench of milestone 1070
(the placement curve). This block adds columns, the first silicon boot and prose, not instruments.

## What it adds

The header lists what must be there first: the installs, the suite and the second kernel. The ports
and milestone 1070 are not gates. A row joins when its port has landed, and milestone 1070 only says
what the rows are likely to show.

1. The second kernel's first boot on radon and on xenon, which milestone 1214 (the second kernel
   boots with every service a process) leaves to the boards.
2. The second kernel's column on every row that nife has, on the same machine in the same evening,
   alternating the two kernels so a drift in the machine reaches both. Taken after step A here; the
   milestones that steps B and D become each take the same table again for their placement.
3. One table per workload holding nife, the second kernel, OpenBSD, FreeBSD, Linux and, where it
   runs, seL4. The table names which workloads cannot run where instead of leaving a blank.
4. The figures beside the cycles that the appendix lists for the two kernels.
5. A written comparison. It publishes a flat result as one.

## Done when

The conformance suite of milestone 1208 (a Moho conformance suite) passes on both kernels on all
three architectures under QEMU. Every workload in the appendix that has a landed port has a row for
nife and the second kernel, with step A's placement, on radon and xenon, and a row for each other
system that can run it. The comparison is in `notes/`. Landing it there publishes it, so its text goes to the architect
first, and the second kernel has its name by then. That name is door 1 of journey 8, the `unwritten`
decision in the header, under §323 (the binary interface, and the names of the project's layers).

## Prior art

- Rump kernels (Kantee, NetBSD; from memory, not read) ran one driver source in and out of the
  kernel, the same one-variable shape, without the other systems' columns.
- L4Linux's comparison (from memory, not read) varied the kernel under one Unix system, which is the
  closest published form of nife against the second kernel.
- The Phoronix style of cross-system tables (from memory, not read) varies compilers and defaults at
  once, which is what the note's controls-first rule avoids.

## BUGS

- Milestone 830 (wakeup latency, nife and Linux) reads no BSD trace, so its row has two systems.
- A workload whose port has not landed has no row, and the block closes without it. The build and
  keystroke workloads are proposals. Milestone 606 (a directory walk costs what it does on Linux)
  has no silicon row. The rows of milestone 1133 (filesystem operations on one ext4 volume) are
  under QEMU, not on silicon.
- The seL4 column covers only message passing and context switch.

## Index row

Nothing compares the two kernels with each other, or either with the BSDs and Linux, over one set of
workloads. This collects those columns, on the same machines, and publishes them whatever they show.
