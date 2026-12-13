---
status: PROPOSED
raised: 2026-12-13
---

# 339. The spawner decides each grant; a manifest note is an ask

Raised 2026-12-13 by nifeos/nife#4829, to record ruling B of the same day (nifeos/nife#4830) in the
decisions it amends. *(Section number provisional until the merge queue lands it.)*

## What is being decided

An audit found that the spawn service grants whatever a vouched program's own manifest declares.
That covers the clock, entropy, the configuration page, the machine statistics page and the process
domain for any vouched program. For built-in programs it also covers `reboot`, `sync`, the
installer, the catalog, the index store, the activation directory and console input. The owner
decides only the network: a grant line at install, checked against the digest at spawn.

Ruled B on 2026-12-13:

- A program's manifest note is an ask. The spawner decides each grant.
- The shell passes the clock, entropy and the configuration page to a job by default.
- `machine_statistics` and `domain` need the owner's approval at install, as the network does.
- `reboot`, `sync` and the other authorities only built-in programs hold come from what the console
  or the progenitor already holds and passes per job, not from a declaration in `program_table`.

It generalizes two earlier rulings. One is nifeos/nife#4824's fork 9a, ruled D on 2026-12-13: the
ledger page is a read-only capability the spawner passes through `spawn_protocol` by a pass list.
The other is the `swish -c` ruling B of 2026-12-12: a child gets only the grants its parent
passes, by a pass list, never a drop list.

## What it amends

- **§219 (how the shell names an installed program to the spawner).**
  - Option D says "A digest in the activation set is vouched and runs with that entry's manifest".
    It becomes: the activation set vouches for a digest, and that entry's manifest says what the
    program asks for. The spawner grants an ask only where it passes that authority, and, for the
    network, the process domain and the machine statistics page, only where the owner granted it to
    that digest.
  - "Authority: what an unvouched child may hold" says the progenitor endows five things from a
    program's own manifest. That paragraph now describes vouched bytes under ruling B. Ruling B
    leaves unvouched bytes as they were: the clock and configuration pages only.
- **§225 (`free` sees the machine and your share).** It says owner policy grants the machine page
  "to every login by default". A login still holds the page. A job gets it only when its shell
  passes it, and installed bytes only with the owner's `machine_statistics` grant. "Granting it by
  default costs one manifest field" becomes: granting it costs a pass-list entry for a built-in, or
  the owner's grant for an installed program.

## Prior art

The strongest BSD comes first.

- OpenBSD `pledge(2)` takes `execpromises`, the promises a process will hold after `execve`. The
  parent sets that ceiling, and the child's own `pledge` can only narrow within it. A program's
  declaration restricts; it never grants. That is ruling B's shape.
- FreeBSD Capsicum: a process in capability mode holds only the descriptors others gave it, so
  authority flows from the parent, not from the program's claim.
- No BSD has an install-time grant. Android's install-time permissions, and its runtime permissions
  since 6.0, are the cross-check for an owner approving a declared ask, recalled rather than
  re-read here.

## What the architect is asked

Accept this file as the record of ruling B and mark §219 and §225 `AMENDED`, or name the sentences
to change. The code lands in steps under nifeos/nife#4829. Until it does, the spawn
service still grants what a vouched manifest declares, and this file says so by staying `PROPOSED`.
