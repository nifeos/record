---
status: PARTIAL
raised: 2026-09-26
milestone_dependencies: none
decision_dependencies: 235
machine_requirements: none
specific_machine: none
needs_person: no
---
# 607. nife is built and updated from packages, and its source divides by purpose

The number is provisional: the integrator mints it at merge. The request for it came on 2026-09-26
(UTC). A design lane (`milestone/607-packages-and-divisions`) wrote the forks and built nothing.

Four records touch the question and none joins the others, as
[the packages and divisions note](../../notes/packages-and-divisions.md#the-question) lists. This
block asks how a package becomes part of the OS, and where the repository's seams are.

## What the design lane found

The forks are in [§235 (the OS is built and updated from packages)](../decisions/0235-packages-build-the-os-and-the-tree-divides-by-release.md)
(provisional number), DECIDED 2026-09-27. The measurements and the prior art are in
[notes/packages-and-divisions.md](../../notes/packages-and-divisions.md). Three findings shape it:

- The kernel's compiled-in trust root pins every base program, so the kernel relinks whenever
  userspace changes. It cannot release on its own while that holds.
- The kernel crate is also the integrator and the system test suite: `kernel/src/user/` is 28,441
  of its 89,885 lines, and it links nine service crates and three fixture crates.
- Contracts still change with their consumers: 76% of contract commits in 60 days touched another
  division. That churn holds no move: §151 (the goal of the repository split is independent
  release) orders the split bottom-up, and a contract crate leaves carrying a version that each
  consumer checks.

## The rulings

Ruled on every fork on 2026-09-27 (UTC), relayed by the maintainer on pull request #1389.
§235 records them.

- The trust root is T4 with T2: the loader hands over the progenitor digest and the digest of the archive's `program_measurements` table (ruled 2026-11-01 UTC), the
  kernel checks the progenitor, and the progenitor checks the base set.
- Packages are the update unit, and each slot holds a full copy (U4), ruled 2026-09-27. The shared
  store (U2) is refused (ruled 2026-09-27): its disk saving is not worth the risk of a brick.
- Item 2 below is milestone 609 (the system tests leave the kernel crate), BUILT.
- The SDK is S2 now, one archive per release with C headers and the prebuilt runtime library, and
  S3 (an upstream Rust target) once `milestone/610-interface-stability` shows the interfaces stable.
  S1 is not planned.
- §235 says which note carries the ABI revision.
- The repositories: R1 for what has not left, with package boundaries drawn in-tree and enforced
  by lint. The end state is everything leaving this repository, bottom-up, for repositories with
  one purpose each: the kernel, the programs, the tooling and the crates. `nifeos/nife` keeps only
  the history (§151 (the goal of the repository split is independent release)). A package is the
  unit of install and a repository the unit of source, so one package may draw its source from
  several repositories. Each package's definition carries a required `home` with no default, and
  milestone 611 (every program and crate belongs to a package, and every package has a home) draws
  the boundaries.
- Composition follows the Linux distributions: a package is what releases together and may hold
  several programs, while authority stays per program. Base services with no Linux counterpart
  still need nife's own grouping, which is a follow-on.

## What is built

Items 1, 2, 3 and 7 below. Item 1 is milestone 909 (basalt composes the bootable image from its
packages), and item 2 is milestone 609 (the system tests leave the kernel crate). Item 3
is `supervision_contract` and `hot_swap_contract`, and item 7 is milestone 611 (every program and
crate belongs to a package, and every package has a home). Items 4, 5 and 6 are open.

## What is left

The items, in the recommended order. §235 has the reasoning.

1. The image is assembled from base packages by digest (host side; waits on nothing).
   Since 2026-10-12 (UTC) this is milestone 909 (basalt composes the bootable image from its
   packages), BUILT. It is the ruling set that basalt composes it, under §297 (software reaches a
   nife system as a package `jig` installs from basalt's index, the kernel included).
2. The kernel crate stops carrying the userspace bring-up and the system tests: milestone 609
   (the system tests leave the kernel crate), BUILT.
3. A contract never links the runtime: `supervision_contract` and `hot_swap_contract` (landed
   2026-10-29 UTC; the runtime halves are `crates/process_builder` and `crates/hot_swap_server`).
4. A third party builds `greeting` with no clone of this repository (S2 and the ABI revision's note field ruled; waits on nothing).
   Milestone 1306 (a third party builds a program from the SDK archive, with no clone of nife),
   NOT-STARTED, carries it.
5. An OS update is a set of packages that lands through a slot (U4 ruled): milestone 976 (an OS
   update is a set of packages that lands through a slot), PARTIAL. Parts 1, 2, 3 and 6 have
   landed (nifeos/nife #2947, #3011, #3012 and #3020). Part 4 landed: 4a in #3013, 4b in #3014,
   and 4c in nifeos/nife#5556. The version 2 member header in `crates/boot_slot` is the ruled 252
   bytes with the progenitor and base digests; `uefi_loader/src/chooser.rs` reads versions 1 and
   2, and `xtask` writes version 2 slots from the composed image. Part 7: its
   host-callable check in `crates/approval_file` landed in #3021, and nothing calls it yet. Part 5
   remains: the device updater, which calls part 7's check and, for disks already installed, waits
   on milestone 1006 (what an OS update writes into a slot), NOT-STARTED. Item 1, the composition
   the update draws from, is milestone 909, BUILT.
6. The loader hands over two digests and the progenitor checks the base set (ruled): milestones
   695 (the kernel trusts two digests handed to it by the loader) and 697 (the trust root leaves
   the kernel binary), both PARTIAL. Its first consumer is item 5's updater, milestone 976 part 4.
   The ruling of 2026-11-01 (UTC) lifted the wait on the measured kernel download cost and
   directed the lanes for 695 and 697 to start; the measurement is still owed. Both questions in
   `design/roadmap/0999-how-the-loader-hands-the-kernel-two-digests.md` have their answer,
   option A (ruled 2026-11-01 UTC): the loader hands the kernel the two words `nife.progenitor=`
   and `nife.base=`, the composer records the digests where it writes the archive, and every
   loader copies them.
   Ruled 2026-11-01 (UTC) by the architect: this item also holds the anchor for installed rows in
   the installed-programs table (milestone 990 (the base image's first installed-programs table)).
   Under §339 (a vouched manifest within the spawner's holdings), the table carries no `grant`
   lines. Candidates are a MAC the progenitor makes with a key the volume cannot supply, and a
   digest of the live generation in a measured or sealed place. Milestone 917 (basalt's packages
   build reproducibly) holds it with this item.
7. Package boundaries drawn in-tree and checked by lint, each with a required `home` (built by
   milestone 611 (every program and crate belongs to a package)).

## BUGS

- Division names are this lane's and provisional; calef names them. Package names are his too.
- Open follow-ons, none of them a fork: the grouping of base services with no Linux counterpart,
  package names, and the format of a package's in-tree definition.
- The image size quoted in §235 is a stale local build, and item 1's lane should measure a fresh one.

## Follow-on

- **Outstanding.** Item 4, a third party builds `greeting` with no clone of this repository:
  milestone 1306 (a third party builds a program from the SDK archive, with no clone of nife),
  NOT-STARTED, carries it. Item 6, the loader's two digests and the progenitor's check of the base
  set, stays in milestones 695 and 697, both PARTIAL. Item 5 stays in milestone 976, PARTIAL; item 1
  is milestone 909, BUILT. Checked by reading those blocks' statuses and milestone 1306's.
- **Recorded.** Division names, package names and the grouping of base services with no Linux
  counterpart stay open, as the BUGS section states.

## Index row

how a package becomes part of the OS, and how its source divides into repositories
