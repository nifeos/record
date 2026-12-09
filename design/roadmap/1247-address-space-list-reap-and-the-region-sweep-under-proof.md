---
status: NOT-STARTED
raised: 2026-12-09
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
promoted_from: proofs-for-address-space-list-reap-and-the-region-sweep
---
# 1247. Address-space LIST, REAP and the region sweep under proof

*(The number, title and slug are provisional. The branch that wrote this block is
`lane/proof-milestones-from-kernel-review`, which took over
`lane/address-space-proof-obligations`.)*

Adopted 2026-12-09 (UTC). Lane `review-address-space`, an independent review, read the
address-space LIST, the rendezvous SURVEY and REAP, and the address-space sweep that region reclaim
runs. It filed nifeos/nife#4686 to #4690. This block names the invariants those paths rest on that
no gate checks today, and the tool for each. It is built after the fix lanes for them land.

Reuse: Kani and loom as nife already runs them (`script/verify`, `script/interleaving-check`). No
outside crate proves these kernel paths.

## Sequential invariants, under Kani

1. A LIST cursor never yields an entry outside the named space's own log chain, and LIST refuses a
   cursor into another space's chain. Harness: two chains of up to three pages with arbitrary
   tombstones and an arbitrary cursor. The result is an entry of the first chain or a refusal.
2. One LIST call visits at most a fixed number of log entries. Harness: the same chains, count the
   entries `list_mapping` reads, and assert the count is under the bound nifeos/nife#4686 sets.
3. The address-space sweep never removes an entry whose holder can run. Harness: a registry of up
   to four entries with arbitrary spans, bindings and holder states. Run one sweep step and assert
   it removes only an entry that no thread holds and that lies in the span, or one whose holder has
   gone or died.
4. A REAP that refuses changes nothing. Harness: an arbitrary region of up to three residents in
   arbitrary states. When the decision refuses, the table after equals the table before (the
   pre-pass nifeos/nife#4687 asks for).

## Interleavings, under loom (`script/interleaving-check`)

5. Sweep against bind: one thread sweeps a region while another binds a space from it to a new
   thread and starts that thread. The sweep never drops a space that a runnable thread holds.
6. LIST against teardown: one thread lists a space while another drops it or cuts one of its
   tables. LIST never follows a root or table after the log forgets it.
7. REAP against REAP against region destroy on the same region. The kernel reclaims the region at
   most once and ends no live resident.

Each loom model follows `crates/memory_regions`: a protocol crate plus a falsification witness that
reconstructs the code as it stands and passes only when loom finds the interleaving the fix closes.

## What each harness depends on

Each harness carries a falsification patch under `kernel/falsifications/` that puts the bug back.
The check must fail with the patch applied.

| Harness | Waits for | Guards |
|---|---|---|
| Kani 1 and 2, loom 6 | nifeos/nife#4707 (LIST translates under the lock and bounds its work) | #4686 and #4690, and LIST against teardown |
| Kani 3, loom 5 | nifeos/nife#4706 (the sweep selects and removes in one critical section) | #4689, and the sweep against bind |
| Kani 4, loom 7 | nifeos/nife#4708 (REAP refuses before it reclaims, SURVEY in linear time) | #4687 and #4688 |

## Done when

The four Kani harnesses run under `script/verify` and the three loom models under
`script/interleaving-check`, each with a witness someone has watched fail.

## Index row

The address-space listing, the reap and the sweep that region reclaim runs are proved for their
bounds and for their order against map, bind and destroy.
