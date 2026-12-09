---
status: PROPOSED
raised: 2026-12-09
milestone_dependencies: none
decision_dependencies: 336
machine_requirements: none
specific_machine: none
needs_person: no
---
# A window for each client of a server

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`. It builds [§336 (nife grows with the
hardware)](../../decisions/0336-nife-grows-with-the-hardware.md#the-client-bound)'s client ruling.
Held on nifeos/nife#4599, each badge's share of the server's 256 handles, and on [a program places
its memory above 4 GiB](a-program-places-its-memory-above-4-gib.md) for the area the windows go in.
Name: provisional.

Reuse: the spawner's badge hand-out and the existing reap, unbind and unmap teardown.

## The work

1. The kernel gives each window its own run of 16 pages in place of one contiguous pool.
2. The window bitmaps and `MAXIMUM_WINDOWS` grow with the clients a server has.
3. The durable login window takes a fixed low badge.
4. `subtree_scope`'s `Bindings` is sized at run time, with an index for the grant-root check.
5. The progenitor's 1 MiB pool-view gaps move above 4 GiB.
6. `CLIENT_WINDOWS` leaves both copies of the contract, and the contract's text that a server serves
   exactly that many clients goes with it.
7. The ext4 server stops folding every client onto window 0.
8. std's one locked file page, a bottleneck once a program runs many threads, is measured with many
   threads and split if the measurement shows a cost.

The NVMe server's 3 windows are not in this work: they size its IOMMU-confined DMA run, and [the
kernel bounds a large server meets](the-kernel-bounds-a-large-server-meets.md) takes them.

## What "done" looks like

A file server on QEMU serves 300 clients at once, each through its own window, and tearing down
one client leaves the others' windows mapped.
