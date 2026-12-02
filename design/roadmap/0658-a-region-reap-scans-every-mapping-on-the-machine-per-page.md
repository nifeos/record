---
status: NOT-STARTED
raised: 2026-09-26
promoted_from: a-region-reap-scans-every-mapping-on-the-machine-per-page
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 658. A region reap scans every mapping on the machine, once per table it cuts

*Title and slug are drafts. The slug keeps the first finding's "per page", which no longer holds.*
Raised by the lane for milestone 604 (the builder's scratch cursor is bounded), whose guest test
runs in 3 seconds alone and took 104 inside CI's whole aarch64 suite.

No decision owed to start measuring. The fix itself touches the revocation path
of §13 (frame revocation) and should come back with numbers.

## The finding

`kernel::revoke::revoke_region` is what `MemoryRegion::DESTROY` runs before a region's pages go
back. When this milestone was raised, its unmap pass cost one scan of every live space's mapping log
per page in the region. nifeos/nife@8e9114179 removed that: the pass now takes the registry lock
and unmaps every in-range leaf in one scan per space.

What is still true is a smaller cost of the same shape. A record of a page table in the range ends
the scan: the table is cut, and the scan starts again from the first space. So one reap costs every
record on the machine, times one plus the number of the region's page tables that are mapped. A
job's region holds its own space's tables, so ending a job still costs a few whole-machine scans,
and that cost grows with how much else is live, not with the job.

Read from the code, not profiled. The 104-second timing above predates nife 8e9114179, whose own
measurement took a compositor test's teardown from 126-416 ms to 3-8 ms, so the remaining cost has
no number yet.

## Why it is on the customer path

Every job the progenitor spawns is reaped by destroying its region. A `ripgrep`-sized job has about
670 pages mapped twice (in the child and in the progenitor's scratch window), and the boot servers'
spaces, each carrying the initrd or its own image, are all live while it is reaped.

## What a fix could look like

Measure first: time a reap with `script/bench` against a realistic count of live spaces. If it is
cheap there, close this milestone with the number. If not, options, not a recommendation, because
this is the revocation path and §13's use-after-free guarantee rests on it:

- Cut every in-range table in the same pass rather than restarting the scan after each.
- Index records by physical page, so a reap visits only its own pages' records.

Either should be measured with `script/bench` before and after, since `map_el0` already moves with
this log's layout (`LOG_ENTRIES`' doc comment).

## Index row

Reaping a memory region still scans every live mapping on the machine once per page table it cuts, so ending a job costs more the more else is running. Proposed: measure it at a realistic load, then fix the revocation path of DECISIONS §13 (frame revocation) with numbers, or close it if the cost is small.
