# Journey 8: the benchmark

The appendix to [journey 8](../08-a-second-kernel-for-moho.md), for step G. The systems and the
workloads are the maintainer's proposal and provisional. Milestone 1215 (two kernels and other
operating systems over one set of workloads) collects the result, and
[the reference columns](../../../notes/cross-os-reference-columns.md) holds the method: the
controls, what every row records, the mitigations state, the pass counts and the machine
assignment. This appendix adds only what that note lacks.

## The systems

| system | machines | why | what it cannot run |
|---|---|---|---|
| nife | radon, xenon, and argon when it arrives | the microkernel placement | `lat_proc fork`, and the build until a compiler runs on it |
| the second kernel | the same | the in-kernel placement, over the same object core and services | as nife; silicon rows wait on step A's boot on each board |
| OpenBSD 8.0 | xenon; radon exploratory | the reference for nife's `dwqe` driver lineage | the wakeup-latency row (no trace reader yet) |
| FreeBSD 15.1 | xenon, radon | the reference for the `e1000e` lineage, and a first-class amd64 system | the same; its `ext2fs` does not journal (ext2fs(4), read 2026-12-02 UTC), so it does not match an ext4 row that journals |
| Linux (Debian 13) | xenon, radon | the widest-known reference | nothing in the table below |
| seL4 | argon, with a rehearsed method on xenon | the microkernel with published primitives | every row but message passing and the context switch: `sel4bench` has no file, network or process workload, and a system built over seL4 would measure that system |

Each system runs on the same physical machine, reimaged per install, with the note's two controls
(coremark and STREAM) agreeing before any other row counts. A row under QEMU compares the guests at
one virtualization tier and never with a silicon row.

## The workloads

| workload | what it measures | covered by | what it needs to be fair | what cannot run where |
|---|---|---|---|---|
| message passing and context switch | the crossing itself | milestones 25 (cross-OS performance comparison), 127 (the seL4 machine), 826 (an lmbench subset) and 1070 | core cycles, one core pinned, message size stated | pipes are the nearest equal outside the capability kernels |
| process creation | what starting a program costs | milestones 25 and 826 (`lat_proc exec`) | spawn and exec compared as whole program starts, since decision 264 (fork is declined) leaves nife without the `fork` row | `lat_proc fork` runs on the Unix systems only |
| scheduler load | wakeups and cross-core handoffs | milestone 827 (hackbench) | the same group and message counts on as many cores | seL4 |
| memory and storage primitives | page map, bandwidth, raw block | milestones 832 (STREAM), 833 (the same storage benchmark), 834 (ioping) | one disk, its write cache state stated; direct I/O on every system, or the cached row said to be one, since what `O_DIRECT` promises differs on the BSDs and is unread | fio on xenon only |
| file service on one volume | what the store placement costs | milestone 1133 (filesystem operations on one ext4 volume), nife and Linux under QEMU only; the proposal for [silicon and BSD columns](../../roadmap/proposals/filesystem-operations-on-silicon-with-bsd-columns.md) | a fresh copy of one image per run, the cache state stated (cold or warm), the journaling state stated | seL4; a BSD cannot hold the same ext4 features |
| file walk | many small reads | milestone 606 (a directory walk costs what it does on Linux), taken under a hypervisor against one Linux guest only; no BSD or silicon row is covered | the same tree on each store | seL4 |
| a database | a whole program over files | milestone 831 (sqlite speedtest1) | one sqlite source and one compiler version, the same journal mode and sync setting | seL4 |
| network | round trips and goodput | milestones 828 (iperf3) and 829 (netperf) | radon's wired port, a fixed peer, link speed first | seL4; milestone 494 (a driver for the network card a PC actually has)'s cabled run is xenon's only wired row so far, so a switch port is asked for per session |
| a build | process creation, file reads and compute together | milestone 173 (`rustc` and `cargo` natively on nife) is the prerequisite; the proposal for [the build workload](../../roadmap/proposals/a-build-workload-on-nife-and-other-systems.md) | one compiler source, one input tree, warm and cold runs, the same core count | nife and the second kernel until a compiler runs on them; seL4 |
| interactive latency | keystroke to echo while other work runs | milestone 830 (wakeup latency, nife and Linux) measures a wakeup and stops there; the proposal for [keystroke latency](../../roadmap/proposals/keystroke-latency-under-load.md) | one terminal path, one background load, the whole distribution and not the mean | seL4; a BSD wakeup trace has no reader yet |

## What each comparison can say

nife against the second kernel changes the placement and what it entails: code layout, link order
and which code the compiler can inline. Each row therefore takes several builds of each kernel, so a
layout accident does not read as a placement cost. Both run with the same mitigations, each listed;
a mitigation that only a crossing needs is part of the result and has its own row.
Every other column changes the kernel, the compiler and the program's port as well. Each such row
says which of those also differ.

## What sits beside the cycles

For the two kernels: boot time, image size, lines of privileged code with the `unsafe` among them
counted apart, and what forces a reboot, which decision 159 (only a new kernel needs a reboot)
asks to be published. Milestone 1070 (the placement curve)'s authority census gives what each program can reach.
