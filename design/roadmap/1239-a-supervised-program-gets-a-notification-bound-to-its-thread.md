---
status: NOT-STARTED
raised: 2026-12-09
milestone_dependencies: 106, 1131
decision_dependencies: 101, 331
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1239. A supervised program gets a notification bound to its thread

*(The number, title and slug are provisional.)*

Step 2 of journey 11. A server under `supervision_contract`'s tree plan gets only three things: the
capabilities passed to it, its report endpoint and its own region. It holds no notification bound to
its thread. So it cannot wait on a request and a timer at once.

The plan gains a source, the bound notification. The spawner makes a notification and binds it to
the child's thread before the child starts. It passes the notification in a slot the plan names.
This is `notes/timer.md`'s option A. It is a provisional maintainer ruling of 2026-12-09 (UTC).
Nothing outside nife uses `supervision_contract`, and only the build that writes a plan reads it.
So a later change can undo it, and it does not go to the architect. nifeos/nife#4650 builds it.

What drives it: §331 (when the ext4 server commits its journal) sets a 5-second commit. The ext4
server must wake when that deadline passes with no request waiting.

Reuse: §101 (notification objects) and the timer of milestone 106 (a wait that ends on either the
interrupt or the deadline). Both already end a bound wait. The spawner already holds the child's
thread capability, so the step needs no new kernel operation.

## Done when

Under QEMU on aarch64, riscv64 and x86_64, a plan that names the source starts a child. Its receive
ends when something signals the bound notification. `ext4_server_program` arms its commit deadline
on it.

## Index row

A supervised server gets a notification bound to its thread from its spawner, so it can wait on a
request and a timer at once.
