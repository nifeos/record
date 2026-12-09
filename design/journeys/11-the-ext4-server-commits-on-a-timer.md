---
status: PROPOSED
raised: 2026-12-10
---
# 11. The ext4 server commits on a timer and still loses nothing silently

*The number, the slug and the milestone numbers here are provisional.*

A program on nife creates, renames and deletes files on an ext4 volume, and each operation costs
tens of microseconds, as it does on Linux's default mount. The server batches changes in memory and
commits them to the journal about every 5 seconds. A program that needs a write to survive a power
cut sends `SYNC`, and only `SYNC` promises that. After a power cut the volume is consistent up to
the last commit. When an update restarts the server, nothing acknowledged is lost. When the server
crashes and restarts, a client's runtime learns of it and resends or reports, so no program reads
older data as if nothing happened.

That is §331 (when the ext4 server commits its journal) as amended 2026-12-10 (UTC). Today the
program commits before every reply, which costs a create 4.9 ms under KVM. It keeps doing so until
the last step.

## Why the order is this one

A batched commit carries more blocks, so step 1 makes each commit cheaper first. The server cannot
commit on a timer until it can wait on one, which is step 2. Steps 3 and 4 close the restart case:
a file system in a kernel dies with its clients, but a user-space server can restart under running
clients, and delayed commit would let that restart hand them an older volume without a word. Step 5
proves the power-cut case with the new ordering. Step 6 switches, and only after the other five.

| step | milestone | decision | what this step needs |
|---|---|---|---|
| 1 | 1238 | | each commit's contiguous journal blocks in one device write, partsfoundry/rsext4#200 |
| 2 | 1239 | | a notification the spawner binds to the server's thread before start, nifeos/nife#4650 |
| 3 | 1240 | | the old instance commits and flushes before the new one mounts on an upgrade |
| 4 | 1241 | | a server instance number in replies, checked by std's runtime; its wire shape is the architect's |
| 5 | 1242 | | 997's power-cut, torn-write and dropped-write sweeps with delayed commit, data and reused blocks included |
| 6 | 1243 | 331 | the switch: commit on the timer, std's sync sends `SYNC`, the restart probe expects step 4 |

Steps 1 and 2 wait on nothing here and run beside each other. Step 3 needs step 2's timer only to
be meaningful; its handover commit can be built first. Step 4 waits on its ruling. Step 5 needs
step 1. Step 6 needs all five.

## What "done" looks like

Under QEMU on aarch64, riscv64 and x86_64:

1. A create, a rename and an unlink each cost tens of microseconds on an ext4 volume.
2. A write is committed within about 5 seconds with no `SYNC`, and at once with one.
3. A power cut at any point leaves a volume that `e2fsck -fn` accepts, holding every change up to
   the last commit and no file naming another file's old data.
4. An upgrade restart loses no acknowledged write.
5. A crash restart after an unsynced write makes the client's runtime resend it or report an
   error.

## Rulings this journey will ask for

- Step 2 is a provisional maintainer ruling of 2026-12-10 (UTC): the tree plan gains a bound
  notification source, made and bound by the spawner before start (`notes/timer.md` option A).
  `supervision_contract` is unpublished and its plan is read only within one build, so the choice
  can be undone and does not go to the architect.
- Step 4's restart verifier: where it travels on the file-system wire, its width, and whether std's
  runtime resends or only reports. That changes a published contract and is the architect's to
  rule when the step is reached.
