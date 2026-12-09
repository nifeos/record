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

Step 3 of journey 11. An update restarts the file service. The old instance first stops taking
requests, commits its running transaction and flushes. Only then does the new instance mount the
volume. A client that holds a reply loses nothing across an upgrade, with or without `SYNC`.

What drives it: under §331 (when the ext4 server commits its journal) up to 5 seconds of
acknowledged work sits uncommitted. A planned restart has no reason to lose it.

Reuse: the live replacement of milestone 23 (a capability-routed component OS with live
replacement). The update restart of milestone 910 (a package declares a service: install starts
it, boot starts it, update restarts it), which this step gives a commit to run first. The commit
and flush that `SYNC` already runs. The model is MINIX 3's live update, which updates a process
only in a quiescent state.

## Done when

Under QEMU, a test writes without `SYNC` and triggers an upgrade restart within the 5 seconds. It
reads its write back from the new instance. A power cut injected after the handover still keeps
the write.

## Index row

An upgrade restart of the ext4 server commits before the new instance takes over, so it loses no
acknowledged work.
