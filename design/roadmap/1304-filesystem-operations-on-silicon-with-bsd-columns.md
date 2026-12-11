---
status: NOT-STARTED
raised: 2026-12-02
promoted_from: filesystem-operations-on-silicon-with-bsd-columns
milestone_dependencies: 1133
decision_dependencies: none
machine_requirements: riscv64 or x86_64 silicon with a block device
specific_machine: none
needs_person: yes
---
# 1304. Filesystem operations on silicon, with BSD columns

Raised 2026-12-02 (UTC) by lane `roadmap/1208-the-capability-monokernel`, for the file service row of [journey 8](../../journeys/08-a-second-kernel-for-moho/benchmark.md)'s benchmark.
Milestone 1133 (filesystem operations on one ext4 volume) compares nife with Linux under QEMU and
leaves silicon out, and no block has a BSD column.

Run milestone 1133's operations on xenon and radon on nife, OpenBSD, FreeBSD and Linux. FreeBSD's
`ext2fs` does not journal, so no one volume is the same for all four. Two labeled rows replace it:
each system on its native store, and each on one ext4 image with journaling stated. Cold and warm
caches are separate rows. The first lane reads OpenBSD's ext4 support, which this proposal did not.

Reuse: milestone 1133's workload and image, and the installs of milestone 991 (the reference
operating-system columns).

## Done when

A note holds the rows for the four systems on one machine, each naming its store and its journaling
state.

## Index row

The only filesystem comparison planned is nife with Linux in an emulator. This takes it to silicon
and adds the BSDs.
