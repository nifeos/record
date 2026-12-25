---
status: NOT-STARTED
raised: 2026-08-18
milestone_dependencies: 1164
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# 140. Mount a drive this system did not create

An operating system mounts media it did not format. nife reads only the volumes it made itself,
so a USB stick or an SD card written by another system is closed to it. This milestone opens
them, one file system at a time, each behind its own confined server.

## The order

Each row is a requirement; the order is need, not effort.

| file system | why | where |
|---|---|---|
| FAT (FAT12, FAT16, FAT32) | the format removable media arrives in, so the one a person meets first | first, below |
| ext2 | Linux-native and simple, a data volume another system can read; no journal, so never a backup volume | second |
| ext4 | what a Linux drive holds today | [milestone 190 (ext4, read and write)](0190-ext4-read-write.md) |
| ZFS | what a serious storage box runs | some day |

RedoxFS is the launch store until ext4 replaces it in
[milestone 1131 (ext4 becomes the launch store)](1131-ext4-becomes-the-launch-store.md), under
[§34 (ext4 is the primary filesystem and the launch store)](../decisions/0034-redoxfs-primary.md). This milestone
does not touch it.

## One program per file system, and one process per volume

Decided with calef on 2026-08-18 (UTC).

The client-facing seam is the file system protocol, `moho_abi::file_system` (interface 15). A
client holds an endpoint and cannot tell which program serves it, so a separate program per file
system costs the client nothing.

Confinement is the reason. A FAT parser reading a stranger's stick is the most attacker-adjacent
code this system runs: a large parser over bytes from an unknown machine. As its own process it
holds one block capability, cannot name any other volume, and has nothing to escalate to. A machine
that never mounts FAT never installs the program, so the parser is absent rather than confined.

Each mounted volume gets its own server process. A server for one volume never decides which volume
a request means, so the confused-deputy mistake cannot be written. Two sticks cannot reach each
other, a fault takes down one mount, and unmounting destroys one region. The cost is a process
per mount. A machine with twenty volumes should take this decision again rather than inherit it.

## The FAT stratum

### The format: `file_allocation_table`

[Milestone 813 (a proven FAT crate, released on its own)](0813-a-proven-fat-crate-released-on-its-own.md) built the format as its own crate,
`partsfoundry/file_allocation_table`, released as 0.1.0 on crates.io. It reads, writes and formats
all three widths with no I/O, no allocator, no `unsafe` and no default dependency. Kani proves its
parsers of disk bytes free of panics. The optional `embedded-io-07` feature is not needed here.

What the server uses:

- `SectorDevice` and `WritableSectorDevice`, which the caller implements over whole sectors of 512
  to 4,096 bytes.
- `Volume` for lookups, listings and `FileReader`; `WritableVolume` for create, write, `set_len`,
  rename, remove, attributes and the label. Writes take a `Clock` and stamp UTC.
- `WritableVolume::mark_clean`, which writes the FAT32 free-cluster hints and sets the
  clean-shutdown bit.

What the protocol asks and the crate does not give:

- Rename onto an existing name answers `AlreadyExists`, and the protocol replaces a destination of
  the same kind. The crate also writes the new entry before freeing the old one, so a crash leaves
  two names on one chain. The protocol promises a rename atomic against a crash.
- No method sets a modification time the caller chose, which
  `SET_MODIFICATION_TIME_AT_UNIX_SECONDS` needs. FAT also stores two-second steps from 1980 to 2107.
- No extended attributes, which FAT has none of. FAT's own bits (read-only, hidden, system, archive)
  have no verb.
- A file holds at most 4 GiB less one byte.
- The crate never checks a boot sector against the device's length, so the server checks it
  against `GET_SIZE_BYTES` before it opens the volume.
- Its partition reader is MBR only and read-only.

### The server: `ext4_server` is the model

`crates/ext4_server` (nife) answers the protocol over any `Volume`, its trait over a store. Its
`Server` decodes each request and checks the rights a directory capability carries. `Sectors`
serves sectors from the block protocol's 4,096-byte blocks and asks the device its logical block
size once. A device that cannot say is mounted read-only. `error_number.rs` holds the error
numbers, which nife#4563 turns into `moho_abi::service_error::Code` at the boundary. The commit
model is a deadline after the first change, and `SYNC` commits at once. The server releases a file
whose last name went when its last handle closes. Tests run on the host over image files, with
`tools/ext4_oracle` comparing against `debugfs`. The kernel's `ext4-server-qemu` leg already starts
the test-only `tools/ext4_server_program` under QEMU, which is the precedent for step 3.

The FAT program is `file_allocation_table_server`. It reuses all of this by implementing `Volume`
over `file_allocation_table`. A FAT
`NodeId` is the position of the node's directory entry, kept stable across a rename by the
server's open-node table. A commit is `mark_clean`: FAT has no journal, so a commit writes the
hints and the clean bit, and the first change clears the bit. An open file whose last name goes
keeps its chain until `release`, so a crash leaks those clusters and shares none.

### Removable media

- Block servers. nife serves virtio-blk, NVMe and the JH7110 SD card controller. No USB mass
  storage driver exists: `partsfoundry/universal_serial_bus_host` builds the bulk-only transport's
  wrapper and status, and [milestone 859 (a USB mass-storage driver)](0859-usb-mass-storage.md) owns the driver. Until it lands,
  a FAT volume reaches the server through a second virtio-blk disk or an SD card.
- Partitions. A stick is usually one FAT partition in an MBR, and sometimes in a GPT.
  `crates/globally_unique_id_partition_table` and `crates/master_boot_record` parse both. The SD
  card server serves one window of the card, chosen at spawn
  (`crates/driver_process_contract/src/designware_mobile_storage.rs`), and Kani proves no request
  leaves it. That `Window` is not generic: it counts 512-byte sectors in groups of 8, so it would
  drop a partition's tail. The block protocol itself has no window. The window also matters on
  internal disks, since the FAT32 EFI system partition of
  [§244 (the installed disk has four partitions)](../decisions/0244-the-installed-disk-has-four-partitions.md)
  sits beside the launch store.
- Hot plug. The block roster is written once at boot, so a stick inserted later reaches nothing.
  Nothing starts a server for a new volume, and no command grants its tree to a session.

### Confinement

The server's grant follows `redoxfs_server`'s in `crates/system_initializer/src/file_service_tree.rs`:
its own region, one block channel, its file endpoint, its readiness report and the clock page, all
from its spawner in the supervision tree. Nothing more. The proof is a kernel-side test that
reads the server's capability space and finds one block endpoint and nothing that names another
volume, as the NVMe driver's confinement test does. `caps` reports only a command the shell runs, so
it cannot show a supervised server.

### Prior art, strongest first

- NetBSD runs its kernel `msdosfs` (`sys/fs/msdosfs`) in a user process with `rump_msdos(8)`
  (`usr.sbin/puffs/rump_msdos`). Its manual recommends it for untrusted images, because a corrupt
  image then crashes one server and not the kernel. That is this design's argument.
- FreeBSD keeps `msdosfs` in the kernel (`sys/fs/msdosfs`). It marks the volume dirty on a
  read-write mount, clears the mark on unmount, and writes the FSInfo hints on sync, as `mark_clean`
  does. `fusefs` exists, but its FAT ports are exFAT only.
- OpenBSD keeps `msdosfs` in the kernel (`sys/msdosfs`), and only the superuser mounts. It checks
  the FSInfo signatures and does not trust the free count.
- Fuchsia runs FAT as its own component (`src/storage/fuchsia-fatfs`, over the `fatfs` crate),
  launched with one block device handle. That shape matches this one.
- Genode loads FAT as a VFS plugin (`repos/libports/src/lib/vfs/fatfs`, or `msdosfs` through the
  rump plugin in `repos/dde_rump`) inside the component that holds the block session.
- Redox ships RedoxFS and no FAT server that we found.
- Linux (`fs/fat`) parses FAT in the kernel. `lklfuse` runs Linux's file systems in a user process.

### What each file system has to answer

- Where a mounted volume appears. [§50 (namespace composition)](../decisions/0050-namespace-composition.md)'s
  `bind` is the shape, and `grant_plan`'s mounted tree is its form in the shell. A mount that
  becomes ambient is the one outcome this system exists to refuse.
- What a read-only mount costs in authority. A stick is attacker-supplied bytes, which is
  `notes/untrusted-input-audit.md`'s surface with a larger parser behind it.
- What it claims about a crash. FAT has no journal. A write leaks a cluster and never shares one,
  except in a rename. That is tolerable on a stick and disqualifying on a backup, and the claim is
  measured with the crash injector, not inherited.

### The steps

Each step lands in nife with its check.

1. Lift the serve loop. `ext4_server`'s `Server`, `Sectors` and error mapping move to a shared
   crate, and `ext4_server` keeps its `Volume`. Done when `ext4_server`'s tests and the oracle
   pass unchanged on the moved code, after nife#4563.
2. A read-only FAT `Volume`. Done when every file of the crate's fixture images (dosfstools, mtools,
   a macOS host) reads byte-identical through protocol requests against `mtools`, and every
   mutating verb answers `ReadOnlyFilesystem`.
3. The confined program, as `ext4-server-qemu` starts `ext4_server_program`. The supervision tree starts it against a second virtio-blk disk, and the
   shell mounts its tree. Done when a QEMU test on all three architectures lists and reads the
   disk, the confinement test passes, and a hostile image faults only the server.
4. A partition window, served by a block caretaker. Done when a server for a FAT partition reads
   it, and a request outside the window answers an error from the caretaker, not the FAT server.
5. The properties field. `VolumeStatistics` gains `properties` with the bit `RENAME_SURVIVES_CRASH`,
   as the rename ruling states. The contract lives in [`moho_abi::file_system`](https://github.com/nifeos/moho_abi/blob/main/src/file_system.rs), so the
   change lands there first, and nife's pin follows in a separate pull request. Done when the
   contract's tests round-trip the field, `ext4_server` sets the bit, and a server that does not
   set it reads as not surviving.
6. Writes. The crate gains the explicit-time setter and the replacing rename, and the server sets
   and clears the clean bit. Done when `fsck.fat -n` passes after a scripted workload, and the
   crash injector's count is recorded: leaked clusters, and a second name on one chain only from
   a rename. The server clears `RENAME_SURVIVES_CRASH`.
7. Benchmark the FAT server. It runs the harness of
   [milestone 1133 (filesystem operations on one ext4 volume, through nife and through Linux)](1133-filesystem-operations-on-one-ext4-volume-nife-and-linux.md)
   (nife#4630: the operations role of `fs_test_client` and `run_fs_operations_comparison.sh`)
   against Linux's `vfat` on the same image, on aarch64, riscv64 and x86_64. The method is the
   one that milestone uses: the median of five runs, KVM on x86_64, and for Linux both the
   default mount and a `sync` mount for metadata operations, with `O_DIRECT` for data. Done when
   the table is in `bench/` with the method and its caveats, and a gap larger than the one that
   milestone found for ext4 has a `BUGS` entry.
8. A stick after boot. Done when a stick inserted after boot mounts on a command a person types,
   and unmount destroys the server's region. This waits on milestone 859 and on hot plug.

### What a commit costs

The server's commit cost follows the ruling on nife#4634, which settles what a reply promises a
client. FAT and ext4 share the serve loop, so the ruling governs both. FAT's commit is
`mark_clean`.

### Provisional rulings

These are the maintainer's provisional rulings of 2026-12-08 (UTC), each a two-way door.

- The serve loop is shared. FAT and ext4 run the same `Server` over their own `Volume`, as step 1
  describes, rather than a second copy of the loop.
- Extended attributes answer `Unsupported`. The read-only bit refuses writes to its file, and the
  hidden, system and archive bits are not exposed.
- Times are UTC. A time set is rounded down to two seconds, and one outside 1980 to 2107 answers
  `ValueTooLarge`. The crate gains a setter for an explicit time.
- The server is read-only first. A volume found dirty mounts read-only, and so does a device that
  cannot report its logical block size.
- A partition is served by a block caretaker. It is a small process with no direct memory access
  that holds the disk's endpoint and serves the unchanged block protocol over one window. This is
  the existing narrowing pattern of
  [§27 (the filesystem service)](../decisions/0027-filesystem-service.md)'s caretaker amendment
  and [§92 (a caretaker is supervised by the client it serves)](../decisions/0092-caretaker-lifetime.md). It costs one extra hop
  and a copy, and the disk server needs more than one client once two partitions are served. A
  narrowing verb in the block protocol stays possible later, as a breaking `moho_abi` release.
- The program is named `file_allocation_table_server`, for all three widths it serves.

#### Rename

The crate gains an additive replacing rename. It rewrites the destination's 32-byte short entry in
place, which is one sector, and then removes the source. This is the order of Linux's
`vfat_rename`. The server's open-node table holds the replaced chain until its last handle closes.
A crash leaves the destination old or new, and the source may survive as a second name on the same
chain, which `fsck.fat` repairs.

Here Linux leads the BSDs. FreeBSD, OpenBSD and NetBSD `msdosfs` remove the destination first, so a
crash can leave nothing at the destination's name, as a comment in NetBSD's `msdosfs_rename.c`
admits.

Ruled 2026-12-08 (UTC) by the architect: interface 15 keeps its promise that a rename is atomic
against a crash. `VolumeStatistics` gains a properties field, and in it a bit that reports whether
a rename on this volume survives a crash. The FAT server clears that bit, because its replacing
rename can leave the source as a second name on the same chain after a crash. A store that keeps the
promise sets it. The field is `properties` and the bit is `RENAME_SURVIVES_CRASH`; both names are
provisional.

#### A stick after boot

Deferred, and not brought until milestone 859 has a driver. A generation counter on the block
roster changes the frozen `blkrosv1` layout: version 2, a new magic, and the two copies that
[milestone 1083 (`clock_contract`: what an outside maintainer would fix)](1083-clock-contract-outside-review.md) gave
the clock page.

## The comparison with Linux holds the store constant

ext4 is the launch store
([milestone 1131 (ext4 becomes the launch store)](1131-ext4-becomes-the-launch-store.md)), so
[milestone 1133 (filesystem operations on one ext4 volume, through nife and through Linux)](1133-filesystem-operations-on-one-ext4-volume-nife-and-linux.md)
compares the same format on nife and on Linux. A gap there is the system's, and the store is
already held constant. The FAT benchmark of step 7 holds it constant the same way, with `vfat` on
the same image. ext2 keeps its place in the order above. Our ext2 would be young and Linux's
mature, so a gap on ext2 prices maturity as well as the system. The discipline in
`notes/benchmarks.md` applies unchanged.

## BUGS

- No row but FAT is priced. Read-only FAT is small, writable ext4 is not, and ZFS may never be right
  to own rather than take.
- Whether each file system is taken or written is a question for §46 (thin primitives, whole subsystems) per row, answered for FAT by
  milestone 813 and for ext4 by milestone 190.
- The `Volume` trait has three implementations, all over ext4: `Ext4Volume` in
  `crates/rsext4_volume`, and `Kernel` and `Library` in `tools/ext4_oracle`'s maturity drive. FAT
  is the first over another format, and a lane that finds FAT fits it badly says so rather than
  bending either.

## Index row

An operating system mounts media it did not format, and nife cannot. FAT comes first because that
is what a USB stick holds: a confined server per volume over `file_allocation_table`, speaking the
same file system protocol as `ext4_server`. ext2, ext4 and ZFS follow.
