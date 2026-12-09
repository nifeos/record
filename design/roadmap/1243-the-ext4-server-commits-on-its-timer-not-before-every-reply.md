---
status: NOT-STARTED
raised: 2026-12-10
milestone_dependencies: 1238, 1239, 1240, 1241, 1242
decision_dependencies: 331
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1243. The ext4 server commits on its timer, not before every reply

*(The number, title and slug are provisional.)*

Step 6 of journey 11. `ext4_server_program` stops committing before each reply
(`Server::handle_and_commit`). It commits 5 seconds after the first change since its last commit,
and at `SYNC`, at unmount and when the journal fills. §331 (when the ext4 server commits its
journal) rules this.

The switch also needs:

- std's `File::sync_all` and `sync_data` send `SYNC`. Today the overlay's `fsync` sends nothing,
  so a program that syncs gets no durability once the server stops committing per reply.
- The file-service restart probe expects a write never synced to survive the server's death. It
  changes to expect step 4's report or resend instead.
- A measurement: a create, rename and unlink under KVM against nifeos/nife#4633's medians, and the
  same on the volume of milestone 1133 (filesystem operations on one ext4 volume, through nife
  and through Linux).

What drives it: a create costs 4.9 ms under KVM while every reply commits, against 0.04 ms on
Linux's default mount.

Reuse: jbd2's `commit=` interval in Linux, whose default 5 seconds §331 takes.

## Done when

Under QEMU on aarch64, riscv64 and x86_64, the program commits on its timer, and a create costs
tens of microseconds. The restart probe and the sweeps of milestone 1242 (ext4 under the crash
injector with delayed commit) pass, and std's sync sends `SYNC`.

## Index row

The ext4 server commits every 5 seconds instead of before every reply, so ordinary file operations
cost tens of microseconds.
