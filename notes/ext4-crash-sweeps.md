# ext4 through rsext4 under the crash injector, beside RedoxFS

*Name: provisional, minted 2026-11-28 (UTC) by milestone/997-ext4-crash-sweeps.*

The counts of milestone 997 (ext4 through rsext4 under the crash injector), measured on
2026-11-28 (UTC) with e2fsprogs 1.47 by `ext4_oracle_crash` in nifeos/nife#4190, against
partsfoundry/rsext4@2d5572a3b. RedoxFS's counts come from its crash test in the same tree on the
same day. Milestone 997's text gives RedoxFS 93 power-cut points, 372 torn points and 186
lying-device cases; those counts are older, from a shorter write log.

## The method

Milestone 37's workload (RedoxFS crash consistency) runs once through `rsext4` against a recording
device, with a `sync` after each of its twelve operations, so each operation is one jbd2 commit.
The log holds 118 block writes and 34 flushes. The damage model (`write_log_damage`, a name still
provisional) rebuilds each damaged image from the pristine one. e2fsprogs alone judges it: `e2fsck
-fy` replays the journal and finishes orphan cleanup, as a kernel mount does, and must report
nothing else. `e2fsck -fn` must then find the volume clean, and a `debugfs` readback of every name
the workload touches must equal a state the workload can leave. `rsext4` never reads a damaged image.

The buckets are milestone 37's: **real** (a state that existed), **refused** (Linux detected the
damage) and **wrong** (clean, and a state that never existed). ext4's `data=ordered` mode lets an
in-place overwrite land before its commit, so the new bytes, or a leading part of them, can sit
under the old size. Linux does the same, so those states count as real; the table shows how many.

## The counts

| sweep | ext4 points | real | of real, overwrite in place | refused | wrong | RedoxFS points | real | refused | wrong |
|---|---|---|---|---|---|---|---|---|---|
| power cut after each write | 118 | 114 | 10 | 4 | 0 | 134 | 134 | 0 | 0 |
| torn cut at 8, 512, 2,048 and 4,088 bytes | 472 | 455 | 44 | 17 | 0 | 536 | 536 | 0 | 0 |
| reorder inside each flush interval | 340 | 338 | 16 | 2 | 0 | not run | | | |
| lying device: a write dropped or torn | 236 | 175 | 0 | 10 | 51 | 268 | 196 | 72 | 0 |
| control: power cut with no journal | 120 | 69 | 3 | 51 | 0 | 134 | 1 | 133, refused or wrong | |

RedoxFS's 72 lying-device refusals are 2 at mount and 70 at read. Its control counts only the
points it fails to recover, 133 of 134, not which bucket each lands in. The reorder sweep draws four orders per interval of two or more
writes, seeded, keeps each block's writes in issue order, and cuts after every proper prefix. It
is a sample, not every order.

## What the counts show

- **Refusals.** Every refusal in the first three sweeps is one class: a cut inside the mount's first
  transaction. `rsext4` sets `needs_recovery` through the journal, so the journal holds a committed
  transaction before the superblock says to replay it. That is partsfoundry/rsext4#75. Outside
  that window, every point recovers a real state.
- **Lying device.** All 51 wrong points are file data blocks lost or torn. They read back as stale
  bytes under a clean `e2fsck`, because ext4 checksums metadata and not file data. Milestone 997
  names this fork, and its ruling is asked on nifeos/nife#4190.
- **Control.** Without the journal, 51 of 120 cuts are refused, so the injector reaches the
  journal's work.

## BUGS

- The judge is e2fsprogs, not a kernel mount in a virtual machine.
- The reordering is sampled at four orders per interval.
