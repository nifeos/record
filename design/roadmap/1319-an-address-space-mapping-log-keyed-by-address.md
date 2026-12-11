---
status: NOT-STARTED
raised: 2026-12-10
promoted_from: an-address-space-mapping-log-keyed-by-address
milestone_dependencies: 1248
decision_dependencies: 114
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1319. An address-space mapping log keyed by address

Raised by the lane that built milestone 1248 (`LIST`'s cursor is a user address), as option D of
nifeos/nife#4686. The rulings of 2026-12-10 (UTC) on that issue moved two more pieces here: A3
(every page a space maps has a record) and A-i (the kernel frees an emptied page table).

Reuse: the page tables as the index, which nife already keeps, are the first candidate; the open
questions below weigh them against a radix index of its own. No outside crate holds nife's log.

## The problem

The mapping log (`notes/mapping-log.md`) is a chain of 4 KiB pages per space, newest first, with
tombstones left where a mapping went. Two paths still search it on every call:

- A recorded map (`MAP_INTO`, `page_frame::MAP`) goes through `record_mapping`, which checks the
  log for a W^X pair and then `file`s the record into the first tombstone or free slot it finds.
- `UNMAP` calls `forget_mapping_at`, which scans for the record at an address.

Each costs as much as the chain is long, and a chain grows with every mapping the space ever held.
Milestone 1248 took `LIST` off the log; these paths remain.

Two more gaps:

- `AddressSpace::map_new` maps a page retyped from the space's own region (a program's image, its
  stack, its startup page) and writes no record. Revocation never needs one, since no capability
  names those pages, but the log is not a full account of the space.
- `UNMAP` and the revoke unmap clear leaves only. A table whose last leaf goes stays linked, so a
  churned space keeps every table it ever built, and `LIST` has to budget its walk across them.

## What it would do

1. Key records by address. Either a per-space radix index from virtual page to record, or the page
   tables' own leaves as the index plus a reverse map from frame to the addresses that map it, for
   revocation. `file`, `forget_mapping_at` and the W^X check become a lookup.
2. `map_new` writes a record (A3), paid from the same region as the page.
3. Free an emptied table (A-i): when an unmap clears a table's last entry, unlink it, invalidate the
   non-leaf translation on every architecture, and keep the page on a per-space spare list, since a
   region cannot take one page back. A table's record names the address the kernel built it for, so
   it moves when the page goes to another address; with records keyed by address, that is a lookup
   and not a search. OpenBSD's `pmap_free_ptp` and FreeBSD's `_pmap_unwire_ptp` are the prior art.
4. With 3 built, every linked table has a leaf under it, so `LIST`'s budget is rarely reached. The
   `UNMAPPED_GAP` answer stays in the contract; a caller already handles it.

## Measurements to keep

`map_el0` and `spawn_el0` (`bench/`) are sensitive to the log's layout. The build measures both
before and after on all three architectures and states the change. A regression of either is a
reason to stop and bring the numbers.

## 1247's invariants 1 and 2, rewritten

Milestone 1247 (address-space LIST, REAP and the region sweep under proof) states its first two
invariants over log-chain cursors, which 1248 removed. Rewritten for an address cursor:

1. A `LIST` answer never names an address outside the named space's user half. The page or gap it
   answers is true of that space's page tables when the call ran. A page answer is a present leaf
   at the first mapped address at or above the cursor. A gap answer has no present leaf from the
   cursor up to `next_cursor`. Harness: arbitrary tables of a bounded shape and an
   arbitrary cursor.
2. One `LIST` call reads at most the budget of page-table entries. Harness: the same tables, count
   the entries the walk reads, and assert the count is under the budget.

Milestone 1248 builds both as Kani proofs on the `page_tables` walk, each with a falsification. If
it lands first, 1247 drops the two and points at it; this file carries the rewrite so 1247's
builder finds it either way.

## Open questions

- Radix index or leaves plus reverse map: which keeps `map_el0` fastest, and which costs less memory
  for a space with many small mappings.
- Whether a freed table's page returns to a spare list per space or per region.

## Index row

The address-space mapping log keys by address, so LIST, REAP and the sweep read one structure.
