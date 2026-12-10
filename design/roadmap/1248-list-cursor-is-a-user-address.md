---
status: PARTIAL
raised: 2026-12-10
milestone_dependencies: none
decision_dependencies: 114
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1248. LIST's cursor is a user address

*(The number, title and slug are provisional. The branch that wrote this block is
`milestone/1248-list-cursor-is-a-user-address` in nifeos/nife, with
`lane/list-cursor-is-a-user-address` in nifeos/moho_abi and
`lane/1248-list-cursor-is-a-user-address` here.)*

Raised by nifeos/nife#4686. `AddressSpace::LIST` took a cursor that named a slot in the kernel's
mapping log: a log page's physical address OR'd with an index. The kernel walked the space's chain
from its head to check that the cursor belonged to it, so one call cost as much as the chain was
long, and a slot a later record reused between two calls went undetected. The log also records only
mappings made through a capability, so a program's image, stack and startup page, which the kernel
maps from the space's own region with no record, never appeared in a listing.

Reuse: the `page_tables` crate's formats and walk, which every architecture already maps through.
No outside crate walks nife's three page-table formats with a budget, and nothing to reuse exists
for the contract, which is nife's own system call.

Built in nife by nifeos/nife@f816996b41 (nifeos/nife#4715): the kernel's `LIST` walks the page
tables, `LIST_ENTRY_BUDGET` is 512, and `UNMAPPED_GAP` is 3. The contract is merged in moho_abi
(nifeos/moho_abi#58, `nifeos/moho_abi@8458b07b3b`). Not built: nife still holds local copies of
`UNMAPPED_GAP` in the kernel and in `pmap`, and drops them when its `moho_abi` pin reaches that
commit. The names and the budget are provisional until then.

## What was ruled

All three rulings are on nifeos/nife#4686, 2026-12-10 (UTC).

- Option A. The cursor is a user virtual address. `LIST(cursor)` answers the first page-table leaf
  at or above `cursor`, found by walking the page tables, not the log. A misaligned cursor, or one
  past the user half's end, gets `InvalidArgument`, the bad-argument code of §325 (the error vocabulary the services speak on the wire). No cursor is
  "foreign" any more. Option B (keep log-page cursors, add a "continue" answer and a per-space
  directory of log pages) and option C (a packed log with swap-remove) were not taken. Option D
  (records keyed by address, so `MAP` and `UNMAP` stop searching the log) is separate work.
- A1. LIST shows every user page, a program's image, stack and startup page included. The ruling
  turned down A2 (a page-table bit marking listed pages) and A3 (`map_new` writes a log record); A3
  folds into the proposal below. Entries come back in rising address order, and the contract says
  so. `pmap` merges neighboring pages of one kind into one range, so its 256 rows stay enough.
- A-ii. Each call examines a fixed number of page-table entries. When that budget runs out before
  LIST finds a mapped page, it answers a reserved kind that means "nothing is mapped from `cursor`
  up to `next_cursor`; resume there". A-i (free a page table when an unmap clears its last entry) is
  not part of this milestone and folds into the proposal below. The ruling turned down A-iii (accept a bound
  of 512 entries per table the space holds and record it in `BUGS`).

## The contract

`invoke(space, LIST, cursor, 0, 0) -> (next_cursor, virtual_address, kind)`, recorded in
`moho_abi::address_space::LIST` (nifeos/moho_abi#58).

- A page: `virtual_address` is the first page mapped at or above `cursor`, `kind` is `MAP_READ_ONLY`,
  `MAP_READ_WRITE` or `MAP_CODE` as the leaf's own flags say, read under `SPACES`, and
  `next_cursor` is the address after it.
- A gap: `kind` is `UNMAPPED_GAP` (3), `virtual_address` is `cursor`, and the space maps nothing
  below `next_cursor`.
- `DONE` (0) in x0: the space maps nothing at or above `cursor`. The user half's end is a valid cursor
  and answers `DONE`. So does a dead space: the capability is real, so a space torn down lists as
  empty and is not refused.
- Each answer is true of the page tables when that call ran. A page mapped or unmapped while a
  listing runs may or may not appear; no page appears twice, because the cursor only rises.

The budget is 512 page-table entries per call, counting every entry read on the way down as well as
across. A budget below the number of levels counts as the levels, so a call always reaches a leaf
or a gap. It is provisional and unpublished: the contract says only that a bound exists. 512 is one
table's worth, so one call can cross one wholly empty last-level table, and the cost of a call is the
cost of reading one 4 KiB table at most.

## Prior art

OpenBSD's `sysctl(KERN_PROC_VMMAP)` resumes from a caller-supplied start address and answers the
entries at or above it, which is this shape. FreeBSD's `KERN_PROC_VMMAP` returns the whole map in
one call, sized by a first call. Linux's `/proc/<pid>/maps` resumes a read from the last address it
showed (a cross-check only). None of them answers from a page-table walk: each lists its map
entries, which nife does not keep for every page. The empty tables that make a budget necessary are
what OpenBSD's `pmap_free_ptp` and FreeBSD's `_pmap_unwire_ptp` free; nife does not yet.

## What the build does

1. moho_abi: the contract above, the `UNMAPPED_GAP` value, and a version-table re-pin
   (nifeos/moho_abi#58). nife bumps its pin to the merged commit.
2. `page_tables`: a next-leaf walk from an address with an entry budget, generic over the three
   formats, host-tested. The kernel calls it under `SPACES` on aarch64, riscv64 and x86_64.
3. `revoke::list_mapping`, its membership walk and `Listing::ForeignCursor` go. The log keeps
   serving revocation and nothing else.
4. `pmap` reads the new answers, merges neighboring pages into ranges, and skips gaps. The first and
   third items of its BUGS (one row per page; a resumed cursor on a recycled slot) go, each with a
   test that shows it.
5. Callers and system tests: `unmap_tests`, `pmap_tests`, and the confined fuzzer's
   `a_caller_chosen_list_cursor_is_refused`, which now refuses misaligned and kernel-half cursors.

## Tests and proofs

- The bound: map N pages, unmap all but the last, and count the entries each call examines. No call
  examines more than the budget. A falsification patch puts back an unbounded walk and the test
  fails.
- The resume answer: with the budget forced small, a sparse space lists as gap answers and pages
  whose union covers the user half exactly once, in rising order. A falsification patch that
  answers `DONE` when the budget runs out makes it fail.
- Kani, on the `page_tables` walk, for any table contents of a bounded shape. The walk reads at
  most the budget. Its answer is either the first present leaf at or above the cursor or a gap
  below which no leaf is present. Each harness has a falsification.
- Cursor edges: 0, a misaligned address, the last user page, the user half's end, and a kernel-half
  address.
- A listing while another thread maps and unmaps in the same space ends, lists no page twice, and
  never reports a page outside the space.

## What does not change

`MAP_INTO`, `UNMAP` and revocation still use the log. The rights (`ENUMERATE`) and the method number
do not change.

## What stays open

The proposal [an address-space mapping log keyed by address](proposals/an-address-space-mapping-log-keyed-by-address.md)
takes the parts this milestone does not. Those are records keyed by address, so `MAP` and `UNMAP`
stop searching the log; `map_new` writing records (A3); freeing emptied page tables (A-i); and the
rewrite of 1247's invariants 1 and 2.

## Follow-on

- **Outstanding.** nife's `moho_abi` pin does not yet reach `nifeos/moho_abi@8458b07b3b`, so the
  kernel and `pmap` each hold a local `UNMAPPED_GAP`. The bump removes both. Checked against
  nifeos/nife@f816996b41.
- **Proposed.** Records keyed by address, `map_new` writing records, and freeing emptied page
  tables: `design/roadmap/proposals/an-address-space-mapping-log-keyed-by-address.md`.

## Index row

`pmap` sees every page a space maps, in address order, and no listing call costs more than a fixed
number of page-table reads, however long the space has lived.
