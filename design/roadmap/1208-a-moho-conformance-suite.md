---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: none
decision_dependencies: 323
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1208. A Moho conformance suite, and a check that every number has a case

*(The number, the title and the slug are provisional.)*

Raised 2026-12-01 (UTC) by lane `roadmap/1208-the-capability-monokernel`, as step 1 of journey 8 (a
second kernel serves Moho). It stands on its own: today nothing checks that every number in
`moho_abi` has a test. Counts are at `nifeos/nife@f4778fe2e`.

Reuse: nife's `system_tests` image, whose user-mode tests (131 files under
`system_tests/src/user/`) already exercise Moho from a program, and its QEMU runners on three
architectures. No new outside dependency.

## The problem

§323 (the binary interface, and the names of the project's layers) says every kernel under a
binary interface serves all of it. Moho has one kernel, so the tests that show it are nife's own,
mixed with tests of nife's internals. A system call number, object method or error code can land
in `moho_abi` with no test that calls it, and nothing notices.

## The work

1. Sort `system_tests/src/user/` into tests that need only Moho and tests that need a nife
   internal. The first kind form the suite: Moho programs that link `moho_abi` and the runtime and
   nothing of the kernel.
2. Give each case a stable identifier and one output line a host parser reads.
3. Write a host check that reads every system call number, object method and error code in
   `moho_abi`, and fails when one has no case. A refusal counts as its own case.
4. Run the suite and the check in nife's gate on aarch64, riscv64 and x86_64 under QEMU.

The suite lives in nife for now. Where it lives once a second repository uses it is door 9 of
journey 8.

## Done when

The suite runs from a basalt image on nife under QEMU on all three architectures. The coverage
check fails on a branch that adds a number to `moho_abi` with no case, and passes on main.

## Prior art

- NetBSD's automated test framework and OpenBSD's `regress` tree (from memory, not read): user-mode
  tests of the system call interface kept in the kernel's own tree. This suite starts the same way,
  in nife's tree.
- WASI's test suite (from memory, not read): one set of programs run against several runtimes,
  each runtime's result recorded. It differs in testing independent implementations; Moho has one
  object core.
- POSIX test suites such as the Open Group's VSX (from memory, not read): a suite that defines
  conformance for many kernels. The suite here does not claim that role until two kernels pass it.

## BUGS

- The split between Moho-only and nife-internal tests is a judgment made per file; the count of
  each is unknown until step 1.

## Index row

Nothing checks that every number in `moho_abi` has a test. This sorts nife's user-mode tests into a
Moho conformance suite and adds a host check that fails on any untested number.
