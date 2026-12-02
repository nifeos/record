---
status: NOT-STARTED
raised: 2026-12-02
milestone_dependencies: 1208
decision_dependencies: 323, unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1214. The second kernel boots with every service a process

*(The number, the title and the slug are provisional.)*

Raised 2026-12-02 (UTC) by lane `roadmap/1208-the-capability-monokernel`, as step A of journey 8 (a
second kernel serves Moho, with its services in the kernel). Facts are at `nifeos/nife@0f35dc88e`.

Reuse: nife's `kernel` library, and `system_tests`, which already links it into a second bootable
image with a build script of its own. No new outside dependency.

## What it is

A second kernel crate in nife's workspace that links nife's kernel library, boots basalt's image and
runs every service as a process, as nife does. Nothing about placement changes. What it proves is
that a second kernel can be built, chosen, named and held to the suite, so that step B has a place
to move the first service.

## What it waits on

Milestone 1208 (a Moho conformance suite) supplies the pass mark. Four doors of journey 8 fall due
before it lands: 2 (one object core), 4 (what "equal" means), 6 (where the second kernel lives) and
7 (how a program learns which kernel runs it). It may start against their provisional
recommendations, all of which can be undone inside the workspace, except that the word door 7
appends to a page is a wire value and waits for its ruling. It needs none of milestones 1069 (a
process reads its window addresses from a startup page), 1039 (the kernel leaves nife) or 858 (the
lab machine updates itself).

## The work

1. Add the crate: a binary over `kernel`, with the linker script and boot assembly that
   `system_tests` already shows how to pass. Keep its feature selection in its own cargo
   invocation, as that crate does, so features do not merge into nife's build.
2. Give the kernel its name in one place. `crates/serial_console/src/heads.rs` fixes `nife` for the
   boot lines, `components/src/boot_self_test.rs` and `components/src/swish/entry.rs` repeat it, and
   `kernel/src/boot.rs` prints it. The second kernel carries a provisional name.
3. Add door 7's word, as ruled, and have the C library's `uname` read it.
4. Let the image builder pick a kernel. `kernel` is a literal package name in the image builder, the
   bench and boot checks under `xtask/src/`, and in `script/board-image`, `script/lint` and the boot
   file size check.
5. Run the suite on both kernels on aarch64, riscv64 and x86_64 under QEMU.
6. Take the rows that `script/bench` takes on nife, on the second kernel, and publish them beside
   each other. They should agree, since nothing moved; a difference is a build difference to explain.

## Done when

Basalt's image boots on the second kernel under QEMU on all three architectures, the suite passes on
both kernels there, and `uname` reports each kernel's own name to a program neither image rebuilt.

## Prior art

- NetBSD builds several kernels from one tree by a configuration file, with one set of user programs
  (from memory, not read). A crate with its own feature set plays the configuration's part.
- FreeBSD's `KERNCONF` names the kernel a build installs, and the boot loader picks one of several
  (from memory, not read).

## BUGS

- The kernel library exports little of itself, so step B may need more of it public. This block
  opens no interface beyond what the second link needs.
- Whether the chooser's handoff in `uefi_loader` assumes anything of nife is unread.

## Index row

Two kernels serve one binary interface only once a second one exists. This builds the second from
nife's kernel library, changes no placement, and holds both to the conformance suite.
