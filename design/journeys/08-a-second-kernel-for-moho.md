---
status: PROPOSED
raised: 2026-12-01
---
# 8. A second kernel serves Moho, with its services in the kernel

*The number, the title and the slug are this lane's and provisional; calef names things. The
kernel has no name yet: §323 (the binary interface, and the names of the project's layers) names
a kernel when it exists, and door 1 below waits for that.*

§323 plans more than one kernel under one binary interface and names one, `nife`, the capability
microkernel. This journey is the way to the second: a capability kernel that serves Moho with its
services inside the kernel. Counts are at `nifeos/nife@f4778fe2e`. The
[prior-art appendix](08-a-second-kernel-for-moho/prior-art.md) holds how other systems did this.

## The destination

A person builds basalt's image twice, once on nife and once on the second kernel, from one
manifest. The same programs run on both, unrebuilt. On the second kernel the store, the drivers
and the network stack run in the kernel's address space at its privilege, and a program reaches
each through the same capability it holds on nife; only the address-space crossing is gone.

- Both kernels link one Moho object core: the capability dispatch, the object kinds and their
  methods, the capability table, address spaces and scheduling policy. They differ only in where a
  service runs and how a call reaches it.
- A Moho conformance suite passes on both kernels on aarch64, riscv64 and x86_64 under QEMU, and a
  coverage check fails any number in `moho_abi` that has no case.
- A program can tell which kernel runs it through `uname`, as milestone 1121 (the Moho rename)
  ruled on 2026-11-21 (UTC). Every other difference it can observe is on a written list (door 4).
- An x86_64 machine with boot slots can boot the second kernel in its other slot and fall back to
  nife by the slot's tries.
- A written comparison, nife against the second kernel with one variable changed, gives cycles
  per request, boot time, image size, lines of privileged code and what forces a reboot.

The [sharing appendix](08-a-second-kernel-for-moho/sharing.md) lists every shared piece and what
neither kernel may fork.

## Why a kernel of its own, and not milestone 1070 carried further

Both kernels run one object core, so the second kernel is not a second implementation of Moho's
semantics. It is nife's core with a different placement of services. The conformance suite
therefore tests the path between a caller and a service, and the binary interface's packaging, not
two readings of the specification. An independent implementation would test more and drift more
(door 2).

Milestone 1070 (the placement curve) measures one component at a time, behind a bench feature,
inside nife. It stops short of three things this journey needs a kernel for.

1. A different contract with the person who installs it. A service fault stops the machine, and a
   service update needs a reboot (door 3). That is a different product, and the boot log, `uname`
   and the image name have to say which one runs.
2. A second consumer of the object core and the architecture layer. A bench feature inside nife
   lets both assume one placement; a second kernel makes them stop.
3. Two kernels behind one `moho_abi` version gate, which is the claim §323 makes and nothing yet
   tests.

Until the gate below passes, the work stays inside nife (door 6), and nothing here costs a
repository or a name.

## Why the order is this one

The suite comes first because it pays on nife alone: today no check says that every number in
`moho_abi` has a test. Milestone 1070 comes next because its result decides whether anything past
it is worth building.

**The gate after step 2.** Milestone 1070's own rule, written before any number exists, sorts its
result into three.

- Flat on radon and on xenon: the journey stops. Its record is the null result, the suite and
  the census, and it retires.
- Crossing only: the cost is the crossing alone. Faster IPC in nife would answer it as well, so
  the architect chooses whether to go on, with the numbers in hand.
- Footprint: the steps after the gate proceed.

| step | milestone | decision | what this step needs |
|---|---|---|---|
| 1 | 1208 | | the Moho conformance suite and its coverage check run on nife, on three architectures under QEMU |
| 2 | 1070 | 10 | the placement curve on radon and xenon, whose verdict is the gate above |
| 3 | 1069 | | every component takes its window addresses from its startup page, so a kernel-side runtime can hand a service the same windows; most `unsafe` in services today constructs those windows |
| 4 | 1039 | | the kernel leaves nife; the object core and the architecture layer leave with it as crates, once a second consumer exists |
| 5 | 858 | 159 | something on a running machine writes the second boot slot; today nothing does |

Steps 3 and 4 wait on the gate in effect, though both stand on their own. The work after the gate
has no milestone yet, and each part becomes one when it starts.

- **A. The second kernel boots with every service still a process**, as a second kernel crate in
  nife's workspace (door 6). It proves the extraction and the build, not performance. Done when it
  boots basalt's image and passes the suite on three architectures under QEMU.
- **B. One service runs kernel-side, as a kernel thread.** The store over an in-memory disk, behind
  its endpoint, serve loop unchanged. Done when the suite still passes and milestone 1070's P0 and
  P1 rows, taken on radon from both kernels, agree within that milestone's spread.
- **C. The `unsafe` census** (door 5). Every `unsafe` in a service, sorted by what it does, before
  any driver moves.
- **D. Every service runs kernel-side**, by direct call where its handler stands apart from its
  serve loop. Done when no service in the image runs as a process, and the suite passes on three
  architectures. A kernel-side driver keeps its IOMMU domain where the machine has one: a test
  shows one refused a DMA outside its buffers on xenon and under QEMU. radon has no IOMMU
  (§86 (whether an NVMe driver can leave the kernel) says so), so nife trusts a DMA driver there today and the second kernel does too.
- **E. basalt builds both images** from one manifest, and its gate runs the same tests on each.
- **F. The trial.** On xenon, with step 5's upgrader, the second kernel goes into the other boot
  slot, boots, reads the same store, and falls back to nife when the slot's tries run out. Boot
  slots are x86_64 only (`notes/boot-slots.md`: a device-tree handoff has one initrd slot). During
  a trial the other slot holds the second kernel, not the previous nife, so the rollback that
  milestone 525 (a bad upgrade cannot brick the machine) keeps for a bad nife upgrade is gone
  until the trial ends.
- **G. The comparison.** Cycles per request on milestone 1070's workloads, on radon and xenon;
  milestone 1133 (filesystem operations through nife and through Linux)'s operations under QEMU,
  since that milestone leaves silicon out; boot time, image size, lines of privileged code with
  the `unsafe` among them counted apart, and what forces a reboot on each, which §159 (only a new kernel
  needs a reboot) asks to be published. Its text goes to the architect before it leaves the
  tree.

The journey also rests on milestones 1062 (the device control planes leave the kernel) and 1131
(ext4 becomes the launch store), which change which services exist and which store B and D move.

## Effort

A guess with nothing measured behind it. Step 1 is the size of a release review, 5 to 10
lane-days. Steps A and B together are about as much. Step D is the large one, 20 to 40 lane-days,
mostly splitting handlers from serve loops and whatever door 5 requires. Steps F and G need a
person at the bench for two or three sessions.

## Questions for the architect

**No door needs a ruling now.** Steps 1 to 5 stay inside nife and can be undone, and every door
below falls due at a later step, which each names. The question now is only whether this is the
destination and the order. The recommendations are the maintainer's provisional ones.

| door | due before | recommendation |
|---|---|---|
| 1. The kernel's name | the repository (door 6) | none yet. All six candidates in the [names appendix](08-a-second-kernel-for-moho/names.md) are rocks, which milestone 120 (the rename, and the project's organization) keeps for distributions; a kernel takes the core's tier, as `nife` does. The search restarts there |
| 2. One object core, or an independent implementation | step 4 | one shared core: fewer places to be wrong, at the price of testing the specification less |
| 3. A kernel-side service updates only with the kernel | step F | amend §159 item 2 and its amendment's item 2 for this kernel only: its kernel package carries its kernel-side services, and `jig` refuses a separate package for one and names the kernel package that carries it. Loadable kernel services stay out; adding them later is compatible, removing them is not |
| 4. What "equal" means | step A | equal return values, error codes and refusals for every case. Allowed to differ, each listed with the case that shows it: time, the point a resource runs out, `uname`'s system name, which services appear as processes, what restarts a service, and how a service updates |
| 5. Least authority between kernel-side services | step D | not ready; see below |
| 6. Where the second kernel lives | step A, then again after G | a second kernel crate in nife's workspace until the comparison says to go on; then a repository and the name together |
| 7. How a program learns which kernel runs it | step A | the C library compiles `nife` into `uname` today (`c_library/src/platform/nife.rs`), so an unrebuilt program would misreport. Add one read-only field, the kernel's system name, to a page the kernel already writes, under `moho_abi`'s version gate; no version string until a program needs one |
| 8. A `moho_abi` number lands in both kernels or neither | step A | the gate that bumps `moho_abi` in either kernel runs the coverage check against both, and refuses a bump the other kernel cannot serve |
| 9. The suite's home, and whether it defines Moho | step A | it lives in nife at step 1 and moves to `nifeos/moho_abi` beside the numbers when a second kernel uses it. It does not become the published definition of Moho until two kernels pass it |
| 10. `grant_plan` and `boot_ladder` | door 6's second half | 03b in milestone 1129 (the combine review of each crate's interface) returns both to nife unpublished. While the second kernel lives in nife's workspace it uses them by path, and 03b reopens only if it leaves |

**Door 5, the census so far.** Of the 101 files in `components/src/`, 63 contain `unsafe`, on 218
lines in all. `net_stack.rs` and `block_driver.rs` have none. In the drivers read so far
(`e1000e_transport.rs`, `designware_mobile_storage.rs`, `fs_file_caretaker.rs`), the `unsafe`
does two things: it builds a memory window at a fixed virtual address, and it writes the
`unsafe impl DirectMemoryAccessRegion` that milestone 1129's ruling of 2026-12-01 (UTC) keeps in
each driver, plus one volatile read. Both are about who owns a mapping, which on the second kernel
the kernel-side runtime could own. A rule that forbids `unsafe` outright leaves step D
unreachable, so no rule comes to the architect until step C has sorted every line.
