---
status: NOT-STARTED
raised: 2026-12-02
milestone_dependencies: none
decision_dependencies: 323
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1214. The second kernel boots with every service a process

Raised 2026-12-02 (UTC) by lane `roadmap/1208-the-capability-monokernel`, as step A of journey 8 (a
second kernel serves Moho, with its services in the kernel). Facts are at `nifeos/nife@0f35dc88e`.

Reuse: nife's `kernel` library, and `system_tests`, which already links it into a second bootable
image with a build script of its own. No new outside dependency.

## What it is

A second kernel crate in nife's workspace that links nife's kernel library, boots basalt's image and
runs every service as a process, as nife does. Nothing about placement changes. What it proves is
that the tree can build, choose and name a second kernel and hold it to one
set of tests, so that step B has a place to move the first service.

## What it waits on

No door. Doors 2, 4, 7 and the first half of 6 of journey 8 have the maintainer's provisional
rulings, which a pull request can undo, so the crate may start now. Door 7 (how a diagnostic learns
which kernel runs it) closes at the first install, or the first program outside the project that
reads its page; until then one pull request undoes it.
Milestone 1208 (a Moho conformance suite) is not among them: milestone 1215 (two kernels and other
operating systems over one set of workloads) runs that suite on both kernels. This block needs none
of milestones 1069 (a process reads its window addresses from a startup page), 1039 (the kernel
leaves nife) or 858 (lab machines update themselves).

## The work

1. Add the crate: a binary over `kernel`, with the linker script and boot assembly that
   `system_tests` already shows how to pass. Keep its feature selection in its own cargo
   invocation, as that crate does, so features do not merge into nife's build.
2. Give the kernel its name in one place. `kernel/src/console.rs` fixes `nife` in `HEADS`, inside
   the library, so a thin binary cannot change it. The name reaches the library by a cargo feature
   or a link-time symbol. `components/src/boot_self_test.rs` and `components/src/swish/entry.rs` are
   programs with `nife` compiled in, so unrebuilt they misreport; they read door 7's page instead.
   Make the host readers in `crates/serial_console/src/heads.rs`, which fix `nife`, accept either
   name. The second kernel carries a provisional name.
3. Build the page door 7 rules, which the
   [provisional rulings](../journeys/08-a-second-kernel-for-moho/provisional-rulings.md) describe,
   and have the C library's `uname` put its text in the version. The same change writes its Moho
   contract text.
4. Let the image builder pick a kernel. `kernel` is a literal package name in the image builder, the
   bench and boot checks under `xtask/src/`, and in `script/board-image`, `script/lint` and the boot
   file size check.
5. Run nife's boot checks on both kernels on aarch64, riscv64 and x86_64 under QEMU, and the suite
   on both once it lands.
6. Take the rows that `script/bench` takes on nife, on the second kernel, and set them beside
   each other. They should agree, since nothing moved; a difference is a build difference to explain.

## Done when

Basalt's image boots on the second kernel under QEMU on all three architectures, the
boot checks pass there, and the version text of `uname` names each kernel, in a vouched
program that declares the page and that neither image rebuilt.

## Prior art

The kernels that OpenBSD, NetBSD and FreeBSD build from one tree, and how each is chosen at boot, are
in [journey 8's provisional rulings](../journeys/08-a-second-kernel-for-moho/provisional-rulings.md).
A crate with its own feature set plays the configuration's part here.

## BUGS

- The kernel library exports little of itself, so step B may need more of it public. This block
  opens no interface beyond what the second link needs.
- It runs under QEMU only. The first boot on radon and xenon is in milestone 1215, which needs the
  boards.
- Whether the chooser's handoff in `uefi_loader` assumes anything of nife is unread.

## Index row

Two kernels serve one binary interface only once a second one exists. This builds the second from
nife's kernel library, changes no placement, and lets a diagnostic report which one runs it.
