---
status: NOT-STARTED
raised: 2026-12-02
promoted_from: keystroke-latency-under-load
milestone_dependencies: 830
decision_dependencies: none
machine_requirements: silicon with 4 or more cores
specific_machine: none
needs_person: yes
---
# 1305. Keystroke latency under load

Raised 2026-12-02 (UTC) by lane `roadmap/1208-the-capability-monokernel`, for the interactive row of [journey 8](../../journeys/08-a-second-kernel-for-moho/benchmark.md)'s benchmark.
Milestone 830 (wakeup latency on nife and Linux) measures one thread made runnable. What a person at
a terminal feels is the whole path: the byte arrives, the driver, the terminal and the shell each
run, and the echo leaves. No block measures it.

Send bytes down a serial line to a shell at a fixed spacing while a background load runs, and record
the time to each echo as a distribution (p50, p99, p99.9, the maximum). A second machine drives the
line, so the clock is the same for every system. The load is the same on each: idle, one busy thread
per core, and a file copy. nife, the second kernel, OpenBSD, FreeBSD and Linux run unmodified, since
the instrument sits outside them.

Reuse: the bench's serial capture, and milestone 827 (hackbench) as a load once its port lands.

## Done when

A note holds the distribution for each system and load on radon, with the serial speed stated,
since it bounds what the row can see.

## Index row

Interactive latency has no measurement beyond a wakeup. This times a keystroke to its echo under
load, on every system that has a terminal.
