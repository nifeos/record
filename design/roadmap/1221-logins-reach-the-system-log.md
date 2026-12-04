---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: 1219
decision_dependencies: 253
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1221. Logins reach the system log

*(The number, title and slug are provisional, and so is every name this block introduces.)*

Reuse: the system log of milestone 613 (a system log service), which stamps each record's `user` from the
writer's badge and filters reads by it.

Split from milestone 806 (concurrent login sessions), whose fork 5 holds the argument.
`login_audit_receiver` throws `login`'s records away.

## What it builds

`login`'s records and the greeter's logouts go to the system log through a writer badged with the
session's identity. So do three owner events: a new owner password, a recovery boot, and
the refusal of an unreadable credential store.

## Done when

Under QEMU on aarch64, riscv64 and x86_64, the log's reader in the owner's session shows two logins
and a logout, each stamped with its identity, and each of the three owner events.

## BUGS

- The log lives in memory until milestone 687 (the system log persists through RedoxFS), so a reboot
  loses the trail.

## Index row

Every login, logout and owner-credential event becomes a record in the system log, stamped with the
identity.
