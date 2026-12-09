---
status: NOT-STARTED
raised: 2026-12-10
milestone_dependencies: 190
decision_dependencies: 331
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1238. rsext4 writes a commit's journal blocks in one device write

*(The number, title and slug are provisional.)*

Step 1 of journey 11 (the ext4 server commits on a timer). A jbd2 commit in `rsext4` writes its
revoke, descriptor and payload blocks one device request each, so a commit of n log blocks costs n
requests before its flush. partsfoundry/rsext4#200 queues them and writes each contiguous run in
one request, at most 16 blocks. The blocks, their bytes, their order and the flushes stay as they
are.

What drives it: under §331 (when the ext4 server commits its journal) a commit carries every change
of its interval, so its log runs long, and each request to the block server is a round trip.

Reuse: none exists; the change is to `rsext4`'s own journal writer, and no crate supplies one to
take instead. The batching follows the bound the crate's other staged writes already use.

## Done when

partsfoundry/rsext4#200 lands, nife's pin moves to it, and the sweeps of milestone 997 (ext4 through rsext4, under
milestone 37's crash injector) still pass.

## Index row

`rsext4` writes a journal commit's contiguous blocks in one device request instead of one each.
