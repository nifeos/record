---
status: DECIDED
raised: 2026-11-28
decided: 2026-11-29
ratified_by: calef
---

# 331. When the ext4 server commits its journal

*The merge queue mints this section's number; 331 holds the place until then.*

Raised by milestone 190 (ext4, read and write), step 4 of its write half. nifeos/nife#4191 gives
`ext4_server` the write verbs.

## The rule

Option A, decided 2026-11-29 (UTC):

- `ext4_server` commits uncommitted work 5 seconds after the first change since its last commit.
- `SYNC`, unmount and a full journal still commit at once.
- An idle server arms no timer.
- The contract's `SYNC` text says the server "applies each write before replying", not "commits
  each write before replying". The promise after a successful `SYNC` is unchanged.

nifeos/nife#4199 builds the timer in `ext4_server` (landed as nifeos/nife@fc0346ee0), and
partsfoundry/file_system_contract#7 changes the contract sentence (landed as
partsfoundry/file_system_contract@aaafd1e).

The sections below are the analysis the rule was chosen from.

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

`file_system_contract`'s `SYNC` promises that "after a successful `SYNC` every acknowledged write
is on the medium the device calls durable". It also says the server "commits each write before
replying". That sentence describes RedoxFS. For ext4 a commit is a flush, so the sentence either
holds at a flush per request (option B below) or needs new words under every other option.

A timer is available. Milestone 106 (a wait that ends on either the interrupt or the deadline)
gives a thread a kernel timer that signals a notification. §101 (notification objects: async multiplexing without wait-any) lets a notification bound to the
server's thread end its receive. So a server can wait for a request and a deadline at once, and
`user_mode_runtime::sleep_until` already arms such a timer.

## Prior art

- Linux ext4 and jbd2: `commit=nrsec` defaults to 5 seconds and "limits the maximum age of the
  running transaction" (kernel.org, admin-guide/ext4). The same page says a power cut can lose up
  to the last 5 seconds of metadata changes. Under the default `data=ordered`, jbd2 forces file data
  out before the metadata that names it commits. jbd2 starts the clock when a transaction opens,
  so an idle volume never wakes; this lane recalls that from the source rather than reading it
  for this decision.
- Linux page writeback: dirty pages expire after `vm.dirty_expire_centisecs` (default 3000, 30
  seconds), and the flusher wakes every `vm.dirty_writeback_centisecs` (default 500). These are
  the defaults a stock kernel reports.
- FreeBSD: the syncer delays file data 30 seconds, directories 29 and metadata 28
  (`filedelay`, `dirdelay`, `metadelay` in `sys/kern/vfs_subr.c`), across 32 one-second queues.
  The comment there argues that delaying for tens of seconds saves bandwidth on short-lived files.
- lwext4, an embedded ext4 library in C, has no timer: every mutating call stops its
  transaction, and stopping it commits. It trades write cost for a promise that the journal holds
  every call that has returned.
- macOS: `fsync(2)` moves data to the drive, which may hold it in its cache and write it out of
  order; only `F_FULLFSYNC` asks the drive to make it permanent. A durability promise is only as
  strong as the flush under it, and this server's flush is the block server's.

So: Linux and FreeBSD bound loss by time (5 to 30 seconds), and small embedded libraries commit
each operation. POSIX itself promises durability only at `fsync`.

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
   be committing to.
7. *Same cost.* If B cost what A costs, B would still lose: its price is device flushes, not
   effort. If A cost what C costs, A would still win. The recommendation is not about effort.

## A concrete example

A client writes 2 MB of a borg segment in 16 requests over 2 seconds, then stops. Under A the first
request arms the timer and the server commits once, at 5 seconds; a power cut at 4 seconds loses
the segment, and the volume replays to the commit before it. Under B the 16 requests cost 16
commits, about 56 flushes. Under C the segment stays uncommitted until the client sends `SYNC`. A
client that syncs at its own transaction boundaries, as this lane recalls borg doing, loses no committed
transaction under any option; only A and B bound what a client that never syncs can lose.

*Name: provisional (the title and slug).*
