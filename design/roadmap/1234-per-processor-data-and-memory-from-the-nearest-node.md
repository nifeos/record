---
status: NOT-STARTED
raised: 2026-12-09
milestone_dependencies: 1232, 1233
decision_dependencies: 336
machine_requirements: a two-socket server with two memory nodes, booted bare
specific_machine: none
needs_person: yes
---
# 1234. Per-processor data, and memory from the nearest node

*(The number, title and slug are provisional. The branch that wrote this block is
`lane/many-core-server`.)*

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`, as step 3 of
[journey 10 (nife grows with the hardware)](../journeys/10-nife-grows-with-the-hardware.md).

Reuse: none exists for the kernel's own allocator. The design follows FreeBSD's memory domains
(`vm_phys` free lists per domain, `domainset` policies, the ACPI SRAT read in
`sys/x86/acpica/srat.c`) and its `dpcpu` region. `machine_discovery` already parses ACPI tables
and gains the SRAT and SLIT beside them.

## Goal

The kernel knows which processors and which RAM belong to each memory node, and takes a frame for
a processor's own use from that processor's node.

## What changes

- The SRAT names each processor's node and each RAM range's node; the SLIT gives the distances. On
  a device-tree machine, the `numa-node-id` property does the same. A machine with neither has one
  node.
- The frame allocator keeps one free list and one lock per node, and a request names a node or
  takes the caller's. Today one bitmap under one lock spans every byte from the lowest RAM address
  to the highest.
- Per-processor stacks, the per-processor page, run queues and trace rings come from the node of
  the processor they serve.
- Data written by every processor on a hot path moves into per-processor storage, and a reader
  that needs the total sums it, as `machine_statistics` already does.
- The 16 RAM ranges the x86_64 and device-tree readers keep become as many as the firmware lists.

## What "done" looks like

On a two-socket server booted bare, with the job mix running on both sockets:

1. At least 95% of the frames the kernel takes for a processor's own use come from its node,
   counted by a boot with the counter built in.
2. The null system call's per-job cost on socket 1 is within 5% of its cost on socket 0, a check
   of this milestone's own beside §336 (nife grows with the hardware)'s targets.
3. A guest with two virtual nodes boots and honors them, and a guest with none boots as one node.

## Index row

A two-socket server's RAM is two pools, and reaching the far one costs more on every access. The
kernel reads no SRAT today, so the frames it hands a processor land on either socket by chance.
