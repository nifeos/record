---
status: PROPOSED
raised: 2026-12-08
milestone_dependencies: none
decision_dependencies: unwritten
machine_requirements: Linux x86_64 with /dev/fuse and /dev/kvm
specific_machine: none
needs_person: no
---
# rsext4 under fstests, through a FUSE adapter

Raised 2026-12-08 (UTC) by lane `lane/rsext4-fstests-fuse`, from a brief asking for a draft of this
work. This proposal builds nothing, and its names are provisional.

Reuse: `fuser` 0.19.0 (MIT, pure Rust, no default features) for the FUSE protocol. fstests at
`71641219` (2026-11-10) for the tests, and `tytso/xfstests-bld` to run them. In
`partsfoundry/rsext4`, `debugfs-compare/` is the model for running e2fsprogs as a separate program,
and `fuzz/` is the model for a nested crate that is never published. On crates.io, `ext4fs-fuse`
0.2.0 mounts ext4 read-only for forensics on another ext4 reader, so it cannot serve here.

## Destination

rsext4 mounts on Linux through a small FUSE binary built on `fuser`. fstests' generic group runs
against it with `FSTYP=fuse`, together with the ext4 tests that apply, on a hosted CI runner and on
a developer's own Linux machine with one command. `partsfoundry/rsext4` keeps a list of the tests
expected to fail, and each entry names the rsext4 issue that will remove it. A test that newly
fails, or one on the list that starts passing, fails the run.

The adapter never enables `fuser`'s `libfuse`, `libfuse2` or `libfuse3` features, which link the
LGPL libfuse. `fuser` builds without them by default.

## Journey

1. **The adapter.** A binary that opens an image file, mounts it with rsext4 and serves it through
   `fuser`, with a `mount.fuse.rsext4` helper of the shape fstests' `README.fuse` shows. It maps
   rsext4's errors to errno values in one table. Done when the helper mounts an image that `mke2fs`
   made, a shell copies a tree in and out of it, and `e2fsck -fn` passes on the image after the
   unmount.
2. **A baseline run.** One full run of the generic group, plus the `ext4/` tests that apply, through
   `kvm-xfstests` on a developer's machine. Done when the run completes, its xunit results sit with
   the lane's report, and they give the run time of each test.
3. **The expected-failures list.** A file in `partsfoundry/rsext4`, one test per line, each with the
   issue that covers it, in the exclude format `xfstests-bld` reads. Done when a second run with the
   list in place passes, and a test removed from the list fails the run.
4. **The CI job.** A workflow job runs the same command as step 2 on a hosted runner, with the list,
   and uploads the results. Done when the job is green on `main` and fails on a pull request that
   breaks a test not on the list.
5. **Failures become issues.** Each failing test, or each group with one cause, becomes an issue in
   `partsfoundry/rsext4`, labeled as found by fstests. A fix follows the fork's rule: it lands in
   the fork first and is then carried to upstream. Done when every entry on the list names an open
   issue, and the list shrinks as the issues close.

## Licenses

rsext4 is Apache-2.0 and `fuser` is MIT, so the adapter is Apache-2.0 and links nothing else.
fstests, `xfstests-bld`, e2fsprogs and the kernel are GPL-2.0. They run only as separate programs,
inside the test virtual machine or as a job step, and the repository neither copies nor links any
code of theirs. Two files sit next to GPL code, and the lane writes both from scratch. One is the
expected-failures list, which holds only test names and issue numbers. The other is the
`xfstests-bld` file system configuration (`fs/<name>/config`), a few shell functions the appliance
sources. A `fusermount3` binary, if a non-root run uses one, is likewise a separate program.

Where the adapter lives is door 1.

## Prior art

- fuse2fs (e2fsprogs) is the strongest. In October 2025 Darrick Wong posted a 33-patch series to
  fstests that tests fuse2fs as if it were the kernel ext4 driver. `FSTYP` stays `ext4`, a separate
  mount type selects the FUSE driver, and the series skips tests that need stacked mounts or
  casefolding. fstests `71641219` does not hold it. e2fsprogs' own `tests/` directory checks
  `e2fsck`, `mke2fs` and the journal, and has no test named for fuse2fs.
- fstests' own FUSE support came from Miklos Szeredi in January 2023 (`3aa3a26e`). With
  `FSTYP=fuse`, fstests treats the file system as it treats NFS: `_scratch_mkfs` only removes files,
  and the consistency check does nothing. `README.fuse` shows it with libfuse's `passthrough_ll`. So
  the stock path tests the file operations and never checks the image.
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
or fuse2fs. The `xfstests-bld` configuration restores the image check that `FSTYP=fuse` drops, once
per configuration (door 2).

## Doors

1. Where the adapter lives. (a) A nested crate in `partsfoundry/rsext4`, `publish = false`, with its
   own `[workspace]` as `fuzz/` has, listed under "Changes only this fork needs" in CHANGES.md. (b)
   Its own repository in partsfoundry, which pins an rsext4 commit. Recommend (a). A crate gets its
   own repository only when it publishes or serves more than one repository, and the adapter does
   neither. It also builds against the rsext4 of the same commit, so a change that breaks the
   adapter fails in its own pull request. The root `Cargo.toml` does not change, so the upstream
   merge gains no conflict.
2. How fstests sees the file system. (a) `FSTYP=fuse`, as the destination states, with an
   `xfstests-bld` configuration whose `format_filesystem` runs `mke2fs` and whose `check_filesystem`
   runs `e2fsck -fn` once per configuration. Few `ext4/` tests can run, since fstests runs no ext4
   tool on a `fuse` device, and the baseline names which. (b) `FSTYP=ext4` with a FUSE mount type,
   on a fstests branch carrying the fuse2fs series. That adds a check after every test and most
   `ext4/` tests, but rests on unmerged patches. Recommend (a) now. Move to (b) when fstests merges
   the series, as its own milestone.
3. Which tool formats the images. (a) `mke2fs` with its defaults, `metadata_csum` included. (b)
   rsext4's own format. (c) Both, as two configurations. Recommend (a): it tests rsext4 against
   images as Linux makes them, as `debugfs-compare/` does. Add (b) as a second configuration once
   (a) is green.
4. The `fuser` dependency. CONTRIBUTING.md holds a pull request that adds a dependency until a
   maintainer approves it, and `fuser` is a third-party crate. Recommend approval of `fuser` 0.19
   for the unpublished adapter crate only, with no libfuse feature. `cargo deny` in that crate
   refuses the libfuse features, so a later change cannot enable them by accident.
5. When the job runs, and whether it blocks. (a) Weekly and on dispatch, reporting through an issue.
   (b) In the merge queue, as a required check. (c) The quick group in the merge queue and the full
   run weekly. Recommend (a) until the list is stable for four weeks, then (c). A full run takes
   hours (below), so (b) would hold every merge for hours.

Doors 1 and 3 are two-way. Door 4 is a dependency approval, which only a maintainer gives. A later
change to door 2 or 5 costs a new baseline.

## Costs

- Runner. A hosted `ubuntu-latest` runner, which exposes `/dev/kvm` once the runner user is in the
  `kvm` group. `kvm-xfstests` boots its downloaded test appliance on a kernel built with
  `xfstests-bld`'s configuration, which sets `CONFIG_FUSE_FS=y`. The kernel build takes tens of
  minutes, and the job caches it by its configuration and version. Public repositories pay nothing
  for hosted minutes.
- Run time. Unmeasured; step 2 measures it. `xfstests-bld` states that `-g auto` across all of its
  ext4 configurations takes close to a day, so one configuration takes some hours on the kernel
  driver, and FUSE adds a round trip to every operation. A hosted job ends at six hours, so a matrix
  of jobs splits the full run by test name. The quick group should fit in one job.
- Locally. Any Linux machine with KVM runs the same command. The run needs no machine of the
  maintainers.

## Not included

- Building the adapter, and any rsext4 fix. This proposal is the plan.
- Corrupted or hostile images. The lane crafts no image to break rsext4, and the run excludes
  fstests' `fuzzers` and `dangerous_fuzzers` groups.
- macOS and FreeBSD mounts through `fuser`. The tests run on Linux only.
- Performance. fstests checks behavior, and FUSE timings say little about rsext4.

## Index row

rsext4 meets the test suite every Linux file system answers to: fstests runs against it through a
FUSE adapter, each known failure is an issue, and a new failure fails the run.
