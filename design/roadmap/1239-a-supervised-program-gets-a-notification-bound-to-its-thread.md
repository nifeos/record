---
status: NOT-STARTED
raised: 2026-12-10
milestone_dependencies: 106, 1131
decision_dependencies: 101, 331
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1239. A supervised program gets a notification bound to its thread

*(The number, title and slug are provisional.)*

Step 2 of journey 11. A server under `supervision_contract`'s tree plan receives only the
capabilities passed to it, its report endpoint and its own region. Nothing in the plan gives it a
notification bound to its thread, so it cannot wait on a request and a timer at once.

The plan gains a source, the bound notification: the spawner makes a notification, binds it to the
child's thread before the child starts, and passes it in a slot the plan names. This is
`notes/timer.md`'s option A. It is a provisional maintainer ruling of 2026-12-10 (UTC), not an
architect's: `supervision_contract` is unpublished and a plan is read only within the build that
wrote it, so the change can be undone. nifeos/nife#4650 builds it.

What drives it: §331's 5-second commit needs the ext4 server to wake when its deadline passes with
no request waiting.

Reuse: §101 (notification objects) and milestone 106's timer, which already end a bound wait. The
spawner already holds the child's thread capability, so no new kernel operation is needed.

## Done when

A plan that names the source starts a child whose receive ends when the bound notification is
signaled, under QEMU on aarch64, riscv64 and x86_64, and `ext4_server_program` arms its commit
deadline on it.

## Index row

A supervised server gets a notification bound to its thread from its spawner, so it can wait on a
request and a timer at once.
