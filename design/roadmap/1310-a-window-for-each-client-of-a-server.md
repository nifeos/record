---
status: NOT-STARTED
raised: 2026-12-09
promoted_from: a-window-for-each-client-of-a-server
milestone_dependencies: none
decision_dependencies: 336
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1310. A window for each client of a server

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`. It builds [§336 (nife grows with the
hardware)](../../decisions/0336-nife-grows-with-the-hardware.md#the-client-bound)'s client ruling.
Held on nifeos/nife#4599, each badge's share of the server's 256 handles, and on [a program places
its memory above 4 GiB](1309-a-program-places-its-memory-above-4-gib.md) for the startup page's band
above 4 GiB that the windows go in.
Name: provisional.

Reuse: the spawner's badge hand-out and the existing reap, unbind and unmap teardown.

## The work

1. The kernel gives each window its own run of 16 pages in place of one contiguous pool. The
   spawner maps the run into the server and the client inside the band it reports to each through
   the startup page ([§336's placement rule](../../decisions/0336-nife-grows-with-the-hardware.md#placement-above-4-gib)).
2. The window bitmaps and `MAXIMUM_WINDOWS` grow with the clients a server has.
3. The durable login window takes a fixed low badge.
4. `subtree_scope`'s `Bindings` takes its size at run time, with an index for the grant-root check.
5. The progenitor's 1 MiB pool-view gaps move above 4 GiB, into the progenitor's own area, which it
   places as any program places its memory.
6. `CLIENT_WINDOWS` leaves both copies of the contract, and the contract's text that a server serves
   exactly that many clients goes with it.
7. The ext4 server stops folding every client onto window 0.
8. Measure std's one locked file page with many threads, and split it if the measurement shows a
   cost.

The NVMe server's 3 windows are not in this work: they size its IOMMU-confined DMA run, and [the
kernel bounds a large server meets](1317-the-kernel-bounds-a-large-server-meets.md) takes them.

## What "done" looks like

A file server on QEMU serves 300 clients at once, each through its own window, and tearing down
one client leaves the others' windows mapped.

## Index row

Each client of a server gets its own window, so a server's handles and startup page scale with its clients.
