---
status: NOT-STARTED
raised: 2026-12-10
milestone_dependencies: 1239, 910
decision_dependencies: 331
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1240. The ext4 server commits before it hands over on an upgrade

*(The number, title and slug are provisional.)*

Step 3 of journey 11. When an update restarts the file service, the old instance stops taking
requests, commits its running transaction, flushes, and only then lets the new instance mount the
volume. A client that holds a reply loses nothing across an upgrade, with or without `SYNC`.

What drives it: under §331 (when the ext4 server commits its journal) up to 5 seconds of
acknowledged work sits uncommitted. A planned restart has no reason to lose it.

Reuse: milestone 23's live replacement and milestone 910's update restart, which this step gives a
commit to run first. MINIX 3's live update, which updates a process only in a quiescent state,
is the model. The commit and flush are the ones `SYNC` already runs.

## Done when

Under QEMU, a test writes without `SYNC`, triggers an upgrade restart within the 5 seconds, and
reads its write back from the new instance; then a power cut injected after the handover still
finds it.

## Index row

An upgrade restart of the ext4 server commits before the new instance takes over, so it loses no
acknowledged work.
