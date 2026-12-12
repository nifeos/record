---
status: NOT-STARTED
raised: 2026-11-29
promoted_from: the-progenitor-holds-the-file-endpoint-with-only-the-rights-it-uses
milestone_dependencies: 811
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1292. The progenitor holds the file endpoint with only the rights it uses

Raised 2026-11-29 (UTC) by lane `lane/811-supervision-on-boot`, while building milestone 811 (the boot services leave the kernel)'s step 2.

Reuse: seL4's `CNode_Mint`, which copies a capability with a subset of its rights, is the prior art (recalled). No crate applies, since the gap is in nife's system call surface.

Name: provisional. The lane mints no name.

## The gap

Step 2 has the progenitor create the file service's endpoint (`crates/system_initializer/src/file_service_tree.rs`) instead of receiving it from the kernel.

- It hands `redoxfs_server`'s spawner a copy with `READ | GRANT`.
- It keeps the original for the life of the boot, with every right a fresh rendezvous carries, `READ` included.

The progenitor needs `WRITE` and `GRANT`: it calls the server, and mints badged window endpoints for clients. Nothing it does needs `READ`. Holding `READ` means a defect in the progenitor could receive a client's file request in the server's place.

The progenitor cannot drop the extra rights today. As far as the lane found, no system call copies a capability into the caller's own table with fewer rights. `BADGE` mints a badged copy and keeps the rights, and delegation narrows rights only on the way to another process. The kernel-started file service never had this gap, because the kernel handed the progenitor a narrowed copy.

## The work

This adds a method to the system call surface, so the shape is an architect's call. This proposal picks none of these options:

- A capability method that copies a slot into a free slot of the caller's own table with a subset of its rights. It is the seL4 `CNode_Mint` shape without the badge, and the general answer.
- A rights argument on rendezvous creation, so the progenitor creates the endpoint already narrowed. That needs a second, `READ`-holding copy for the server's spawner, so it moves the problem rather than solving it.
- The progenitor delegates its copy to itself through an endpoint it holds, which works today but is a detour the next reader has to decode.

Then the progenitor keeps `WRITE | GRANT` on the file endpoint, and a test checks that the kernel refuses a receive on its copy with `NotPermitted`.

## Index row

The progenitor creates the file service's endpoint and keeps it with the right to receive on it, which it never uses. No system call drops a right from a capability you keep. This asks for one and then uses it.
