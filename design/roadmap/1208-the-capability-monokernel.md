---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1069, 1070
decision_dependencies: 10, 19, 159, 323, unwritten
machine_requirements: riscv64 and x86_64 silicon; a core cycle counter a bench boot can read
specific_machine: none
needs_person: yes
---
# 1208. The capability monokernel: a second kernel for Moho

*(The number, the title and the slug are provisional. So is the kernel's name, which is the first
question for the architect below.)*

Raised 2026-12-01 (UTC) by lane `roadmap/1208-the-capability-monokernel`. §323 (the binary
interface, and the names of the project's layers) plans four kernels and names one, `nife`, the
capability microkernel. This block plans the second: a monolithic kernel that serves the same Moho
binary interface. Counts are at `nifeos/nife@f4778fe2e` and `nifeos/basalt` main of the same date.

Reuse: milestone 1070's placement curve, whose two kernel-side depths (a kernel thread with IPC
kept, and a direct call) are this kernel's mechanism at the scale of one service. Also nife's
`system_tests` image, the boot slots of milestones 525 and 554, basalt's `pins.toml` and its
full-system test, and every partsfoundry crate the kernel links today. No new outside dependency.

## The destination

At the end, these things exist and hold.

1. A second kernel, in its own repository in the `nifeos` organization, serves all of Moho. It
   has nife's system call numbers, object methods, error codes, right bits and version gate, as
   §323 requires of every kernel under one binary interface. A program built for Moho runs on
   either kernel without a rebuild and cannot tell which one runs it.
2. Its services (the store, the drivers, the network stack) run in the kernel's address space at
   the kernel's privilege, reached through the same endpoints and capabilities a program holds on
   nife. Capabilities still name every resource; what changes is that a call to a service no
   longer crosses an address space.
3. It links the same code nife does: `moho_abi`, the Moho object core (below), the partsfoundry
   crates and the very service crates nife runs as processes. Its repository holds a copy of
   none of them.
4. A Moho conformance suite, an ordinary Moho program set, passes on both kernels on aarch64,
   riscv64 and x86_64, and runs on every pin bump of either kernel, of `moho_abi` and of basalt.
5. basalt builds one image per kernel from one manifest and runs the same full-system test on
   each. Either image's boot slot can hold either kernel, and an installed machine can trial the
   monokernel in its other slot and fall back to nife by the slot's tries.
6. A written comparison, nife against the monokernel on the same silicon, the same image and the
   same pins, in cycles per request, boot time, image size and lines of privileged code. Its text
   and numbers go to the architect before they leave the tree.

## Why a monokernel exists beside nife

§10 (process model: capability-based, microkernel) puts the whole runtime cost of its design in
one place, servers in userspace. What it buys is fault isolation, least authority by construction
and a kernel small enough to hold in one's head. It also says nobody has measured the cost. A monokernel that keeps everything else fixed is the measurement, and it is useful on
its own.

What it buys, and the baseline for each:

| what it buys | measured against | how |
|---|---|---|
| Fewer crossings on the paths that cross most: a file read through the store and the block driver, a packet through the stack and the network driver | nife, same image, same pins, same silicon | cycles per request on milestone 1070's workloads and milestone 1133's filesystem operations, median of 21 per boot, five boots each |
| Proof that Moho is a binary interface and not one kernel's system call list | the conformance suite on nife alone | every number in `moho_abi` exercised on two implementations; a call that only nife can serve is a bug in one of them or in the specification |
| Proof that the library's components are kernel-agnostic, which is partsfoundry's claim | today, where every component has one host | the same service crate, at one commit, runs as a process on nife and kernel-side on the monokernel |
| A like-for-like answer to the microkernel question, which the field lacks | L4Linux against Linux (from memory, not read: within a few percent, SOSP 1997), which varied every component at once | the comparison of item 6 above, one variable changed |

What it costs, stated beside the gains rather than after them:

- Fault isolation. A driver bug that crashes one process on nife stops the machine here.
- Least authority between services. Kernel-side code can reach the whole kernel address space, as
  milestone 1070's census says. The monokernel keeps least authority between programs, which hold
  capabilities as before, and recovers part of it between services by language rules (below), not
  by hardware.
- Live update. A service linked into the monokernel updates only with the kernel, by a reboot;
  door 3 asks whether §159 accepts that.
- DMA confinement. A kernel-side driver keeps its IOMMU domain only if the kernel programs one for
  it. The destination keeps it: each device reaches only its own buffers on both kernels.

## What it shares with nife, and what it must not fork

The [sharing appendix](1208-the-capability-monokernel/sharing.md) lists each shared piece and how
the monokernel takes it. In short, both kernels link one `moho_abi`, one Moho object core, the 19
partsfoundry crates nife's kernel pins, the same service crates and the same architecture layer.
They boot the same chain and read the same store. Neither kernel forks any of these: a fork of an
object method, a service crate, the partition types or the store format breaks the claim this block
exists to test.

## How conformance to Moho is tested against both kernels

The suite is a set of Moho programs and nothing else. It links `moho_abi` and the runtime, not
either kernel, so it cannot reach past the binary interface to inspect a kernel's internals. The
boot starts it as the first program, and it prints one line per case in a form a host parser reads.

- A host check proves coverage. It reads every system call number, object method
  and error code in `moho_abi` and fails when one has no case, refusals included.
- nife's `system_tests` seeds it. Its user-mode tests (131 files under
  `system_tests/src/user/`) already exercise Moho from a program. A test that needs a kernel
  internal stays in nife's suite; one that needs only Moho moves.
- Equal means equal results: the same return values, the same error codes, the same refusals.
  Time, and the point at which a resource runs out, may differ, and the suite's own documentation
  lists each such difference with the case that shows it.
- It runs on every pin bump of `moho_abi`, of either kernel and of basalt, on all three
  architectures under QEMU, and on silicon wherever the full-system test already runs there.

## Which architectures it supports

aarch64, riscv64 and x86_64, from its first boot, as §19 (architectural parity is a tenet)
requires. The shared architecture layer makes that affordable: the monokernel adds architecture
code only where placing a service in the kernel needs it. Silicon measurements follow milestone 1070's order: radon (riscv64), then xenon
(x86_64), then argon (aarch64) once it boots.

## The repository it lives in

`nifeos/<name>`, beside nife's kernel and `moho_abi`, since the organization rulings place Moho
and its kernels in `nifeos`. The repository holds the kernel's assembly: its boot, the kernel-side runtime that
lets a service crate run as a kernel thread and then by direct call, and its own tests. It holds no
service and no object code. The Moho object core gets a repository of its own as well, since two
kernels share it, under the rule that a crate leaves when more than one repository uses it. The
architect approves each repository before anyone creates it, and neither exists before the rung
that needs it.

## The journey

Each rung leaves the tree better whether or not the next one follows, and the first two improve nife
by themselves.

### Rung 1. The Moho conformance suite passes on nife

Moving the Moho-only tests out of `system_tests` into the suite described above, and the coverage
check beside it.

Done when: the suite runs from a basalt image on nife under QEMU on all three architectures; the
coverage check fails on a branch that adds a number to `moho_abi` without a case, and passes on
main.

### Rung 2. The shared pieces leave nife's kernel

The architecture layer and the Moho object core move into crates, by the path-filtered extraction
milestone 1039 (the kernel leaves nife) uses, so their history moves with them. nife's kernel
becomes the assembly of those crates with its process-based service placement.

Done when: nife's kernel links the object core and the architecture crates at a pinned commit;
nothing in them names nife; every nife gate and the conformance suite pass on three architectures.

### Rung 3. The monokernel boots with every service still a process

The new repository assembles the same crates and starts the same image. With no service in the
kernel, it proves the extraction and the build, not performance.

Done when: the monokernel boots basalt's image and passes the conformance suite and basalt's
full-system test on three architectures under QEMU.

### Rung 4. The first service moves into the kernel, as a kernel thread

The store over an in-memory disk, the first experiment of milestone 1070, runs as a kernel thread
behind its endpoint, serve loop unchanged. Programs reach it by the same capability.

Done when: the conformance suite and the full-system test still pass; a run on radon takes
milestone 1070's P0 and P1 rows from the two kernels, and they agree with that milestone's own
numbers within its spread.

### Rung 5. Every service the image starts runs kernel-side, by direct call where it can

The drivers, the store over a real disk and the network stack follow. When a service's handler
stands apart from its serve loop, the caller's thread calls it directly; otherwise the service
stays a kernel thread until a lane splits it. Each driver keeps its IOMMU domain.

Done when: no service in basalt's image runs as a process on the monokernel; the conformance suite
and the full-system test pass on three architectures; a test shows a kernel-side driver refused a
DMA outside its buffers.

### Rung 6. basalt builds both, and a machine trials one against the other

basalt's manifest pins both kernels and builds one image for each; its gate runs the same tests on
both. On silicon, an installed machine writes the monokernel into its other boot slot under the
A/B rule, boots it, reads the same `MOHO_DATA` store, and falls back to nife when the slot's tries
run out.

Done when: both images pass basalt's gate on every pin bump; a bench session on radon shows a trial
boot of the monokernel that reads the store nife wrote, and a forced failure that returns to nife by
itself.

### Rung 7. The comparison is written

The figures are cycles per request for each workload of milestones 1070 and 1133, boot time to the
first prompt, image size and lines of privileged code, for both kernels on radon and xenon.
Privileged code means lines that run at kernel privilege, with the `unsafe` lines among them
counted apart.

Done when: the figures and their method are in the record, beside milestone 1070's result, and
their text has gone to the architect before any of it leaves the tree.

Effort, a guess with nothing measured behind it. Rungs 1 and 2 are each the size of a release
review, 5 to 10 lane-days, and rungs 3 and 4 together about as much. Rung 5 is the large one, 20 to
40 lane-days, mostly splitting handlers from serve loops. Rungs 6 and 7 need a person at the bench
for two or three sessions.

## Prior art

The [prior-art appendix](1208-the-capability-monokernel/prior-art.md) holds each system, how it
solved this, where this block differs and a concrete example: Mach's in-kernel servers and XNU,
Windows NT 4.0's `win32k.sys`, L4Linux, Zircon and Starnix, Genode, Tock against Hubris, Asterinas,
Theseus and Redox.

The pattern: moving servers into the kernel has paid, measurably, every time someone measured
it (Mach, NT), and it has cost isolation every time (NT's drivers, Tock's capsules). Nobody kept both
placements alive under one binary interface with one conformance suite, which is the part this
block adds.

## Questions for the architect

Each is one-way, or close to it, because others act on a repository, a published name, a measured
claim or a §159 exception once it exists. Two-way choices (the order of rungs, the
suite's layout, the kernel-side runtime) are the maintainer's and stay provisional.

### Door 1. The kernel's name

§323's ruling 6 gives each kernel a name of its own, chosen when it exists, with its availability
checked first. The name touches the repository, the image file name and the boot log, and no
program sees it. The existing names follow the Earth's layers: `nife` the nickel-iron core, Moho the
crust-mantle boundary, `basalt` a crustal rock.

Recommendation: **`batholith`**, provisional. A batholith is a single great mass of igneous rock,
and the word shares its root, Greek *lithos*, stone, with "monolith"; it says what the kernel is.
It is free on crates.io and as a `.org`, and no operating system uses it. The caveat: a batholith
lies in the crust, above the Moho, so the geology is a mixed metaphor. The runner-up, `peridotite`,
lies directly below the Moho but says nothing about the kernel's shape. The
[names appendix](1208-the-capability-monokernel/names.md) holds all six candidates and their
checks.

### Door 2. What the monokernel shares: one object core, or an independent implementation

Two kernels can link one implementation of Moho's objects, or each implement them. An independent
implementation tests the specification harder, as WASI's several runtimes do, but every behavior
then lives twice and can drift.

Recommendation: **A**, one object core, moved out of nife's kernel into a crate both kernels link;
the kernels differ only in where services run and how a call reaches them. Would it still win at
equal cost: yes, on fewer places to be wrong.

- A. One shared object core (recommended).
- B. An independent implementation, held to the conformance suite alone.

### Door 3. A kernel-side service updates only with the kernel

§159 updates every program but the root ones by package and restart. A service linked into the
monokernel is part of the kernel image and updates by a reboot, with the slot's rollback.

Recommendation: **A**, accept it as the monokernel's stated cost and record it as an exception in
§159, scoped to this kernel. It is the stricter choice: adding live-loaded kernel services later is
compatible, and taking them away after programs rely on them is not.

- A. Kernel-side services update with the kernel, by reboot (recommended).
- B. Loadable kernel services, replaced live, as Linux modules are.
- C. Keep services that change often as processes on the monokernel too.

### Door 4. What "equal" means for conformance

The two kernels will differ in timing, and may differ in where a resource runs out. Programs come
to depend on whatever the suite lets differ.

Recommendation: **A**, identical return values, error codes and refusals for every case; time and
resource exhaustion may differ, each difference listed with the case that shows it. The stricter
option; loosening it later breaks nothing.

- A. Equal results, time and exhaustion listed (recommended).
- B. Equal results for successful calls only; refusals may differ.

### Door 5. Least authority between kernel-side services

On nife, a service cannot express reaching what it was not handed, because hardware stops it. In
the kernel, only the compiler can.

Recommendation: **A**. A service crate linked into the monokernel must forbid `unsafe` and reach
devices and memory only through the capability objects the core hands it, as Tock's capsules and
Asterinas's services do. A crate that cannot meet that stays a process. The rule binds partsfoundry
crates that want to run kernel-side, which is why it is a door.

- A. Kernel-side services are safe Rust over the core's objects; others stay processes
  (recommended).
- B. Any service may move kernel-side, and services lose their isolation from each other.

### Door 6. The repositories

Creating a repository in a public organization is an outward step.

Recommendation: **A**, `nifeos/<name>` for the kernel and a separate `nifeos` repository for the
object core (name the architect's), created at rungs 3 and 2 respectively, each with the
architect's approval at that time.

- A. Two repositories in `nifeos`, created when their rung starts (recommended).
- B. The monokernel as a second kernel crate in nife's workspace, until milestone 1039 moves both.

## Done when

Every rung's done-when above holds, and the destination's six items are true.

## BUGS

- This lane built and ran nothing for this block. The counts above come from nife's main.
- Whether a kernel thread on radon or xenon switches the page-table root is milestone 1070's open
  question, and it decides what rung 4 saves.
- Which service crates already split their handler from their serve loop is not known beyond
  `redoxfs_server`; milestone 1132 removes that one, so rung 4 may start on the ext4 server
  instead.
- This block leaves §82 (ambient authority is the problem) as it stands: this is a capability kernel, and nothing
  here grants a program authority it was not handed.

## Index row

nife is the only kernel that serves Moho, so nobody has measured what its microkernel shape costs
or shown that Moho is more than nife's call list. This plans a capability monokernel that runs the
same services kernel-side, held to nife by one object core and a shared conformance suite, and
measured against it.
