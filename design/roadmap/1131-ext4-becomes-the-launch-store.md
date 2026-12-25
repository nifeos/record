---
status: PARTIAL
raised: 2026-11-26
delivered_by: nifeos/ext4#38, nifeos/nife#5318, nifeos/nife#5335
milestone_dependencies: 190, 997, 990, 909
decision_dependencies: 34, 244
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1131. ext4 becomes the launch store, and Linux reads the image

*(The number, the title and the slug are provisional.)*

Raised 2026-11-26 (UTC) by lane `lane/journey-6-ext4-root-filesystem`, writing journey 6 (boot a
nife image whose launch volume is ext4, and read it from Linux). §34 (ext4 is the primary
filesystem and the launch store) rules that ext4 through `rsext4` replaces RedoxFS on adoption. It
names the cut-over as a milestone of its own and leaves its order open. No block owned it, so this one does.

## What it does

On adoption, one ext4 server takes over the launch store on aarch64, riscv64 and x86_64. The launch
store is the writable volume the image boots into. It takes `jig` installs and holds the
installed-programs table under `activation/`.

1. The image builder makes the launch volume as ext4. `cargo xtask base-image` formats the volume
   with `rsext4` on the host, through `ext4_from_tree`, and imports the launch tree. `e2fsck -fn`
   judges the result.
2. `ext4_server` holds the volume at boot, in place of `redoxfs_server`. The boot path attaches the
   data partition and hands it to the ext4 server.
3. `jig` installs onto the ext4 volume, and the installed-programs table of milestone 990 (the base
   image's first installed-programs table) lives under `activation/` on it.
4. basalt's composed image carries the ext4 launch volume. The change lands in nife first, and
   basalt's pin then moves to the landed commit in a pull request of its own.
5. Linux reads the image. CI copies the data partition out of a booted image and runs `e2fsck -fn`
   on it. A Linux mount or `debugfs` then lists the files `jig` installed, with their sizes and
   contents.
6. In the same pull request as the cut-over, and not before it, the partition 1 row of §244 (the
   installed disk has four partitions) changes to name ext4, as ruling 1 below sets out.
7. On the ext4 volume, extended attributes are ext4's own, as ruling 2 below sets out.

## What it waits on

- No longer the adoption: nife adopts `rsext4` (nifeos/record#420), which milestone 190 (ext4,
  read and write) records under §46 (we take what meets our bar).
- Milestone 997 (ext4 through rsext4, under milestone 37's crash injector), whose sweeps put
  `rsext4` behind the injector of milestone 37 (Prove RedoxFS's crash consistency). They are part of
  190's bar.
- No longer milestone 990's item 2: a composed image's boot attaches its launch volume
  (nifeos/nife#4588) and reads generation 1 from it (nifeos/nife#5335).
- Milestone 909 (basalt composes the bootable image from its packages), for item 4.

## Rulings

The architect ruled the three questions this block raised on 2026-12-01 (UTC).

1. Partition 1 holds ext4 once ext4 is the launch store. It stays first, fills the rest of the
   disk and keeps the type GUID of §45 (a nife partition is
   `EC5CC08B-D749-4434-AC38-A274C50385BA`, and that never changes). The type names the
   owner, not the format, and Linux mounts the partition by its superblock whatever its type.
   Refused: Linux's generic data type `0FC63DAF-8483-4772-8E79-3D69D8477DE4`. It would break §45,
   and it would let nife open a Linux partition as its own store. §244's row names ext4, a change
   that lands beside the cut-over (item 6 above).
2. On ext4, extended attributes are ext4's own, stored natively as `ext4_server` already stores
   them. The `.extended-attributes` layer of §34 stays with RedoxFS and leaves the tree with it in
   milestone 1132. `ext4_server` refuses a kind other than `RAW` with `EINVAL`, and a later need
   for a kind gets a ruling of its own.
3. Two steps. This block makes ext4 the launch store, and RedoxFS stays in the tree, built and
   tested but not booted. Milestone 1132 (RedoxFS leaves the tree) removes it once the conditions
   that block names hold. There is no long soak.

Existing RedoxFS volumes are not converted. nife has no installs, so a machine takes a new image.
That choice is provisional and easy to revisit.

Reuse: `rsext4` from partsfoundry/rsext4 behind nife's `ext4_server`, as milestone 190 builds it.
e2fsprogs on the host as the oracle, under §136 (a mature foreign implementation earns its place as
an oracle). The base-image builder, the boot check and basalt's composed job, extended rather than
replaced. A search of nifeos/nife `xtask/` and basalt's workflows found no ext4 image path.

## Provisional rulings, the maintainer's

These are two-way doors, ruled 2026-12-08 (UTC) by the maintainer and open to the architect.

- **A clean volume between writes (A′).** `rsext4` has an additive freeze, the shape of Linux's
  `ext4_freeze`. It checkpoints the journal, clears the recovery flag and writes a clean
  superblock. Before the next journal write it sets the flag again, in the order its
  force-unit-access writes give. While an orphan is live it falls back to a commit alone.
  `ext4_server` freezes only on a `SYNC` from the sync-only badge, which is the one `reboot` holds.
- **The check of a copied-out volume (D).** CI runs `e2fsck -E journal_only` on a scratch copy
  first, then `e2fsck -fn` and `debugfs` on that copy, so it can also judge a volume that no restart
  left clean.
- **No reaping at reboot (E).** A reboot needs neither reaping nor an exit from the file server:
  the sync on the sync-only badge leaves the volume clean, and the reset follows. A stop at the
  protocol level, and reaping, belong to milestone 853 (orderly shutdown closes the sync window),
  not to this block.
- **A commit before every reply that acknowledges a change.** The ext4 program commits the
  journal before it replies to a request that changed the volume, so no acknowledged write is lost
  when the server dies or the power goes. That is more than the file-system contract promises,
  which is durability at `SYNC` alone. RedoxFS commits each write without a flush, so its reply
  survives a server death and not a power cut. Journey 11 (the ext4 server commits on a timer)
  moves the program to the 5-second commit of §331 (when the ext4 server commits its journal). Until its last step the program holds no timer
  and takes the supervised file server's slots unchanged: its
  region, the block and file endpoints, readiness, and the clock page at slot 4. The file-service
  restart probe stays as it is, and the program carries the probe's crash injector under
  `redoxfs_server`'s rules. The cost in write speed is in BUGS.
- **The test stop stays a test's.** The kernel's ext4 test leg starts `ext4_server_program` with a
  first START argument that makes a message carrying no Reply the order to unmount and exit. That
  is fine for a test. The shipped program is started without it, and the stop does not carry over
  into the shipped store, which stops as milestone 853 says.

## Done when

Under QEMU on aarch64, riscv64 and x86_64, basalt's gate boots an image whose launch volume is
ext4 and reaches the swish prompt. `jig` installs a package onto it, and the next boot reads the
installed-programs table from it. CI then runs `e2fsck -fn` on the image's data partition with no
error and lists the installed files from Linux.

## Follow-on

The work goes in pull requests to nifeos/nife that each land green, with the cut-over last.

- **Done.** Item 1: `cargo xtask base-image` writes `launch.img` as ext4. `rsext4` formats it on the
  host through `ext4_from_tree` (`nifeos/ext4:ext4/rsext4_volume`), and CI's base-image job checks
  it against the launch tree.
- **Done.** Part 1 of item 2, nifeos/nife#4586: `ext4_server` gives each badge its own handle
  table and serves the subtree binding verbs (`BIND`, `UNBIND`, `BIND_SYNC`) by
  `subtree_scope`'s rules, as `redoxfs_server` does.
- **Done.** Part 2 of item 2, nifeos/nife#4587: `ext4_server_program` moves to the shipped `ext4`
  package. It serves every client window, commits a due change before each request and stamps
  times from the clock page, with a fixed time until the clock is set. It takes the supervised
  file server's slots, with the clock page at slot 4.
- **Done.** Part 3 of item 2, nifeos/nife#4588, which is the attach half of
  milestone 990's item 2. The composed image's boot attaches a copy of its launch volume at virtio
  block slot 1 on all three architectures. That is the slot the kernel and the progenitor give the
  file service.
- **Done.** A′, above: the freeze in partsfoundry/rsext4 (partsfoundry/rsext4#195), `ext4_server`
  freezing on a sync-only `SYNC` (nifeos/ext4#38), and nife's pin of it (nifeos/nife#5319).
- **Done.** The on-target formatter, nifeos/nife#4592 (f4cff90763): `ext4_formatter`, an EL0
  program around `rsext4`'s format step, which `install_service` runs in place of RedoxFS's
  `mkfs`. It finds the Moho data partition by type GUID and draws the volume's UUID and directory
  hash seed from the entropy service before the first write, through `format_with_entropy`
  (partsfoundry/rsext4#187), to which nifeos/nife#4591 (f208a9d273) moved nife's `rsext4` pin. The
  program's name is provisional.
- **Done.** The cut-over, nifeos/nife#4589 (nifeos/nife@0192164465): every boot disk is ext4, the
  boot attaches the ext4 launch volume, and `ext4_server` holds it in place of `redoxfs_server`.
  RedoxFS keeps its own tests on a disk each test attaches itself. §244's partition 1 row names ext4
  from this commit on (item 6). It bounds the committed block images a mount holds before checkpoint
  at 512 KiB (partsfoundry/rsext4#188), so the server's budget is a constant of its own,
  `EXT4_SERVER_BUDGET_PAGES` (1032 frames, with a 4 MiB heap cap). The test helpers that return the
  general file server are `file_server_image`. The full lint, the suites on all three architectures
  and `swish-check` passed on it.
- **Outstanding.** An upstream issue for `format_with_entropy` (partsfoundry/rsext4's CHANGES.md
  row 45), so the identity draw can go upstream too. Its text goes to the architect before anyone
  files it. partsfoundry/rsext4#253 holds it.
- **Outstanding.** A commit timer for a supervised file server is milestone 1239 (a supervised
  program gets a notification bound to its thread), step 2 of journey 11. The tree plan gains a
  bound notification source that the spawner makes and binds before start, a provisional
  maintainer ruling of 2026-12-09 (UTC), `notes/timer.md`'s option A.
- **Done.** Item 3, nifeos/nife#4589: `script/swish-check` installs packages with `jig` onto the
  ext4 disk, reboots on the same disk, runs what it installed, and removes one of the packages,
  which writes the next generation of the table the first boot left.
- **Done.** The first half of item 5, nifeos/nife#4589 and nifeos/nife#4659: after those boots,
  `installed_table_after_run` copies the volume out, replays its journal on the copy (D, above),
  requires `e2fsck -fn` clean, and reads the live generation of the table with `debugfs`.
- **Done.** The second half of item 5, nifeos/nife#5318: the same check lists the files `jig`
  installed under `packages/` with `debugfs`, and compares their sizes and contents with the
  packages they came from.
- **Outstanding.** Item 4, in basalt. nife's half is done, nifeos/nife#5335: the last boot of
  `swish-check --composed` runs on a copy of the composed image's own launch volume. It passed on
  all three architectures on 2026-12-25 (UTC); nife's merge queue runs it on aarch64. `jig` installs
  a package there and writes generation 2, and the host then reads the volume with `e2fsck -fn` and
  `debugfs`. Generation 2 must keep every row of generation 1 and add one install, and an unreadable
  generation 1 fails the check. basalt's `composed` job runs that command on all three
  architectures, so it takes the new boot when basalt's pin moves to a nife commit that holds it.
  Checked 2026-12-25 (UTC) against basalt's pin, which is older.
- **Recorded.** At a prompt, a table read that fails vouches for nothing, and the console says
  nothing.

## BUGS

- Every machine started from one image has the same filesystem UUID, so a host that mounts by UUID
  confuses two such machines' disks. Two images that differ only in the kernel share it too. Images
  with different packages have different UUIDs: `cargo xtask base-image` derives the UUID and the
  directory hash seed from what the image holds, so that a build is reproducible. A disk that
  `ext4_formatter` formats draws both from the entropy service.
- The ext4 program commits once for every request that changes the volume, so each one writes a
  journal transaction and flushes, and a create costs 4.9 ms under KVM. Journey 11 groups the
  commits and lists what must be true first.
- A mounted volume keeps the journal's recovery flag set from a write until the next `SYNC` on the
  sync-only badge, so a reader of the partition while nife runs, or after a stop without `reboot`,
  finds a journal to replay.

## Index row

The launch store moves from RedoxFS to ext4 on all three architectures, and Linux reads the image a
nife machine wrote with stock tools.
