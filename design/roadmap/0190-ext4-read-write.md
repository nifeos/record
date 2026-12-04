---
status: PARTIAL
raised: 2026-08-30
milestone_dependencies: none
decision_dependencies: 46, unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# 190. ext4, read and write: a Rust implementation with libext2fs as the host-side oracle

calef's ext4 drives hold the family's borg repositories. They were formatted by Linux with
`mke2fs` defaults, `metadata_csum` among them, and they will not be reformatted. So nife reads and
writes ext4 as Linux wrote it. The requirement is standing and has no deadline.

The goal is a working ext4 that meets the bar of §46 (thin primitives or whole
subsystems; we write everything in between) and this block's done-when. The implementation is the
Rust crate `rsext4`, and there is no alternative. We offer every contribution upstream to
`rcore-os/tgoskits`. A fix lands in partsfoundry/rsext4 first and is then carried to `tgoskits`:
the fork is a staging point that empties. Once upstream releases its fixes, nife takes `rsext4`
from crates.io and archives the fork. We test it against
libext2fs and Linux, under §136 (a mature foreign implementation earns its place as an oracle, not
as a dependency). This is the ext4 row of milestone 140 (mount a drive this system did not create), and leaves
140's order for FAT32 and ext2.

[§34 (RedoxFS is the primary filesystem)](../decisions/0034-redoxfs-primary.md#what-replaces-it-and-what-will-not)
says why RedoxFS cannot stay. `rsext4` replaces RedoxFS in milestone 1131 (ext4 becomes the launch
store) once the fork meets the bar, and we ask for the adoption ruling then (2026-11-25 UTC). Milestone 982 (Retire RedoxFS once a launch store proves itself) lists what leaves.

Reuse: `rsext4` 0.9.2 on crates.io (Apache-2.0, `no_std` with `alloc`, depending on `bitflags` and
`thiserror`), developed in `rcore-os/tgoskits` under `fs/rsext4`, not in the `Starry-OS/rsext4`
its manifest names.
nife uses [partsfoundry/rsext4](https://github.com/partsfoundry/rsext4), 0.9.2 with our fixes on
top, which its `CHANGES.md` lists.
e2fsprogs 1.47 and a Linux kernel are the host-side oracles. [The survey](0190-ext4-read-write/survey.md)
says why the other candidates lost.

## Why rsext4

It is the one Rust implementation that writes ext4 with `metadata_csum` and writes a jbd2 journal,
and it has a maintained upstream. Taking it is §46's 2026-10-04 default: a file format is the
exposure case, and code other systems have run carries evidence that code written here cannot.

## What is measured

Measured 2026-11-14 (UTC) on a Linux host with e2fsprogs 1.47, against `rsext4` 0.9.2 through its
public API:

- Read. On a 640 MiB default `mke2fs` image (3,025 entries, a depth-2 extent tree, an htree), every
  file read back byte-identical. 1 KiB and 2 KiB blocks rightly fail to mount on 4,096-byte sectors
  (BUGS); 0.9.2 reports a bare `Io`, the fork the geometry refusal (item 7).
- Read oracle, 2026-11-16 (UTC). Over seven generated images of 3,060 entries each, on 512-byte
  and 4,096-byte sectors, `debugfs` and `rsext4` agree on 3,057 entries of each image that mounts.
  In 0.9.2 three differ, the times `InodeInfo` drops (item 8); in the fork none do. `inline_data`
  refuses to mount. The tables are in
  [the read-oracle appendix](0190-ext4-read-write/read-oracle.md).
- Write, bug 1. When a directory grows past its inline extents into a level-1 extent leaf, the
  directory's `i_blocks` comes out 16 sectors short. `e2fsck -fn` exits 4 ("i_blocks is 488,
  should be 504"). The directory's contents are correct.
- Write, bug 2. `truncate_inode` on a file whose extent tree has depth 2 returns
  `Corrupted { op: "extent:empty_index" }` in 2 of 8 seeds. It is not atomic: when it fails, the
  bytes from the new end of file to the end of that block are already zeroed. The fork fixes both
  (upstream items 2a and 2b).
- Write, bug 3 (upstream item 9). At 1 KiB blocks `rsext4` leaves clear the padding of an inode bitmap it
  initializes, and `e2fsck -fn` exits 4. The fork fixes it.
- Write oracle, 2026-11-22 (UTC). Sixteen cases, extended attributes included, fail only on bugs
  1 to 3 in 0.9.2 and on none of them in the fork
  ([the write-oracle appendix](0190-ext4-read-write/write-oracle.md)).
- Journal. It writes descriptor, revoke and commit blocks with journal checksum v3, and Linux's
  `e2fsck` replays them. Across two images, 158 power-cut points all recovered to a clean volume.
  In 2 of 79 cuts on one image the `needs_recovery` flag was
  cleared before the journal's start was reset; both recovered, and the order is still wrong.
- `unsafe`. In 0.9.2, eleven uses. Nine are the hardware CRC32C paths for aarch64 and x86_64. Two
  are in `blockgroup_description/table.rs`, which casts a `&[u8]` to `*const Ext4GroupDesc` and to
  `*mut Ext4GroupDesc` with no `SAFETY` comment and no proof of alignment. In the fork the casts
  are gone, the crate denies `unsafe` code outside `crc32c`, and each remaining use states its
  argument (item 5): 13 rows in the fork's review, seven in the library and six in tests.
- Fuzzing and proofs. 0.9.2 has neither. The fork carries item 4's
  fuzz targets in `fuzz/`. Its `proofs` workflow
  runs eight Kani harnesses, each with a falsification patch, and passes.
- Targets. It builds unchanged for nife's three targets and runs under QEMU on each.

Untested: concurrent callers, `orphan_file` and performance.

## The bar, and where rsext4 stands

§46's four conditions, as amended:

| condition | `rsext4` as nife takes it, from partsfoundry/rsext4 | what closes it |
|---|---|---|
| a safety argument on every use of `unsafe` | the casts are gone, the crate denies `unsafe` code outside `crc32c`, and each use states one in `docs/unsafe-review.md` | met at the commit nife pins |
| proofs that match ours | eight Kani harnesses, passing in the fork's `proofs` workflow at that commit and on `main` | met in the fork |
| aarch64, riscv64 and x86_64 | builds for all three; hardware CRC32C on two, a software path on riscv64; the oracle passes on each | met |
| maintained | upstream `tgoskits` is active, no advisory names it, and its dependencies are current | partly met: no release since 0.9.2 ([adoption](0190-ext4-read-write/adoption.md#maintained)) |

## What we contribute upstream

Every contribution goes to `rcore-os/tgoskits`, against `fs/rsext4`; the numbers and the commit
below are that repository's. We follow its policy on agent-written submissions.

1. The `i_blocks` fix, with its reproducer as a test in the crate: grow a directory to 300
   entries, unmount, and require `e2fsck -fn` to exit 0. Fixed upstream in `dde4020be`; the fork carries
   the part that fixes it (`4dc13db`).
2. The truncate fix, with its reproducer: the failing seeds as fixed inputs, a check that
   truncation of a depth-2 tree succeeds, and a check that a failed truncation leaves the file's
   bytes as they were. 2a merged (`#2827`). 2b merged (`#2829`). `#2845`, open,
   commits a shrink's new size before zeroing its tail.
3. The recovery-flag order. The journal's start is reset before `needs_recovery` is cleared,
   with the power-cut point that showed it as a test. Fixed upstream in `dde4020be`; the fork
   carries it (partsfoundry/rsext4#20, `a8a6128a4`), clearing `needs_recovery` only once the
   journal's tail is empty.
4. Fuzz targets: mount and walk an arbitrary image; parse a superblock, a group descriptor
   table, an extent tree, a directory block and an htree index; and replay an arbitrary journal.
   Each target runs under `cargo fuzz` with a seed corpus of small images `mke2fs` made. Merged
   (`#2835`).
5. The `unsafe` review: a `SAFETY` comment on each CRC32C use, naming the CPU feature it needs
   and where it is detected, and the group-descriptor casts replaced by decoding each field from
   its bytes, at both descriptor sizes. Merged: 5a (`#2831`), which takes hardware CRC32C
   availability from the environment, and 5b (`#2833`).
6. Kani harnesses that match ours. Decoding a superblock, a group descriptor, an extent header or
   entry, or a directory entry reads only inside its slice, for every input up to a stated bound.
   A directory block walk ends inside its block. The software CRC32C equals the bitwise definition.
   Merged (`#2846`), after issue `#2836`. They run in the fork.
7. Mount reports why it refused, rather than mapping every error from `read_superblock` to a bare
   `Io`. Merged (`#2839`).
8. `InodeInfo` reports whole times: nanoseconds, times before 1970 and times past 2106. Merged
   (`#2840`).
9. The inode bitmap's padding (bug 3), set as `e2fsck` requires when a group `mke2fs` left
   `INODE_UNINIT` gets its first inode, with the crate's own allocation test strengthened. Merged
   (`#2825`).

**The architect sees every issue and pull request text before it is filed.** An upstream
submission is an outward step, and the review is of the exact text, not of the idea. A fuzz finding
in `rsext4` is reported the same way. Upstream merge is the goal of every contribution, not a
gate: partsfoundry/rsext4 carries each fix only until upstream releases it, then empties.

No contribution is consumed from a branch. §305 (git dependencies are allowed on `nifeos/*` and
`partsfoundry/*` only, pinned to a landed commit) rules out a git dependency on `tgoskits`, so only
a crates.io release ends the fork. A fix counts once it is on partsfoundry/rsext4's main at the
commit nife pins by `rev` under §305.

## What we test on our side

Each phase is useful alone, and the oracle judges each.

| phase | what | judged by |
|---|---|---|
| 1 | Read-only: one confined `ext4_server` holding one block-device capability, with `rsext4` mounted read-only; nifeos/nife#4110 built the core | the oracle, read half, over the corpus |
| 2 | The differential oracle: `rsext4` against libext2fs and against Linux, in `tools/`, on the host | itself, in CI, before any write is trusted |
| 3 | Write, `metadata_csum` on every write | `e2fsck -fn` exits 0 after each operation; Linux reads back what nife wrote |
| 4 | jbd2: `rsext4`'s journal, which Linux replays | power cut, then Linux replay, then `e2fsck -fn` |

The oracle is a `std` host workspace in `tools/ext4_oracle/`, never in the shipping graph. It
requires every read to equal `debugfs`'s and judges each write with `e2fsck -fn` and a `debugfs`
readback.

The corpus is images `mke2fs` makes with its defaults and with 1, 2 and 4 KiB blocks, on devices
with 512-byte and 4,096-byte sectors. It adds extent depths 0 to 2, htree directories,
`orphan_file`, and a volume over 1 GiB. calef's own drives join it read-only, after a `dumpe2fs -h`
on each shows the feature set phase 1 must support. Their borg repositories verify themselves, so
`borg check` after a round trip is an end-to-end result no synthetic image gives.

Write reordering. A block device between `rsext4` and the image records every write and every
flush. For each interval between two flushes, the sweep persists the interval's writes in other
orders and cuts power after each prefix of each order, then lets Linux replay and runs
`e2fsck -fn`. A device may reorder writes between barriers, so a volume that recovers only from
the order it was written in is wrong.

Power cuts and lying devices. Milestone 997 puts `rsext4` behind the injector of milestone 37
(Prove RedoxFS's crash consistency). Phase 4 reuses that glue, judges with Linux replay, and adds
a mount on a real Linux kernel in a virtual machine.

Hostile images. nife's fuzz rotation runs the upstream targets over this corpus, under the
runner of milestone 42 (supply chain and fuzzing in CI), and also drives `ext4_server` over the
block-device seam with mutated images. A drive nife did not write is untrusted input, and the
server holding it is confined so that a parser bug costs one server.

## The adoption ruling it still needs

Each dependency is an architect's ruling, and `rsext4` is not yet ruled. We ask for it once every
other condition of the done-when holds (2026-11-25 UTC). The proposal is its own pull request,
which carries `needs-architect` and shows, for the version it pins:

- each condition of the bar, with the commit or test that meets it;
- the crate's `unsafe`, counted and located, with what checks each use;
- its dependency graph from `cargo tree -e normal` for each target, which at `tgoskits`' head adds
  `spinning_top`;
- the oracle's results on that version, phase by phase;
- that it stays upgradable, under §81 (a dependency stays upgradable; we suppress churn, never the
  upgrade), and what an upgrade reruns.

Until then, only a test-only QEMU image, which never ships, links `rsext4` (2026-11-28 UTC).

[The adoption appendix](0190-ext4-read-write/adoption.md) shows each of these at the pin.

The rule in force, ruled 2026-11-16 (UTC) on #3639 and amended 2026-11-28 (UTC): `rsext4` is a
dependency of `tools/ext4_oracle`, host-only in a workspace and lockfile of its own, and of that
test image. Each pins partsfoundry/rsext4 at one commit by `rev`, under the 2026-11-23 (UTC) ruling
to fork. deny.toml refuses the crate everywhere else, and both are `test` packages. Neither ruling
is the adoption ruling above, which stays open.

## Done when

- Bugs 1 to 3 and the recovery-flag order are fixed in partsfoundry/rsext4 at the commit nife
  pins, each with its reproducer as a test.
- Every use of `unsafe` at that commit carries a safety argument, and the group-descriptor casts
  are gone.
- The Kani harnesses above pass in partsfoundry/rsext4.
- Fuzz targets are in partsfoundry/rsext4, and nife's rotation runs them and `ext4_server`'s with
  no open finding.
- The oracle passes in CI on aarch64, riscv64 and x86_64, every image in the corpus included.
- The write-reordering and power-cut sweeps recover every point to a clean volume under Linux
  replay.
- `ext4_server` reads and writes a Linux-formatted drive on each architecture under QEMU, and
  `e2fsck -fn` and `borg check` pass afterwards.
- The adoption ruling is given.

## What this milestone does not decide

- Whether nife makes borg archives. Hosting repositories needs only this milestone. Making
  archives needs a borg client, which no Rust implementation of the format provides, and is a
  separate block, minted only if calef wants nife to make backups.
- When RedoxFS leaves the tree: a milestone of its own, minted from milestone 982's inventory
  after adoption.
- FAT32 and ext2, which keep milestone 140's order.

## BUGS

- Between commits, the journal protects nothing. `rsext4` commits on `sync()`, unmount, a shrinking
  truncate, a full running transaction, and freed blocks an operation needs, among others.
  None bounds time. `ext4_server` sets a five-second deadline (§331 (when the ext4 server commits
  its journal)), but the test image's loop holds no timer and checks it only at the next request,
  so idle loss has no bound. Borg mostly survives: it discards a tail with no commit tag.
- ext4 checksums metadata, not file data, so a write the device drops reads back as stale bytes with
  no error. A nonzero lying-device count still meets this bar (ruled 2026-11-29 UTC on
  nifeos/nife#4190): `rsext4` is silently wrong at 51 of 238 points, all dropped or torn file data. On the same injector Linux ext4 is 52 of 256 wrong in ordered mode and 52 of 358 in
  `data=journal` mode, all but one file data, and btrfs is 0 of 1232 (nifeos/nife#4195). Every
  metadata loss is caught, and the power-cut, torn and reordering sweeps have no silently wrong
  point. [A per-file data checksum](proposals/a-per-file-data-checksum-in-an-extended-attribute.md)
  would close the gap.
- `e2fsck` has no Rust equivalent here: plug a damaged drive into Linux to repair it.
- The `metadata_csum` claim about calef's drives is inferred from `mke2fs`'s default until the
  `dumpe2fs -h` survey measures it. The read oracle covers images with and without it, and with and
  without `metadata_csum_seed` and `orphan_file`, which `mke2fs` enables by default only from
  e2fsprogs 1.47.0.
- No reader can address a block smaller than the device's logical sector, so `rsext4` refuses
  1 KiB and 2 KiB blocks on a 4,096-byte-sector device.
- `rsext4` refuses an `inline_data` image, even read-only.
- No phase is priced.

## Follow-on

nife pins partsfoundry/rsext4@d65184b2.

- **Done.** Bugs 1 to 3 and the recovery-flag order, each with its test at that commit:
  `tests/directory_operations.rs`, `tests/extent_truncate.rs`, `src/ext4/alloc.rs` and
  `tests/clean_unmount_power_cut.rs` (partsfoundry/rsext4#20).
- **Done.** `unsafe` and Kani: `docs/unsafe-review.md` and the `proofs` workflow at that commit.
- **Done.** Fuzzing: nife's `fuzz-shard` rotation runs seven of the fork's targets and
  `ext4_server`'s two (nifeos/nife#4140). No finding is open.
- **Done.** nife's fuzz rotation runs the fork's eighth target, `power_loss`, as
  `rsext4_power_loss` (nifeos/nife@50851ce3): 60 seconds in each merge group, as every target in
  the `fuzz-shard` job (`script/fuzz --time 60` in `script/ci-build`), seeded from the pinned
  checkout's `fuzz/seeds/power_loss`, with a 60-second timeout per input. The fork's own
  `fuzz` workflow skips every target (`public-crash-inputs: false`).
- **Done.** The oracle runs on all three architectures as the required check
  `ext4-read-oracle` (nifeos/nife#4138). The corpus holds a 5 GiB volume in 40 block
  groups (nifeos/nife#4346, merged as nifeos/nife@147e7814). Linux reads the corpus as a second
  read oracle (nifeos/nife#4360, merged as nifeos/nife@cb2dc2fd; [the read oracle](0190-ext4-read-write/read-oracle.md#the-kernel-as-a-second-reader)).
- **Outstanding.** calef's drives, which need a person. Checked 2026-12-02: the corpus holds only
  generated images, and [the read oracle](0190-ext4-read-write/read-oracle.md#what-this-does-not-measure)
  still lists the drives as not measured.
- **Done.** The sweeps run in CI (nifeos/nife#4190, milestone 997 (ext4 under the crash
  injector)). At the pin all 935 power-cut, torn and reordering points recover (nifeos/nife#4519).
- **Done.** `ext4_server` under QEMU (nifeos/nife#4293, merged as nifeos/nife@bfccd467): the
  merge-queue job `ext4-server-qemu` writes a `mkfs.ext4` drive on each architecture, and
  `e2fsck -fn`, `debugfs` and `borg check` judge it.
- **Milestone 1131.** A shipped ext4 service needs a stop the contract defines; the test image's
  stop is a message only it understands.
- **Milestone 1131.** Nothing reaps the server or client after the stop: 2,257 frames on x86_64.
- **Outstanding.** The adoption ruling, asked for once the oracle and sweep items above hold.
- **Outstanding.** Upstream review of `#2845`; the fork carries it.

## Index row

calef's ext4 drives hold the family's borg repositories, so nife reads and writes the format Linux
wrote. The implementation is `rsext4`, with no alternative, from partsfoundry/rsext4: a fork that
offers every fix upstream and empties as upstream releases them.
Upstream work and the fork bring it to the bar of §46: write-path fixes, fuzz targets, safety
arguments, decoded group descriptors and Kani harnesses. A differential oracle against libext2fs
and Linux judges read, write and jbd2 replay, plus write reordering and hostile-image fuzzing. Once
the fork meets the bar, we ask for the adoption ruling, and `rsext4` replaces RedoxFS.
