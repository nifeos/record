---
status: BUILT
promoted_from: ext4-through-rsext4-under-the-crash-injector
raised: 2026-10-31
built: 2026-11-29
milestone_dependencies: 37
decision_dependencies: 34
machine_requirements: none
specific_machine: none
needs_person: no
---
# 997. ext4 through rsext4, under milestone 37's crash injector

Raised 2026-10-31 (UTC) by lane `lane/981-ufs2-read-only-server`, from the ruling recorded on
#2927: the next measurement is ext4 through `rsext4`. Its sweeps are the power-cut half of the
done-when of milestone 190 (ext4, read and write). `rsext4` replaces RedoxFS once
partsfoundry/rsext4 meets that block's bar (2026-11-25 UTC), and one ext4 server then serves as
both the launch store and the reader of Linux drives. A fault point this measurement finds is work
for the fork.

Reuse: `rsext4` from partsfoundry/rsext4, upstream's 0.9.2 (Apache-2.0, `no_std`, depending only
on `bitflags` and `thiserror`) with the fixes milestone 190 lists, which writes ext4 with `metadata_csum` and carries a jbd2 journal. The injector, the
workload and the outcome classes of milestone 37 (Prove RedoxFS's crash consistency). e2fsprogs as
the host-side oracle under §136 (a mature foreign implementation earns its place as an oracle, not
as a dependency). The lane writes only the harness glue that puts `rsext4`
behind milestone 37's write log.

## What is already measured

On 2026-10-31 (UTC), on a Linux host with e2fsprogs 1.47.2, `rsext4` built unchanged for
`targets/{aarch64,riscv64,x86_64}-unknown-nife.json`. On images `mkfs.ext4` made, which carry
`metadata_csum`, it wrote a file, a directory, a symlink, a hard link, a rename and an extended
attribute, and `e2fsck -fn` exited 0 after each. It refuses the `encrypt` feature. Its journal was
not exercised.

## The measurement

1. Put `rsext4` behind milestone 37's write log. The injector records every block write the
   engine makes during the seven-operation workload, then replays a prefix with a power cut, a torn
   final write, or a write the device acknowledged and dropped. It takes a `redoxfs::Disk`
   today. The glue is a `rsext4` block device over the same log.
2. Run the three sweeps with the journal on. After each fault, Linux replays the journal (a
   kernel mount in a VM, or `e2fsck -fy`, which replays as the kernel does), and then `e2fsck -fn`
   judges the volume. Each fault point lands in milestone 37's buckets: a state that really existed,
   refused at mount or read, or silently wrong.
3. Run the negative control. With the journal off, the same sweeps must produce failures; if they
   do not, the injector does nothing.
4. Report against RedoxFS's numbers, measured in the same tree: 134 power-cut points and 536 torn
   points all recovering a real state, and 268 lying-device cases with 0 silently wrong.

## Where it stands

`ext4_oracle_crash` in `tools/ext4_oracle` runs the three sweeps, the control and the reordering
sweep of milestone 190 (ext4, read and write) on the x86_64 leg of the oracle job (nifeos/nife#4190).
The merge queue runs the full sweep, and a pull request a seeded eighth. [The counts](../../notes/ext4-crash-sweeps.md)
stand beside RedoxFS's. The power-cut, torn and reordering sweeps refuse 23 points and get none
wrong. Each refusal is a cut inside the mount's first transaction (partsfoundry/rsext4#75). The
lying-device sweep gets 51 of 236 wrong, all file data.

## The fork, ruled

ext4 checksums metadata, not file data. A dropped data write reads back as stale bytes, which
milestone 37 counts as silently wrong, so the lying-device sweep cannot reach zero unless file data
gains a checksum. The architect ruled on 2026-11-29 (UTC), on nifeos/nife#4190, that a nonzero
count still meets milestone 190's bar. `rsext4` is silently wrong at 51 of 236 points, all file
data blocks dropped or torn. Linux ext4 on the same injector is 52 of 256 wrong in ordered mode
and 52 of 358 in `data=journal` mode, all but one file data, and btrfs is 0 of 1232
(nifeos/nife#4195). The sweep catches every metadata loss. [A per-file data
checksum](proposals/a-per-file-data-checksum-in-an-extended-attribute.md) would take the count to 0.

## Done when

The three sweeps and the control run in CI on the host, a note records every bucket's count beside
RedoxFS's, and the fork above has its ruling, which this block records (2026-11-29 UTC).

## Follow-on

- **Done.** The three sweeps, the control and the reordering sweep run in CI (nifeos/nife#4190).
- **Done.** The ruling on the lying-device fork, given on nifeos/nife#4190 and recorded in
  [The fork, ruled](#the-fork-ruled).
- **Milestone 190.** partsfoundry/rsext4#76 fixes the refused cuts of
  partsfoundry/rsext4#75 on the fork's `main`. nife's pin does not hold it yet; the pin bump
  re-measures the counts in the note.

## BUGS

- The judge is e2fsprogs, not a Linux kernel mount in a virtual machine, which does not fit the
  oracle job's time budget.
- The reordering sweep samples four seeded orders per flush interval, not every order.

- Nothing here runs `rsext4` under nife; the builds are link-only.
- `rsext4` is developed in `rcore-os/tgoskits` under `fs/rsext4`; the `Starry-OS/rsext4` repository
  that crates.io names is not where its releases come from. nife takes it from partsfoundry/rsext4,
  and milestone 190 (ext4, read and write) holds the plan for working with that upstream.

## Index row

ext4 through rsext4 under milestone 37's crash injector, judged by Linux replay and e2fsck. Its sweeps are part of milestone 190's done-when; once partsfoundry/rsext4 meets that bar, rsext4 replaces RedoxFS and one ext4 server serves as the launch store and as the reader of Linux drives.
