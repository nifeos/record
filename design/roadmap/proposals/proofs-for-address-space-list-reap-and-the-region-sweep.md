---
status: PROPOSED
raised: 2026-12-09
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# Proofs for address-space LIST, REAP and the region sweep

Raised 2026-12-09 (UTC) by lane `review-address-space`, an independent review. It read the
address-space LIST, the rendezvous SURVEY and REAP, and the address-space sweep that region reclaim
runs. The
review filed nifeos/nife#4686 to #4690. This block names the invariants those paths rest on that no
gate checks today, and the tool for each.

## Sequential invariants, under Kani

1. A LIST cursor never yields an entry outside the named space's own log chain, and LIST refuses a
   cursor into another space's chain. Harness: two chains of up to three pages with arbitrary
   tombstones, an arbitrary cursor, assert the result is an entry of the first chain or a refusal.
2. One LIST call visits at most a fixed number of log entries. Harness: the same chains, count the
   entries `list_mapping` reads, assert the count is under the bound #4686 sets.
3. The address-space sweep never removes an entry whose holder can run. Harness: a registry of up
   to four entries with arbitrary spans, bindings and holder states. Run one sweep step and assert
   the step removes only an entry that no thread holds and that lies in the span, or one whose
   holder has gone or died.
4. A REAP that refuses changes nothing. Harness: an arbitrary region of up to three residents in
   arbitrary states, assert that when the decision refuses, the table after equals the table before (this is the pre-pass #4687 asks for).

## Interleavings, under loom (`script/interleaving-check`)

5. Sweep against bind: one thread sweeps a region while another binds a space from it to a new
   thread and starts that thread. Assert the sweep never drops a space that a runnable thread holds.
6. LIST against teardown: one thread lists a space while another drops it or cuts one of its
   tables. Assert LIST never follows a root or table after the log forgets it.
7. REAP against REAP against region destroy on the same region. Assert the kernel reclaims the region at
   most once and ends no live resident.

Each loom model follows `crates/memory_regions`: a protocol crate plus a falsification witness that
reconstructs the code as it stands and passes only when loom finds the interleaving the fix closes.

Reuse: Kani and loom as nife already runs them (`script/verify`, `script/interleaving-check`); no
outside crate proves these kernel paths.

## Done when

The four Kani harnesses run under `script/verify` and the three loom models under
`script/interleaving-check`, each with a witness someone has watched fail.

## Index row

The address-space listing, the reap and the sweep that region reclaim runs have no proof of their
bounds or of their ordering against map, bind and destroy.
