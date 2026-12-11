---
status: PROPOSED
raised: 2026-12-11
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# A memory manager server holds the pool and grants on request

Raised 2026-12-11 (UTC) by the maintainer, out of a conversation about what milestone 52
(subshells without `fork`)'s isolated child cannot do. Calef ruled that day that this is a milestone and left its priority unstated. Name:
provisional.

Reuse: `memory_region_heap`, which already manages one region's pages for a program, so a client
needs no new allocator to use what the manager grants; and the request-and-answer shape that
`program_table::spawn_protocol` and `file_system::directory` give a userspace protocol. No existing
component holds a pool for other trees; `crates/` and `components/` hold none.

## Why

The kernel allocates once. `memory_region::create` turns all free RAM into untyped and hands it to
the first process, and no system call afterwards asks for more. Every later page comes from a split
of a split.

That suits a host with one assigned duty. The boot builder sizes each tree once, and the tree lives
inside that number, which is why a shell can say "this shell's memory budget is exhausted" before it
runs anything. It fights a host that serves several services which grow at different times, because
nothing lends an idle tree's pages to a busy one. A web server on a build machine cannot borrow the
builder's space, and the builder cannot give it back.

The capability model makes authority legible, and it leaves capacity as a boot-time partition. A
memory manager server supplies the second half of the seL4 pattern: a userland component holds the
untyped pool and grants regions to the trees that ask. The kernel keeps its mechanisms (retype,
split, map, destroy) and gains no policy.

## The work

1. A component that receives a large untyped at boot and serves requests on an endpoint it holds. It
   answers with splits and takes back what a client destroys.
2. A protocol in a shared crate, because two programs must agree on one. It states what a client
   asks, what the manager answers, and how either states a refusal.
3. A small explicit policy: which trees may draw, how much each holds at once, and the manager's
   answer when the pool runs dry.
4. A boot change. The manager receives the pool before the services that will ask it, so boot order
   and the sizing arithmetic move with it.

## Questions to settle first

- Growth by request or up front. A client can ask for a page at a time, or the manager can hand a
  tree a region at start and take it back at exit.
- Holes. A child that ends out of order leaves a hole in its parent until every child above it goes
  (`kernel/src/memory_region.rs`). A manager with many clients needs a policy for holes, or one
  region whose runs it manages itself.
- Audit. The manager holds most of the machine's memory, and that is the concentration of authority
  the capability model otherwise refuses.
- Tenancy. A ceiling can stay a boot-time number (hard, and impossible to oversubscribe) or move to
  the manager (elastic, and then a promise rather than a property).

## What this is not

Not a kernel change. Not oversubscription: the manager cannot sell memory it does not hold, and
nothing here adds reclaim or swap.

## What "done" looks like

Two services on one QEMU host draw memory from the manager at different times, and the second keeps
serving while the first grows and shrinks. `free` reports the manager's pool as the machine's
unassigned memory.
