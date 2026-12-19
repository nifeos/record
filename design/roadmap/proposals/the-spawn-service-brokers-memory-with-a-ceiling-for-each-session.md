---
status: PROPOSED
raised: 2026-12-12
milestone_dependencies: none
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# The spawn service brokers memory with a ceiling for each session

Raised 2026-12-12 (UTC) by lane `lane/spawn-service-memory-broker`, from the ruling of that day on
who owns the memory a command runs in. Name: provisional.

Reuse: the spawn service's request loop and `program_table::spawn_protocol`, which already carry
every job request; `MemoryRegion::USAGE`, whose `Gone` answer tells a holder that a region it split
no longer exists; and `DESTROY_SUBTREE` ([§321 (reclaiming a whole region
subtree)](../../decisions/0321-reclaiming-a-whole-region-subtree.md)). The broader [memory manager
server](a-memory-manager-server.md) proposal serves long-running services; this milestone serves
sessions only and needs no new component.

## The destination

Ruled 2026-12-12 (UTC). The spawn service acts as a memory broker, and it keeps a ceiling for each
session.

- A shell asks the service for each job's region. The service charges that region against the
  session's ceiling in a ledger and delegates it. The shell still holds the region.
- A `swish -c` child's ceiling is a slice of its parent's. The parent passes it the way it passes
  the pass list ([nifeos/nife#4771](https://github.com/nifeos/nife/issues/4771), ruling B of
  2026-12-12).
- At first the ceilings add up to no more than the pool. Overcommit may come later, and only if
  someone wants it.
- The stopgap child budget of 448 pages
  ([nifeos/nife#4773](https://github.com/nifeos/nife/issues/4773)) becomes a child's default
  ceiling.
- The ruling rejected a pool with no limit.
- The `^C` ruling on [nifeos/nife#4774](https://github.com/nifeos/nife/issues/4774) stands. The
  parent keeps the child's region and destroys it on `^C`.

A separate lane ([nifeos/nife#4782](https://github.com/nifeos/nife/issues/4782)) sizes the
progenitor's root from the machine's memory and leaves the remainder with the spawn service as the
pool. This milestone starts from that pool.

## Where memory went before the broker

Read on nifeos/nife@cb7f3e6f4b. The shell's budget is one region that the progenitor splits at boot
(`split_shell_budget` in `crates/system_initializer/src/boot_sequence.rs`): half of what is free
after the boot servers, and never less than `SHELL_BUDGET_PAGES`, 1,896 pages. The shell splits
every held job's region from that budget, as milestone 933 (every job is built the way a supervised
job is) ruled. A `swish -c` child gets `SHELL_CHILD_BUDGET_PAGES`, split from the parent's budget,
and the service refuses any other size (`crates/system_initializer/src/shell_child.rs`). The
service pays for the child shell's own process region from its job pool. A `std` program reads its
heap from the one region at `std_runtime_contract::MEMORY_REGION_SLOT`.

A region is a contiguous run of pages, committed at SPLIT. The kernel has no method that grows one.
[§16 (object revocation)](../../decisions/0016-object-revocation.md) returns a destroyed child's pages
to its parent once no live region sits above it, so a hole under a live child stays. The outcome
below and [`notes/system-initializer/the-spawn-service.md`](../../../notes/system-initializer/the-spawn-service.md)
state the rule in force now.

## The outcome in force now

Steps 1 to 9 landed. J1 to J9 of [nifeos/nife#4784](https://github.com/nifeos/nife/issues/4784)
have merged, and this record pull request is J10.

1. The session ledger and boot ceiling table landed in
   [nifeos/nife#4839](https://github.com/nifeos/nife/pull/4839) (J4): `ROOT_CEILINGS` gives the
   console `Ceiling::ShellBudget` and a graphical terminal session
   `GRAPHICAL_TERMINAL_SESSION_PAGES`; the boot checks their sum against the console arena plus the
   remainder pool and halts over it. An isolated child's ceiling is its slice, charged whole to the
   parent's ledger, so the table holds only root sessions.
2. The `spawn_protocol` region request landed in
   [nifeos/nife#4847](https://github.com/nifeos/nife/pull/4847) (J5). The service admits a console
   region request against the ledger using the console arena's `COMMITTED` watermark, and splits
   it from the console arena. It refuses a request past the ceiling with `SPAWN_AT_CEILING`,
   carrying pages left and pages asked. It refuses an isolated child's request because the child
   splits its own jobs from its slice.
3. `swish` asks the service for every region it splits and the shell holds no budget, in
   [nifeos/nife#4849](https://github.com/nifeos/nife/pull/4849) (J6). Slot 3 is the shell's own
   32-page region (`SHELL_OWN_REGION_PAGES`) for what it retypes. The jobs the shell holds, `--mem`
   grants, pipe regions, argv and staging pages and child slices are region requests.
4. `swish -c` takes a slice of its parent's ceiling in
   [nifeos/nife#4892](https://github.com/nifeos/nife/pull/4892) (J7). The default is 448 pages
   (`SHELL_CHILD_BUDGET_PAGES`): 46 fixed pages, one 384-page `std` region and 18 pages headroom.
   `--pass memory=<pages>` sets another size within the bounds `is_isolated_child_slice` checks.
   The service admits the child's process region from the console arena and charges the slice
   through the ledger. A ledger check replaces the old equality check in `shell_child.rs`.
5. A session's end reclaims its arena and the service sweeps what its held jobs still hold in
   [nifeos/nife#5083](https://github.com/nifeos/nife/pull/5083) (J8). The parent destroys the
   child's process region and slice on its status or on `^C`, and the `^C` path keeps its shape.
   The service frees the file and mounted-tree windows, resolver grants, installer reply endpoint
   and due mark for the child's held labels.
6. `free` and `slabtop` read the session ledger page through `spawn_protocol` in
   [nifeos/nife#4838](https://github.com/nifeos/nife/pull/4838) (J1), carrying fork 9a D. Each
   session has a read-only page retyped from its arena. The service rewrites it from the arena's
   `USAGE` records before each job that sets `LEDGER_BIT`, and places it at `ledger_page::SLOT`
   with `READ` only. A shell passes the page to built-in `free` and `slabtop` by its pass list,
   keyed on the resolved `program_table::Program` row. It passes the page to a packaged program
   too when the program's `INTERFACES` note declares the ledger page interface.
7. `moho_abi` removed `Manifest::job_budget`, `SHARE_SLOT` and `ManifestAuthorities::SHARE` in
   [nifeos/moho_abi#70](https://github.com/nifeos/moho_abi/pull/70) (J2), with grant interface
   2.0, after J1; [nifeos/nife#4899](https://github.com/nifeos/nife/pull/4899) (J3) bumped the pin
   and landed the forced deletions, and [nifeos/moho_abi#66](https://github.com/nifeos/moho_abi/issues/66)
   closed. Bit 6 stays retired and slot 12 unassigned.
8. `script/swish-check` carries the three lines on every architecture from
   [nifeos/nife#4824](https://github.com/nifeos/nife/pull/4824) (J9, merged at
   `9cb26dccb1fce06f1b4a5858fdb2557f04b09d09`). A child session's ceiling shows `Yours: 1792`, and
   a line over its ceiling refuses while the console runs. `swish -c 'mdr README.md | wc'` prints
   `1 4 26`. A `^C` inside a child leaves the parent's ledger as before.
9. This record change (J10) states the notes and §336's rule in force now.

## Prior art

Genode is the closest. init holds the machine's RAM, and its configuration gives each child a quota
(`<resource name="RAM" quantum="..."/>`). A child that runs short calls `Parent::resource_request`,
and the parent, or whatever manages init's configuration, may raise the quota. The reverse is
`yield_request`. A client also donates part of its quota to a server with each session and with
`upgrade`. Nothing overcommits, each session pays for itself, and growth goes through an explicit
request.

FreeBSD's rctl sets ceilings for a user, a login class, a jail or a process, once the boot
enables racct (`rctl -a loginclass:staff:memoryuse:deny=512m`). `login.conf` sets the older per-process
limits through `setrlimit`. These ceilings reserve nothing. Their sum may exceed RAM, and exhaustion
falls to the pager and the out-of-memory killer.

seL4 with capDL donates untyped memory statically, as the specification lays out, and the loader
runs no pool server. Running out is the holder's problem. nife's boot servers work this way today.

Linux cgroup v2 is the cross-check. `memory.max` is a hard ceiling, `memory.high` throttles, and
`memory.min` and `memory.low` protect a group's pages. Charges are hierarchical: a child group's
pages count against every ancestor, which is how a `swish -c` slice behaves. The ceilings may add up
to more than RAM, and the kernel charges pages as a process touches them.

Fuchsia, as far as this lane can tell and without a check of its source, sets no hard memory
ceiling on a job. Zircon signals memory pressure to the whole system and kills processes when it
runs out. Attribution there is a tool a person reads afterwards, not a refusal at the request.

## Where nife differs

nife commits pages when it grants a region, and it refuses at the request. It never kills a process
for memory. Genode agrees on both points, but a Genode child holds its own RAM account. In nife the
shell holds each job's region, and a parent holds its child's, so the holder can stop what it
started. rctl and cgroups charge pages as a process touches them, and both allow overcommit; nife does neither at
first.

An example, with numbers chosen to illustrate. Say the pool holds 40,000 pages after nife#4782, and
two shells hold ceilings of 16,000 pages each, the console's and a graphical terminal's. The other
8,000 pages stay unassigned. In the second shell, `./big` asks for a region near the 64 MiB image
ceiling, 16,384 pages. The service refuses it at that shell's ceiling, and `wc notes.txt` in the
first shell runs unaffected. Under rctl both shells could start, and the pager would decide later.

Now the first shell runs `swish -c 'mdr README.md | wc'`. The service charges a 448-page slice to the
first shell's ledger, and the child's ceiling is that slice. `mdr`'s 384-page `std` region and
`wc`'s 60-page region, 444 pages in all, are non-held pipeline stages, so the service splits them
from the job pool and not from the slice. A `^C` destroys the child's process region, the service
sweeps what the child still holds, and the first shell's ledger drops back by the slice.

## Forks

Each fork gives options and a recommendation. The maintainer decided forks 1 to 6, 8 and 9
provisionally, each taking option A unless it says otherwise; the architect ruled fork 7 (C) on
2026-12-12 and fork 9a (D) on 2026-12-13. A close call takes the stricter option, because relaxing
it later breaks nobody and tightening it does.

### Fork 1: how each root session gets its ceiling

- A. A build-time table in `system_initializer`, one row for each kind of session (console,
  graphical terminal), whose sum the boot checks against the pool.
- B. An equal share of the pool for each session the boot expects.
- C. The owner's configuration, read at boot.

Decided: A, provisional, maintainer, 2026-12-12.

Recommendation: A, with today's arithmetic as the defaults. C can replace the table later without
changing what a session sees. Two-way: nothing here reaches a published crate.

### Fork 2: how the ledger charges a child's slice

- A. The parent's ledger charges the whole slice when the child starts and frees it when the child
  ends. The child shell's own process region counts against the parent outside the slice, so 448
  keeps the stopgap's meaning.
- B. The cgroup way: a child's draws count against both ledgers as they happen, and the slice is
  only a cap, so children's slices may add up to more than the parent's ceiling.

Decided: A, provisional, maintainer, 2026-12-12.

Recommendation: A. It is the no-overcommit rule inside a session, and B can follow with overcommit.
Two-way.

### Fork 3: fragmentation, since regions are contiguous

The pool works like a stack. Sessions that interleave their draws leave holes under live regions,
and the ledger can then allow a request that no contiguous run can meet.

- A. One arena for each session. The service splits a region the size of the ceiling from the pool
  when the session starts, and grants every draw from that arena. Sessions never interleave. While
  ceilings do not overcommit, this costs nothing the ceilings had not already promised.
- B. One shared pool. The service grants from the top of the pool, accepts the holes, and refuses
  with a distinct answer when the ledger has room and the pool has no run.
- C. A kernel change, so a SPLIT may place a child in a hole that fits. The published interface
  stays the same, and the kernel allocator changes.

Decided: A, provisional, maintainer, 2026-12-12.

Recommendation: A at first. B or C comes with overcommit or with raises. A also settles fork 4 and
most of fork 7. Two-way, provided fork 7 publishes nothing that names the arena.

### Fork 4: what reclaims a session's regions when it ends

A child's jobs draw from the service, not from a region the parent holds, so the parent's DESTROY
on `^C` no longer reaches them by itself.

- A. Under fork 3 A, the child's arena is a split of the parent's arena, and the parent holds it.
  DESTROY_SUBTREE on `^C` reclaims the child and everything it drew, with no new verb.
- B. The service keeps a copy of each region it grants. When a session ends, whether by exit or by
  `release`, it destroys every region that session still has charged.

Decided: A, provisional, maintainer, 2026-12-12.

Recommendation: A, which keeps the nife#4774 ruling literally true. B is the shape a shared pool
would need. Two-way.

### Fork 5: the std runtime reads one region

A `std` program reads its heap from the single region at `MEMORY_REGION_SLOT`, so it cannot grow past
its first grant.

- A. Keep one region for each program, sized at spawn as `program_table` sizes it today. A program
  that needs more fails with a sentence, and a later milestone adds growth.
- B. The runtime asks the service for a second region when its heap runs out. That needs a request
  endpoint in every `std` program and a new `std_runtime_contract` slot.
- C. The manifest declares a heap size, and the service sizes the region from it, within the
  session's ceiling.

Decided: A, provisional, maintainer, 2026-12-12.

Recommendation: A. B and C each add a published or contract item, and each can come later without
breaking A. Two-way for A; C changes `moho_abi::grant::Manifest`.

### Fork 6: what a shell hears at its ceiling

- A. A new `spawn_protocol` refusal for the ceiling, kept apart from an exhausted pool and from a
  pool with no run that fits. The shell's sentence names the ceiling, the pages left and the
  pages asked (`this session's memory ceiling has 120 pages left; mdr needs 384`).
- B. Reuse today's budget-exhausted refusal and sentence.
- C. Wait until enough memory frees, then grant.

Decided: A, provisional, maintainer, 2026-12-12.

Recommendation: A. A refusal that names its cause tells a person what to change, and C can hang a
script. The refusal names are provisional. Two-way: `spawn_protocol` stays unpublished.

### Fork 7: the published job-budget view

`moho_abi` 0.1.0-pre.2 publishes `grant::Manifest::job_budget` and `SHARE_SLOT`, documented as an
`ENUMERATE` view of "the region every job this shell runs is carved from". `free` and `slabtop` read
it. Under the broker the shell holds no such region, so the item's meaning changes. The ruling of
2026-12-09 allows that break before the first release ([§336 (nife grows with the
hardware)](../../decisions/0336-nife-grows-with-the-hardware.md#the-bounds)).

- A. Keep the item and hand out the session's arena (fork 3 A), narrowed to `ENUMERATE`. Only the
  documentation changes, from this shell's budget to this session's arena.
- B. Keep the slot and make it an endpoint that answers the ledger: ceiling and charged.
- C. Remove `job_budget` and `SHARE_SLOT` from `moho_abi` before the first release. `free` and
  `slabtop` read the ledger through `spawn_protocol`, which stays unpublished.

Ruled: C, 2026-12-12.

Recommendation: C. A published item whose meaning is about to move is the one-way risk here, and
adding a ledger view to `moho_abi` later is additive. A is acceptable if the architect rules that
arenas are permanent.

### Fork 8: how a session asks for more

- A. No raise at first. A session's ceiling stays fixed until it ends, and a refused line says so.
- B. A request in Genode's shape. The shell asks the service, and the service raises the ceiling
  from unassigned pool under an owner-set policy.
- C. The service raises a ceiling by itself, up to a per-session maximum.

Decided: A, provisional, maintainer, 2026-12-12.

Recommendation: A. B is the natural second step, once there is a policy to consult. C moves a
decision about one session's growth out of anybody's sight. Two-way.

### Fork 9: how `free` and `slabtop` reach the ledger

Fork 7 removes `Manifest::job_budget` and `SHARE_SLOT` before the first `moho_abi` release, so the
two programs must read the session's ceiling and charged pages another way.

- A. A read-only session ledger page, retyped from the session's arena and passed through
  `spawn_protocol`.
- B. A per-program flag in `program_table`, outside the manifest note.
- C. The shell answers for `free`.

Decided: A, provisional, maintainer, 2026-12-12. The page grants no right to call, so a reader can
do nothing with it but read the figures; B works only for built-in programs, and C adds a hop and
gives the shell authority over the number it reports.

The removal stays at step 7, after step 6's page, and nobody cuts a `moho_abi` tag until then.

### Fork 9a: which programs hold the session ledger page

Ruled: D, 2026-12-13. `Manifest` is `moho_abi`'s, and nothing published may carry the selector.
The ruling: the session ledger page is a read-only memory capability delivered through nife's
`spawn_protocol`, with no published `moho_abi` slot. A program holds it only if its spawner passes
it, and the shell passes it by a pass list (`free`, `slabtop`), never a drop list. The shell also
passes it to a packaged program that declares the page's interface in its `INTERFACES` note
([nifeos/nife#4873](https://github.com/nifeos/nife/pull/4873)). The page carries the session's
ceiling, charged pages and object counts.

## What "done" looks like

On QEMU, on every architecture, two sessions run at once. A line over one session's ceiling refuses
with its own sentence while the other session runs. `swish -c 'mdr README.md | wc'` prints its
count. A `^C` inside a child returns the parent's ledger to its value before the child started.

## Index row

The spawn service brokers each job's memory against a ceiling for each session, so one session's
runaway line cannot starve another's and a `swish -c` child runs a `std` program.
