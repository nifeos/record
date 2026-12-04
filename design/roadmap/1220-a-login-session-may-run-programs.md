---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: 1219
decision_dependencies: 221, 253
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1220. A login session may run programs

*(The number, title and slug are provisional, and so is every name this block introduces.)*

Reuse: the spawn service and its presentation, and the owner-written list `may-run-unvouched` that
`login` already reads.

Split from milestone 806 (concurrent login sessions), whose fork 2 holds the argument. A spawn
endpoint serves every activation verb to its holder, so a session gets none and cannot run a
program.

## What it builds

A session gets a spawn endpoint that serves plain programs. It refuses the activation verbs
(`install`, `remove`, `rollback` and `vouch`) and every endowment kept for the owner, unless the
session presents the matching capability. `login` hands those capabilities only to the identities
the owner's lists name.

## Done when

Under QEMU on aarch64, riscv64 and x86_64:

1. A session runs a program, and `vouch` from it fails with a named code. `vouch` from the
   owner's session succeeds.
2. After the owner adds `alice` to `may-run-unvouched`, the next login as `alice` holds that
   authority and one as `bob` does not.
3. A `design/decisions/` section records the endpoint's restriction.

## BUGS

- To get more authority a person logs in again as another identity. The one-job broker that fork 2
  of milestone 806 ruled is a follow-on there.

## Index row

A login session gets a spawn endpoint that runs plain programs and refuses the owner's verbs.
