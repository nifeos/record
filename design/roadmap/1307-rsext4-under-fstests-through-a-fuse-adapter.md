---
status: NOT-STARTED
raised: 2026-12-08
promoted_from: rsext4-under-fstests-through-a-fuse-adapter
milestone_dependencies: none
decision_dependencies: unwritten
machine_requirements: Linux x86_64 with /dev/fuse and /dev/kvm
specific_machine: none
needs_person: no
---
# 1307. rsext4 under fstests, through a FUSE adapter

Raised 2026-12-08 (UTC) by lane `lane/rsext4-fstests-fuse`, from a brief asking for a draft of this
work. This proposal builds nothing, and its names are provisional.

Reuse: `fuser` 0.19.0 (MIT, pure Rust, no default features) for the FUSE protocol. fstests at
`71641219` (2026-11-10) for the tests, and `tytso/xfstests-bld` to run them. In
`partsfoundry/rsext4`, `debugfs-compare/` is the model for running e2fsprogs as a separate program.
On crates.io, `ext4fs-fuse` 0.2.0 mounts ext4 read-only for forensics on another ext4 reader, so it
cannot serve here.

## Destination

rsext4 mounts on Linux through a small FUSE binary built on `fuser`. The binary lives in its own
repository, provisionally `partsfoundry/rsext4_fstests`. Each run tests the current `main` of
`partsfoundry/rsext4` (door 1). fstests' generic group runs against it with `FSTYP=fuse`, on a
hosted CI runner and on a developer's own Linux machine with one command. `mke2fs` formats every
image and `e2fsck -fn` checks it after each test (door 2).

The run executes the whole test set. `rsext4_fstests` keeps a list of the tests expected to fail,
and a job compares the run's xunit results with it. A test that fails and is not on the list fails
the job, and so does a listed test that passes. Each entry carries a category. An rsext4 defect
names the `partsfoundry/rsext4` issue whose fix removes it. A FUSE or adapter limit names the limit,
and step 5 files no rsext4 issue for it. A separate, short exclude list holds only the tests that
cannot run at all, such as one that hangs the virtual machine, each with its reason; `check` never
runs those.

The adapter never enables `fuser`'s `libfuse`, `libfuse2` or `libfuse3` features, which link the
LGPL libfuse. `fuser` builds without them by default.

## Journey

1. **The adapter.** A binary that opens an image file, mounts it with rsext4 and serves it through
   `fuser`, with a `mount.fuse.rsext4` helper of the shape fstests' `README.fuse` shows. The helper
   passes `fsname=<device>`, so `findmnt -S <device>` finds the mount, as
   `_check_if_dev_already_mounted` requires. The mount sets no `subtype=`, so `/proc/mounts` and
   `df -T` give its type as exactly `fuse`, which `_check_mounted_on` compares with `$FSTYP`. The
   adapter holds an exclusive lock on the image for as long as it runs, so a check or a second
   mount waits until it has written everything and closed the image. It maps rsext4's errors to
   errno values in one table. Done when the helper mounts an image that `mke2fs` made, a shell
   copies a tree in and out of it, and `e2fsck -fn` passes on the image after the unmount.
2. **A baseline run.** One full run of the generic group through `kvm-xfstests` on a developer's
   machine, with the per-test check of door 2. With `FSTYP=fuse`, `check` collects tests only from
   `tests/generic/` and `tests/fuse/`, so an `ext4/` test runs only when named one by one. At
   `71641219`, 68 of the 71 tests in `tests/ext4/` format the scratch device with ext4 options or
   run an e2fsprogs tool on it. Of the other three, `ext4/023` populates the image through code that
   refuses a `fuse` file system, and `ext4/056` formats with ext4 resize options. The baseline names
   `ext4/001`, the one left, and any other that runs. Done when the run completes, its xunit results
   sit with the lane's report, and they give the run time of each test.
3. **The two lists.** The expected-failures list and the exclude list, in `rsext4_fstests`, one
   test per line. Each expected failure carries its category and its issue or limit. The exclude
   list uses the format `xfstests-bld` reads, which `runtests.sh` passes to `check -E`. A script
   reads the run's `results.xml` and compares it with the expected-failures list. Done when a
   second run with both lists in place passes the comparison, and the comparison fails when an
   entry goes or a listed test starts to pass.
4. **The CI job.** A workflow in `rsext4_fstests` runs the same command as step 2 on a hosted runner
   against rsext4's current `main`, records the rsext4 commit it tested, runs the comparison and
   uploads the results. It reports only: it fails its own run and opens an issue in
   `rsext4_fstests`, and no rsext4 pull request waits on it. Done when the job is green and fails
   when run against an rsext4 commit that breaks a test not on the list.
5. **Failures become issues.** Each failing test in the rsext4 category, or each group with one
   cause, becomes an issue in `partsfoundry/rsext4`, labeled as found by fstests. A fix follows the
   fork's rule: it lands in the fork first and then goes to upstream. When the fix merges,
   the next run reports the listed test as passing, and a pull request to `rsext4_fstests` removes
   the entry and names the rsext4 commit that fixed it. Done when every rsext4 entry on the list
   names an open issue, and the list shrinks as the issues close.

## Running it in the test appliance

`kvm-xfstests` boots a Debian test appliance and runs `runtests.sh` inside it. Four things get the
adapter in:

- The file system configuration, `fs/fuse/` with its `config` and `cfg/` files, has to sit inside
  the `xfstests-bld` checkout that runs the command, at `test-appliance/files/root/fs/fuse/`:
  `parse_cli` checks the `-c` argument against that directory. `rsext4_fstests` holds the
  configuration, the adapter binary and its mount helper as an overlay, which the job copies into
  an `xfstests-bld` checkout pinned at one commit.
- `--update-files` packs `test-appliance/files` into the appliance at boot, so the binary and the
  helper travel under that tree, at `usr/local/sbin/`.
- The binary is a static build (`x86_64-unknown-linux-musl`) or one built in the appliance's own
  Debian release, so it runs on the appliance's C library.
- `--update-xfstests` replaces the appliance's own fstests with a tarball built from the
  `xfstests-bld` build tree, whose `config.custom` sets `XFSTESTS_COMMIT` to `71641219`. Without it
  the run uses whichever fstests the downloaded appliance carries.

## Licenses

rsext4 is Apache-2.0 and `fuser` is MIT, so the adapter is Apache-2.0 and links nothing else.
fstests, `xfstests-bld`, e2fsprogs and the kernel are GPL-2.0. They run only as separate programs,
inside the test virtual machine or as a job step, and the adapter neither copies nor links any code
of theirs. Three kinds of file sit next to GPL code, and the lane writes them from scratch. The two
lists hold only test names, categories and issue numbers. The `xfstests-bld` file system
configuration is a few shell functions the appliance sources. The comparison script reads the xunit
file. The fstests series of door 2 is a change to GPL-2.0 code and carries that license;
while it waits for upstream, `rsext4_fstests` keeps it as patch files under GPL-2.0, apart from
the Apache-2.0 crate. A `fusermount3` binary, if a non-root run uses one, is likewise a separate
program.

## Prior art

- fuse2fs (e2fsprogs) is the strongest. On 28 October 2025 (29 October UTC) Darrick Wong posted
  "[PATCHSET v6] fstests: support ext4 fuse testing", 33 patches that test fuse2fs as if it were the
  kernel ext4 driver ([cover letter](https://lists.openwall.net/linux-ext4/2025/10/29/21)). v6
  selects fuse2fs with `FSTYP=fuse.ext4`. In review, Wong proposed the reverse, `FSTYP=ext4` with
  `MOUNT_FSTYP=fuse.ext4` as the type passed to `mount -t` ([5 November
  2025](https://lists.openwall.net/linux-ext4/2025/11/05/43)). Several patches skip tests that need
  stacked mounts. Some of Wong's preparatory changes reached fstests before `71641219`, such as
  `9886baab`, which collects core dumps. None of the 33 patches of the series is in it. e2fsprogs'
  own `tests/` directory checks `e2fsck`, `mke2fs` and the journal, and has no test named for
  fuse2fs.
- fstests' own FUSE support came from Miklos Szeredi in January 2023 (`3aa3a26e`). With
  `FSTYP=fuse`, fstests treats the file system as it treats NFS: `_scratch_mkfs` only removes files
  (`common/rc`, `_scratch_mkfs`), and `_check_test_fs` and `_check_scratch_fs` do nothing.
  `README.fuse` shows it with libfuse's `passthrough_ll`. So the stock path tests the file
  operations and never checks the image.
- `fuser` 0.19.0 runs fstests against its own `simple` example (`xfstests.sh`,
  `xfstests.Dockerfile`), on a fstests fork kept at `fleetfs/fuse-xfstests`. Its script excludes 66
  generic tests, each with a comment. Many are FUSE or `fuser` limits, such as OFD locks, a
  read-only remount and inode flags through `statx`; Docker refuses others, or they run too slowly.
  That list is the first source for the FUSE category of the expected-failures list.
- lwext4 runs its own client and server pair (`fs_test.mk`) through mount, directory and file tests,
  and its CI checks the images its examples write with `e2fsck -fn` and `debugfs`. It does not run
  fstests.
- fuse-ext2 has no test suite in its repository. FreeBSD uses it as the file system under one fusefs
  regression test.
- NetBSD is the strongest BSD equivalent. `tests/fs/vfs` runs one set of ATF tests against every
  file system it knows, `ext2fs` and the puffs-backed `p2k_ffs` among them, in rump kernels without
  a VM.
- FreeBSD `tests/sys/fs/fusefs` tests the kernel's FUSE client against a mock daemon. It checks the
  protocol, not a file system behind it. pjdfstest, which began as FreeBSD's `fstest`, checks POSIX
  semantics and is a cheaper second suite than fstests.

Where this differs: no project runs fstests against an ext4 implementation that is not Linux's own
or fuse2fs. `fuser`'s run checks no image, since its example keeps its files in a directory. The
per-test format and check of door 2 restores for a FUSE server what `FSTYP=fuse` drops.

## Doors

1. Where the adapter lives. Ruled 2026-12-08 (UTC): option (b), its own repository in
   partsfoundry, provisionally `partsfoundry/rsext4_fstests`. The rsext4 fork carries only changes
   that are candidates for upstream, and the adapter is not one: upstream is the tgoskits monorepo
   for ArceOS and StarryOS, and a Linux FUSE harness is outside it. The adapter crate is
   `publish = false`. Each run takes rsext4's current `main` (`cargo update -p rsext4`) and records
   the commit it tested. So an rsext4 pull request that breaks the adapter does not fail; the next
   run of `rsext4_fstests` does. The two lists, the comparison script, the `cargo deny`
   configuration and the repository's own `CONTRIBUTING.md` live there, and rsext4's `CHANGES.md`
   gains no row. Creating the repository is a separate go, still to come.
2. How each image gets its format and its check. Ruled 2026-12-09 (UTC): option (a). A real
   check has to run after every unmount and charge the test that made the image, and the scratch
   device needs a format step. Stock `FSTYP=fuse` gives neither, and `xfstests-bld` does not help:
   `runtests.sh` calls `check_filesystem` once on `TEST_DEV`, after every test of a configuration
   has run, and only prints what it reports; it never formats or checks the scratch device. Before
   each test, `_try_wipe_scratch_devs` also runs `wipefs -a` on a scratch block device, so with no
   format step the next mount finds no ext4 superblock.
   - (a) A format and check hook for `FSTYP=fuse` in fstests. `_scratch_mkfs` runs a format program
     the configuration names, here `mke2fs` with `$MKFS_OPTIONS`. `_check_test_fs` and
     `_check_scratch_fs` unmount the device, wait until no process holds the image, and run a check
     program, here `e2fsck -fn`. `check` calls them after every test that used the device and marks
     that test failed when the check fails. The change is a series of five patches, generic to any
     FUSE server that keeps an image. The first fixes an fstests bug that loses a failed `TEST_DEV`
     check for every filesystem. The second lets `FSTYP=fuse` accept a FUSE mount with a subtype.
     The third makes the last unmount of an image wait until the server closes it. The fourth adds
     the format step, and the fifth adds the check and the repair of `TEST_DEV`. Together they add
     130 lines and remove 5 in `common/rc` and `common/config`, and add 55 lines to `README.fuse`.
     The series goes to fstests upstream; until it merges, the run applies it as patches to the
     pinned fstests before `xfstests-bld` builds its tarball.
   - (b) `FSTYP=ext4` with a FUSE mount type, on a fstests branch that carries the fuse2fs series.
     fstests then formats with `mke2fs`, checks with `e2fsck` after every test, and runs most
     `ext4/` tests. It rests on 33 unmerged patches whose interface is still changing between v6
     and review.
   - (c) The adapter checks its own image. At unmount it writes everything, runs `e2fsck -fn` and,
     on a failure, writes a `WARNING:` line to `/dev/kmsg`, which fstests' dmesg check fails a test
     on. It needs no change to fstests. But nothing in fstests waits for that check, so the line can
     arrive after the test's dmesg check and fail the next test, and the check reaches `TEST_DEV`
     only when a test unmounts it. It gives no format step: `_scratch_mkfs` still only removes
     files, so the scratch image must be a regular file that keeps whatever the last test left.
   - (d) Once per configuration, through `xfstests-bld`'s `check_filesystem`. As above, that is one
     unreported check of `TEST_DEV` at the end, and no check of any scratch image.

   (a) is the strongest option achievable now. fstests formats and checks every test's images as it
   does the kernel ext4 driver's, and a failure counts against the test that caused it. It needs a
   five-patch generic series, not a 33-patch series still in review. (c) needs no patch but blames
   the wrong test and leaves the scratch device unformatted. (b) is stronger in coverage, since it
   adds the `ext4/` tests, and becomes its own milestone once fstests merges the fuse2fs series.
   The upstream text is shown before it is filed.
3. Which tool formats the images. Provisional: option (a), `mke2fs` with its defaults,
   `metadata_csum` included. The alternatives are (b) rsext4's own format and (c) both, as two
   configurations. `mke2fs` tests rsext4 against images as Linux makes them, as `debugfs-compare/`
   does. (b) becomes a second configuration once (a) is green.
4. The `fuser` dependency. Ruled 2026-12-08 (UTC): option A. The ruling approves `fuser` 0.19 for
   the unpublished adapter crate only, with default features off and every libfuse feature refused.
   `cargo deny` in that crate enforces it, so a later change cannot enable them by accident.
5. When the job runs, and whether it blocks. Provisional: option (a), weekly and on dispatch,
   reporting through an issue in `rsext4_fstests`. The alternatives are (b) a required check in
   rsext4's merge queue and (c) the quick group in rsext4's merge queue with the full run weekly. A
   full run takes hours (below), so (b) holds every merge for hours. Either (b) or (c) needs
   `partsfoundry/rsext4` to call a reusable workflow from `rsext4_fstests` on its own pull request
   commit; until rsext4 does, the job reports and never blocks a merge. Revisit (c) once the list
   has been stable for four weeks.

Doors 3 and 5 are provisional. Door 3 is two-way. A later change to door 5 costs a new baseline.

## Costs

- Runner. A hosted `ubuntu-latest` runner. GitHub documents enabling `/dev/kvm` on its hosted Linux
  runners with a udev rule that sets the device's mode, not with group membership
  ([changelog, 2024-04-02](https://github.blog/changelog/2024-04-02-github-actions-hardware-accelerated-android-virtualization-now-available/)).
  `kvm-xfstests` boots its downloaded test appliance on a kernel built with `xfstests-bld`'s
  configuration, which sets `CONFIG_FUSE_FS=y`. The kernel build takes tens of minutes, and the job
  caches it by its configuration and version. Public repositories pay nothing for hosted minutes.
- Run time. Unmeasured; step 2 measures it. `xfstests-bld` states that `-g auto` across all of its
  ext4 configurations takes close to a day, so one configuration takes some hours on the kernel
  driver, and FUSE adds a round trip to every operation. A hosted job ends at six hours, so a matrix
  of jobs splits the full run by test name. Step 2 measures whether the quick group fits in one job.
- Locally. Any Linux machine with KVM runs the same command. The run needs no machine of the
  maintainers.

## Not included

- Building the adapter, creating `rsext4_fstests`, and any rsext4 fix. This proposal is the plan.
- Corrupted or hostile images. The lane crafts no image to break rsext4, and the run excludes
  fstests' `fuzzers` and `dangerous_fuzzers` groups.
- macOS and FreeBSD mounts through `fuser`. The tests run on Linux only.
- Performance. fstests checks behavior, and FUSE timings say little about rsext4.

## Index row

rsext4 meets the test suite every Linux file system answers to. fstests runs against it through a
FUSE adapter and checks each image after every test, each known failure is an issue or a named FUSE
limit, and a new failure fails the run.
