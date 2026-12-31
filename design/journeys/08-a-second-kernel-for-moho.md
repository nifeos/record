---
status: PROPOSED
raised: 2026-12-01
---
# 8. A second kernel serves Moho, with its services in the kernel

The kernel has no name yet. §323 (the binary interface, and the names of the project's layers) names
a kernel when it exists, and door 1 below holds the question. §323 plans more than one kernel under one binary interface and names one, `nife`, the capability
microkernel. This journey is the way to the second: a capability kernel that serves Moho with its
services inside the kernel. It ends with the two kernels measured against each other and against
other operating systems. Counts are at `nifeos/nife@f4778fe2e`, and the facts under *Why the order
is this one* at `nifeos/nife@0f35dc88e`. The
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
- `uname` says `Moho` on both, and its version text names the kernel for people to read, as
  milestone 1121 (the Moho rename) requires. No program needs to know which kernel runs it.
  Every difference it can observe is on a written list that the suite checks (door 4).
- An x86_64 machine with boot slots can boot the second kernel in its other slot and fall back to
  nife by the slot's tries.
- A benchmark sets nife, the second kernel and other operating systems side by side, on the same
  machines, over a named set of workloads. It is published whatever it shows: a flat result, or one
  where the crossing is the whole difference, is a finding and never a reason to stop.
- Beside the cycles, the comparison of the two kernels gives boot time, image size, lines of
  privileged code and what forces a reboot.

The [benchmark appendix](08-a-second-kernel-for-moho/benchmark.md) holds the systems, the
workloads, what each needs to run fairly and the milestones that already cover each part.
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
   service update needs a reboot (door 3). That is a different product, and the boot log, the
   version text of `uname` and the image name have to say which one runs.
2. A second consumer of the object core and the architecture layer. A bench feature inside nife
   lets both assume one placement; a second kernel makes them stop.
3. Two kernels behind one `moho_abi` version gate, which is the claim §323 makes and nothing yet
   tests.

## Why the order is this one

The second kernel exists as soon as it can, with the least work done twice. It is a build of nife's
kernel library with a placement of its own, what a BSD calls a kernel configuration. nife's kernel is
already a library with a 12-line binary over it (`kernel/src/main.rs`), and `system_tests` links the
same library into a second bootable image. So a second kernel crate in the workspace is another link
line over that library, and step A needs no extraction first.

Three milestones look like they must come first and do not.

- Milestone 1069 (a process reads its window addresses from a startup page) matters once two
  components share an address space. `helpers/window_address_literals.py` counts 59 literal window
  addresses left in `components/src/`, outside which `ext4_server` compiles in its own. Step A
  moves no component, and step B needs only the store server's. Step D needs them all, and also
  code that can be linked or loaded away from the one image base, which milestone 1069 does not
  cover.
- Milestone 1039 (the kernel leaves nife) moves the kernel to a repository of its own, on its
  own order. Nothing here waits for it: the two kernels sit in one workspace and link one copy by
  path, and if it lands first, the second kernel crate moves with it.
- Milestone 858 (lab machines update themselves) writes a running machine's other boot slot. Only
  step F needs that.

Milestone 1208 (a Moho conformance suite) comes first because it pays on nife alone. It does not
hold step A: the second kernel boots and passes nife's existing boot checks without it, and the
suite joins when it lands. The two can be built at the same time. Milestone 1070 (the
placement curve) is the first measurement. It is not a gate: its rows tell step B what to expect,
and step B runs whatever they say. A flat row predicts that steps B and D change little; a
footprint row says which paths to move first.

| step | milestone | decision | what this step needs |
|---|---|---|---|
| 1 | 1208 | | the Moho conformance suite and its coverage check run on nife, on three architectures under QEMU |
| 2 | 1214 | 323 | step A: the second kernel boots with every service still a process |
| 3 | 1069 | | the store server's window addresses come from its startup page before step B, and every component's before step D |
| 4 | 1070 | 10 | the placement curve on radon and xenon, the first measurement, which predicts the rows of step B; its first experiment needs the store's part of step 3. It informs and is not a gate |
| 5 | 858 | 159 | something on a running machine writes the second boot slot, before step F; today nothing does. Milestone 858 also rests on decision 250 (an image names its distribution's package index) |
| 6 | 1215 | | step G, the benchmark: the suite passes on both kernels, then nife, the second kernel and the other operating systems, over the workloads in the appendix |
| 7 | 1039 | | the kernel and its architecture layer leave nife as crates, on its own order; if it lands first, the second kernel crate moves with it |

Steps B to F have no milestone yet, and each becomes one when it starts. Step B's is
written when step A lands. Milestone 1070's P1 is the same build step B needs, the store as a kernel
thread. Whichever starts first builds it, and the other reuses that library; step B takes the P0 and
P1 rows itself if they do not exist yet.

- **A. The second kernel boots with every service still a process**, as a second kernel crate in
  nife's workspace: milestone 1214 (the second kernel boots with every service a process). It
  proves the build, the image's choice of kernel and the suite, not performance.
- **B. One service runs kernel-side, as a kernel thread.** The store over an in-memory disk, behind
  its endpoint, serve loop unchanged. Done when the suite still passes and milestone 1070's P0 and
  P1 rows are taken on radon from both kernels, and any disagreement beyond that milestone's spread
  is explained. Two costs fall here beyond the move itself: nife's kernel has no global allocator
  and `ext4_server` needs one, and `ext4_server` is a workspace of its own in `nifeos/ext4` that cargo
  will not let a nife crate join, so the step has to settle both before it links the store.
- **C. The `unsafe` census** (door 5). Every `unsafe` in a service, sorted by what it does, before
  any driver moves.
- **D. Every service runs kernel-side**, by direct call where its handler stands apart from its
  serve loop. Done when no service in the image runs as a process, and the suite passes on three
  architectures. A kernel-side driver keeps its IOMMU domain where the machine has one: a test
  shows one refused a DMA outside its buffers on xenon and under QEMU. radon has no IOMMU
  (§86 (whether an NVMe driver can leave the kernel) says so), so nife refuses a DMA driver there unless the owner opts in, and the second kernel does too.
- **E. basalt builds both images** from one manifest, and its gate runs the same tests on each.
- **F. The trial.** On xenon, with step 5's upgrader, the second kernel goes into the other boot
  slot, boots, reads the same store, and falls back to nife when the slot's tries run out. Boot
  slots are x86_64 only (`notes/boot-slots.md`: a device-tree handoff has one initrd slot). During
  a trial the other slot holds the second kernel, not the previous nife, so the rollback that
  milestone 525 (a bad upgrade cannot brick the machine) keeps for a bad nife upgrade is gone
  until the trial ends.
- **G. The benchmark.** Milestone 1215 (two kernels and other operating systems over one set of
  workloads) collects the columns the benchmark appendix names. nife's columns and the other
  systems' need no second kernel, so they are taken as their own milestones land, and the second
  kernel's are added at A, at B and at D. Its text goes to the architect before it leaves the tree.

The journey also rests on milestones 1062 (the device control planes leave the kernel) and 1131
(ext4 becomes the launch store), which change which services exist and which store B and D move.

## Effort

A guess with nothing measured behind it. Step 1 is 10 to 20
lane-days, since most of its cases are rewritten as programs. Step A is 3 to 6, and step B 5 to 10. Step D is the large one, 20 to 40 lane-days,
mostly splitting handlers from serve loops and whatever door 5 requires. Steps F and G need a
person at the bench for several sessions.

## Questions for the architect

Doors 2, 4, 7 and the first half of 6 carry the maintainer's provisional rulings, two-way and recorded
in [their appendix](08-a-second-kernel-for-moho/provisional-rulings.md) with the options each one
turned down. The architect rules every other door, and each names its step.

| door | due before | state |
|---|---|---|
| 1. The kernel's name | the first published image of the second kernel, and at the latest before step G publishes: §323 ruling 6 wants a name before a kernel's first publication. Step A's name is provisional and in no published artifact | no recommendation yet. All six candidates in the [names appendix](08-a-second-kernel-for-moho/names.md) are rocks, which milestone 120 (the rename, and the project's organization) keeps for distributions; a kernel takes the core's tier, as `nife` does. The search restarts there |
| 2. One object core, or an independent implementation | step A, which links nife's kernel library | provisional ruling: one shared core, because then placement is the only variable |
| 3. A kernel-side service updates only with the kernel | step F | recommended: amend §159 (only a new kernel needs a reboot) item 2 and its amendment's item 2 for this kernel only: its kernel package carries its kernel-side services, and `jig` refuses a separate package for one and names the kernel package that carries it. Loadable kernel services stay out; adding them later is compatible, removing them is not |
| 4. What "equal" means | step A | provisional ruling: output is equal by default, and each difference is a waiver on one case that the suite checks. The [provisional rulings](08-a-second-kernel-for-moho/provisional-rulings.md) list the equal set |
| 5. Least authority between kernel-side services | step D | not ready; see below |
| 6. Where the second kernel lives | step A, then again before G publishes | provisional ruling on the first half: a second kernel crate in nife's workspace, which follows from door 2. The second half, a repository of its own, and the name are the architect's |
| 7. How a diagnostic learns which kernel runs it | step A | provisional ruling: a read-only page that the kernel fills with one text, held as a capability and found as a startup-page window. A manifest field declares it. In a program that does not, `uname` still answers, and its version text names no kernel. The door closes at the first install, or the first program outside the project that reads the page. Milestone 391 (kernel introspection over an endpoint, rather than one system call per fact) keeps its fork: §149 (may the kernel answer on an endpoint) refused to settle it on a narrow case. This page leaves it open, as §225 (`free` sees the machine and your share) did |
| 8. A `moho_abi` number lands in both kernels or neither | door 6's second half | recommended: while both kernels link one core in one workspace, one gate runs the suite and the coverage check on both, so a number cannot land in one alone. A repository of its own needs the rule: the gate that bumps `moho_abi` in either kernel runs the check against both, and refuses a bump the other cannot serve |
| 9. The suite's home, and whether it defines Moho | door 6's second half | recommended: it lives in nife while both kernels do, and moves to `nifeos/moho_abi` beside the numbers when a second repository uses it. It does not become the published definition of Moho until two kernels pass it |
| 10. `grant_plan` and `boot_ladder` | door 6's second half | no ruling yet on a repository of its own: ruling 03b in milestone 1129 (the combine review of each crate's interface) keeps both in nife unpublished, and they are nife crates today. The second kernel uses them by path from nife's workspace. Such a repository would need 03b reopened |

**Door 5, the census so far.** Of the 101 files in `components/src/`, 63 contain `unsafe`, on 218
lines in all. `net_stack.rs` and `block_driver.rs` have none. In the drivers read so far
(`e1000e_transport.rs`, `designware_mobile_storage.rs`, `fs_file_caretaker.rs`), the `unsafe`
does two things: it builds a memory window at a fixed virtual address, and it writes the
`unsafe impl DirectMemoryAccessRegion` that milestone 1129 keeps in
each driver, plus one volatile read. Both are about who owns a mapping, which on the second kernel
the kernel-side runtime could own. A rule that forbids `unsafe` outright leaves step D
unreachable, so no rule comes to the architect until step C has sorted every line.
