---
status: NOT-STARTED
raised: 2026-12-02
promoted_from: a-build-workload-on-nife-and-other-systems
milestone_dependencies: 173
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1302. A build workload on nife and other systems

Raised 2026-12-02 (UTC) by lane `roadmap/1208-the-capability-monokernel`, for the build row of [journey 8](../../journeys/08-a-second-kernel-for-moho/benchmark.md)'s benchmark.
A build is the workload that mixes process creation, small file reads, writes and compute, and no
block measures it. Milestone 173 (`rustc` and `cargo` natively on nife) makes it possible on nife
and is not a benchmark.

Compile one fixed source tree with one compiler version on nife, the second kernel, OpenBSD,
FreeBSD and Linux, from a cold and from a warm cache, at one, two and all cores. Report elapsed time
and, where the system counts it, system time. The input is a tree small enough for an evening and
the compiler is the same source everywhere. Until a compiler runs on nife the row holds the other
systems only and says so.

Reuse: milestone 173's toolchain, and the installs of milestone 991 (the reference operating-system
columns).

## Done when

A note holds the rows for each system at each core count, with the compiler version and the tree
pinned.

## Index row

Nothing compares how long nife and other systems take to build the same program, which is the
workload most developers feel.
