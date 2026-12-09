---
status: AMENDED
raised: 2026-11-28
decided: 2026-11-29
ratified_by: calef
---

# 331. When the ext4 server commits its journal

*The merge queue mints this section's number; 331 holds the place until then.*

Raised by milestone 190 (ext4, read and write), step 4 of its write half. nifeos/nife#4191 gives
`ext4_server` the write verbs. Amended 2026-12-10 (UTC), which settles nifeos/nife#4634.

## The rule

The end state, ruled 2026-12-10 (UTC):

- **Speed.** Ordinary operations (create, rename, unlink, a small write) cost tens of
  microseconds, as on Linux's default mount. The server batches changes in memory and commits them
  to the journal about every 5 seconds, 5 seconds after the first change since its last commit.
  `SYNC`, unmount and a full journal still commit at once, and an idle server arms no timer.
- **Durability** comes at `SYNC` alone, which is the file-system contract as it stands. The
  contract states it outright: a power cut or the server's death may lose acknowledged work that
  is not yet synced (partsfoundry/file_system_contract#23 and nifeos/moho_abi#52 add the
  sentence).
- **A power cut** leaves the disk consistent, holding everything up to the last commit.
- **An upgrade restart** loses nothing: the old server commits before it hands over.
- **A crash restart** never loses work silently. A server instance number, like NFSv3's write
  verifier, lets a client's runtime see the restart and resend or report an error, instead of
  reading rolled-back data as if nothing had happened.

Until the last step of [journey 11](../journeys/11-the-ext4-server-commits-on-a-timer.md) (the
ext4 server commits on a timer) the program commits before every reply that changed the volume
(`Server::handle_and_commit`), as it does today. `ext4_server` already holds the 5-second deadline (nifeos/nife#4199, landed as
nifeos/nife@fc0346ee0); the program does not wait on it yet. The journey's steps, in order:

1. Batched journal writes in partsfoundry/rsext4, so a commit costs fewer device requests.
2. A timer for the supervised server: the spawner makes a notification and binds it to the
   server's thread before start (a provisional maintainer ruling of 2026-12-10).
3. Commit before handover on an upgrade restart.
4. A restart verifier on the file-system wire, handled in std. Its wire shape is the architect's
   to rule when the journey reaches the step.
5. The power-cut, torn-write and dropped-write sweeps of milestone 997 (ext4 through rsext4, under
   the crash injector) pass with delayed commit. They include data blocks, and reused blocks,
   reaching the device before the commit that names them. ext4 refuses `journal_async_commit`
   with `data=ordered` for this reason.
6. The server switches to delayed commit.

partsfoundry/file_system_contract#7 changed the contract's `SYNC` text from "commits each write
before replying" to "applies each write before replying" (landed as
partsfoundry/file_system_contract@aaafd1e).

The rule came from the analysis in the sections below.

## The question

An ext4 volume changes in journal transactions. A change the server has applied sits in the running
transaction, in memory, until a commit writes it to the journal and flushes the device. Power lost
before the commit loses the change, and the volume replays to the last commit, consistent but older.
So the commit policy decides how much acknowledged work a power cut can take away, and what each
commit costs the device.

Today `rsext4` (partsfoundry/rsext4 at 4dcc95f, the revision nife pins) commits in four places, and
none is a timer:

- `sync`, which the server calls for the contract's `SYNC`;
- unmount;
- when the running transaction would outgrow the journal's capacity, as jbd2 does;
- at internal boundaries (a handle restart, a revoke after pending updates).

The library owns no timer and creates no task. Its MMP code says so: it returns the interval and
leaves the waiting to the embedder. So a policy based on time is the server's to build.

A client that never sends `SYNC` can therefore lose everything it wrote since mount, however long
ago. That is the gap.

## What the tree already does

`redoxfs_server` runs each mutating request as one RedoxFS transaction, and the transaction
commits before the reply (`FileSystem::tx` calls `commit`). It flushes the device only on `SYNC`.
A RedoxFS commit writes a new header but issues no flush, so it costs about one write.

`ext4_server_program` commits before every reply that changed the volume
(`Server::handle_and_commit`, from nifeos/nife@1cae53dc90, a provisional maintainer ruling of
2026-12-08). That buys more than the contract promises: a reply survives the server's death and a
power cut. It costs a create 4.9 ms on x86_64 under KVM, against 0.04 ms on Linux's default mount
(nifeos/nife#4633's medians), because each create makes about 11 block-service calls: 8
single-block journal writes, 2 flushes and a read. The file-service restart probe relies on the
extra. It kills the server inside its second `WRITE` and expects the first, never synced, to
survive.

`file_system_contract`'s `SYNC` promises that "after a successful `SYNC` every acknowledged write
is on the medium the device calls durable", and that the server "applies each write before
replying". A reply promises only that later requests see the change.

A timer is available. Milestone 106 (a wait that ends on either the interrupt or the deadline)
gives a thread a kernel timer that signals a notification. §101 (notification objects: async multiplexing without wait-any) lets a notification bound to the
server's thread end its receive. So a server can wait for a request and a deadline at once, and
`user_mode_runtime::sleep_until` already arms such a timer. A supervised server cannot yet get one
bound to its thread; step 2 of the journey gives it one.

## Prior art

This section reads FreeBSD first for delayed writes, since its syncer is the most developed of
the three BSDs. OpenBSD and NetBSD differ in the interval and in the journal.

- FreeBSD: the syncer delays file data 30 seconds, directories 29 and metadata 28
  (`filedelay`, `dirdelay`, `metadelay` in `sys/kern/vfs_subr.c`), across 32 one-second queues.
  The comment there argues that delaying for tens of seconds saves bandwidth on short-lived files.
- OpenBSD FFS: one delay for everything, `syncdelay`, 30 seconds (`SYNCER_DEFAULT` in
  `sys/kern/vfs_sync.c`, whose comment says "It is useful to delay writes of file data and
  filesystem metadata for tens of seconds"). `fsync(2)` moves a file's data and attributes "to a
  permanent storage device" and says nothing of the drive's cache. Soft updates no longer run on
  OpenBSD; the 7.4 release made the mount option a no-op (from release notes as reported, not
  read for this decision).
- NetBSD WAPBL (`mount -o log`): wapbl(4) "provides meta-data journaling", and `fsync(2)` "causes
  all outstanding metadata transactions to be committed to disk, introducing additional latency".
  The syncer's `ffs_sync` flushes the log without waiting, and `wapbl_should_flush` in
  `sys/kern/vfs_wapbl.c` also flushes when the buffered bytes, buffers or transaction length pass
  a threshold. File data is not journaled; `ffs_fsync` writes it before the log flush, the
  ordering step 5 asks of `rsext4` (read from the code, not stated in a comment).
- NFSv3 (RFC 1813): a `WRITE` may be `UNSTABLE`, and then "the server is free to commit any part
  of the data and the metadata to stable storage" later; `COMMIT` makes it stable. Each reply
  carries a write verifier that "must be unique between instances of the NFS version 3 protocol
  server, where uncommitted data may be lost". A client that sees it change must "retransmit all
  of the buffers containing uncommitted cached data" (section 3.3.21). That is step 4's model: the
  server stays free to lose uncommitted work across a restart, and the client always learns of it.
- Membrane (Sundararaman et al., FAST 2010) checkpoints a kernel file system and keeps an
  in-memory log of operations since; after a crash it "restarts the file system from the most
  recent checkpoint, and replays the in-memory operation log", and applications never notice.
  Re-FUSE (Sundararaman et al., EuroSys 2011) does the same for user-space FUSE servers, logging
  system calls so in-flight requests re-execute after a restart. Both hide the loss by replaying
  it on the server side; nife puts the resend in the client's runtime, as NFS does, so a server
  keeps no log of acknowledged work.
- MINIX 3: the reincarnation server restarts a crashed driver or server, and recovering a crashed
  file server is the case it handles least well (from memory, not read for this decision). Its
  live update work (Giuffrida et al., ASPLOS 2013, on PROTEOS, a MINIX 3 descendant) updates a
  process only in "state quiescence", transfers state to the new version and rolls back if the
  transfer fails. Step 3 is that quiescence for this server: commit, then hand over.
- Fuchsia: fxfs flushes its journal under memory or space pressure, not on a timer, and
  `fuchsia.io`'s `Sync` "does not guarantee the underlying media has persisted the information".
  A client of a file system component that restarts sees its channel close (`ZX_ERR_PEER_CLOSED`,
  from Fuchsia's error-code guide); nothing tells it whether acknowledged work survived.
- Linux ext4 and jbd2 (cross-check): `commit=nrsec` defaults to 5 seconds and "limits the maximum
  age of the running transaction" (kernel.org, admin-guide/ext4). The same page says a power cut
  can lose up to the last 5 seconds of metadata changes. Under the default `data=ordered`, jbd2
  forces file data out before the metadata that names it commits, and ext4 refuses
  `journal_async_commit` with `data=ordered` (`fs/ext4/super.c`). Dirty pages expire after
  `vm.dirty_expire_centisecs` (30 seconds).
- lwext4, an embedded ext4 library in C, commits on every mutating call. It trades write cost for
  a promise that the journal holds every call that has returned.
- macOS: `fsync(2)` moves data to the drive, which may hold it in its cache and write it out of
  order; only `F_FULLFSYNC` asks the drive to make it permanent. A durability promise is only as
  strong as the flush under it, and this server's flush is the block server's.

So every system above bounds loss by time (5 to 30 seconds) or by pressure, and promises
durability only at `fsync` or its equivalent. Only NFSv3 tells a client that a restart lost work.

## Why a restartable server is not an in-kernel file system

An in-kernel file system has two failures, and both are the machine's: a power cut, or a panic
that reboots. Either one takes the applications down with the file system, so no running program
ever sees the volume step back. The 5-second window costs only what a reboot already costs.

A user-space server has a third failure: it dies and restarts while its clients keep running. A
client then holds an acknowledgment for work the new instance never saw, and its next read can
return older data with no error. That is silent loss, which a delayed commit makes possible and an
in-kernel file system never faces. nife meets it in two ways. An upgrade restart happens on
purpose, so the old instance commits before it hands over and loses nothing (step 3). A crash
comes without warning, so the new instance carries a new instance number, and a client's runtime that sees the
number change resends or reports an error (step 4), as an NFSv3 client does on a new write
verifier. Membrane and Re-FUSE answer the same failure by replaying a server-side log; a
commit-before-reply server answers it by paying a flush for every change.

## What each option costs, measured

200 files, each created and given 4 KiB, on a 64 MiB image with 4 KiB blocks and 512-byte sectors.
`rsext4` at 4dcc95f through `tools/ext4_oracle`'s `ext4_oracle_write`, with device writes and
flushes counted by `strace`. Every image passed `e2fsck -fn` afterwards.

| when it commits | device writes | device flushes |
|---|---|---|
| at unmount only (one commit) | 249 | 9 |
| after each file (a create and a write) | 2,147 | 654 |
| after every mutating request | 3,325 | 1,410 |

A commit costs 3 to 3.5 flushes and 8 to 11 writes, however little it carries. Committing each request costs
13 times the writes and 157 times the flushes of committing once. A time bound costs one commit
per interval while writes arrive, and nothing while the volume is idle.

## The options

**A. A 5-second bound on the age of uncommitted work, plus everything `rsext4` already does.**
(Recommended.) The first change after a commit arms a timer for 5 seconds; when it fires, the
server commits. `SYNC`, unmount and a full journal still commit at once. A power cut loses at most
the last 5 seconds of acknowledged work, as on Linux. An idle server arms nothing. The contract's
`SYNC` text changes "commits each write before replying" to "applies each write before replying",
and the promise after `SYNC` stays word for word.

**B. Commit after every mutating request.** What lwext4 does, and what the contract sentence
literally says. Nothing acknowledged is ever lost, which is more than POSIX promises. It costs 157
times the flushes measured above, and every client's request waits for the device. On flash it
spends erase cycles on short-lived files that A would never commit.

**C. `SYNC`, unmount and a full journal only (today).** Cheapest, and loss is unbounded: a client
that never syncs can lose a whole session. It also leaves the contract sentence untrue.

**D. Commit after a count of requests or bytes, with no timer.** Bounds loss by work rather than
time, so a server left idle after one write holds it uncommitted forever. It loses to A on the case
that matters, and needs no less code.

## Recommendation, and the seven questions

A, with the interval a named constant (5 seconds, Linux's default) rather than a mount option, until
a caller needs another value.

1. *What lost.* B on cost (measured above) and C on its unbounded loss. D because an idle server
   never commits.
2. *The tree.* `redoxfs_server` commits per request because a RedoxFS commit is one write without
   a flush. An ext4 commit is a flush, so the same rule costs far more here; A keeps `SYNC`'s
   meaning identical across both servers.
3. *Prior art.* Above. Linux's 5 seconds is the expectation a drive formatted on Linux already
   carries.
4. *The premise.* That `rsext4` commits only on `sync` and unmount was not quite right: it also
   commits when the journal fills and at internal boundaries. None of these bounds time, so the
   gap stands.
5. *Cost.* Measured above. A adds one timer and one notification to the server, an estimated
   30 lines; B is one call per request.
6. *Reversibility.* Two-way. Nothing outside nife uses the server yet. The interval is a server
   behavior, not a contract promise: the contract promises durability only at `SYNC`, so moving
   between A, B and C later changes no client's guarantee. This is why A does not conflict with
   preferring the stricter option first: the stricter promise (B's) is not what the contract would
   be committing to. What this answer missed is the restart: under A a server that dies and
   restarts hands its running clients an older volume with no error. Steps 3 and 4 of the rule
   close that before the program leaves B.
7. *Same cost.* If B cost what A costs, B would still lose: its price is device flushes, not
   effort. If A cost what C costs, A would still win. The recommendation is not about effort.

## A concrete example

A client writes 2 MB of a borg segment in 16 requests over 2 seconds, then stops. Under A the first
request arms the timer and the server commits once, at 5 seconds; a power cut at 4 seconds loses
the segment, and the volume replays to the commit before it. Under B the 16 requests cost 16
commits, about 56 flushes. Under C the segment stays uncommitted until the client sends `SYNC`. A
client that syncs at its own transaction boundaries, as this lane recalls borg doing, loses no committed
transaction under any option; only A and B bound what a client that never syncs can lose.

If instead the server crashes at 4 seconds and its supervisor restarts it, the new instance
replays the journal to the commit before the segment and answers with a new instance number. The
client's runtime sees the number change on its next reply. It resends the 16 writes if it kept
them, or reports an error to the program, rather than reading the older file as current. Which of
the two it does is step 4's to settle.

*Name: provisional (the title and slug).*
