# Journey 8: the provisional rulings on doors 2, 4 and 6

The appendix to [journey 8](../08-a-second-kernel-for-moho.md) for three of its doors. Each ruling is
the maintainer's, provisional and two-way: no published format, name or repository depends on it. The
architect may reverse any of them.

## Door 2: one object core

The ruling: both kernels link one Moho object core from nife's kernel library. A shared core makes
placement the only variable, so step G measures where a service runs and nothing else. The second
kernel is then a build of that library.

| option | why not |
|---|---|
| an independent implementation of Moho | it tests the written specification, which the shared core cannot. It also makes every measured difference a difference of two object cores, so no row says what placement costs. It stays possible later, and door 9 asks whether the suite defines Moho |
| extract the core as a crate now | it gives the same single variable, and a cleaner boundary. Where to cut is unknown until the second kernel has to build a piece differently, so a cut today fixes a boundary no second user has tried. The extraction can follow |

Prior art:

- `rumpkernel(7)` (NetBSD) runs unmodified kernel drivers in userspace, on hypervisors and on bare
  metal over `rumpuser(3)`: one source in several placements. Rump varies the host under one kernel's
  drivers; here two kernels share one core.
- The BSDs build several kernels from one source tree by configuration. `config(5)` (NetBSD) says one
  compilation can issue several kernel binaries, which there differ in root and dump devices or in
  debugging information. Here they differ in where services run.

## Door 4: equal by default

The ruling: for every case of the suite, the two kernels give equal output. Each difference is a
waiver on one case, and the check fails on an unwaived difference and on a waived one that has
gone. The equal set holds at least:

- the return value, the error code and the refusal;
- the fault kind, and what the supervisor reads when a program faults;
- the error code when a resource runs out. Only the count reached may differ;
- the kind and the rights of the capability that a program holds for a service.

The waivers expected at the start are `uname`'s system name (door 7), which services appear as
processes, what restarts a service, and how a service updates. Time is measured, not compared.

| option | why not |
|---|---|
| equal return values, error codes and refusals, with a list of allowed kinds of difference | it lets a whole kind differ, such as any point where a resource runs out, and says nothing of faults. A waiver names one case, so the list cannot grow unseen |
| what a portable program can rely on | a program that nobody has written yet cannot vote, so the set would follow today's programs. The stricter cut loosens later without breaking one |

Prior art:

- OpenBSD's `bsd.regress.mk(5)` passes a test on its exit status, and `REGRESS_EXPECTED_FAILURES`
  names the targets expected to fail. The waiver here is the same shape, one named case.
- NetBSD's `atf-test-case(4)` has `expected_failure`, `expected_exit` and `expected_signal` results,
  and reports `failed` once the expected condition stops holding. The check here does the same, and
  its signal result is the model for an equal fault kind.

## Door 6, first half: a crate in nife's workspace

The ruling: the second kernel is a crate in nife's workspace. Door 2 decides it, since a library
linked by path, whose internals both kernels reach, is one workspace. The second half, a repository
of its own, and the name stay the architect's.

| option | why not |
|---|---|
| a repository now, linking nife's kernel at a pinned commit | it needs the name now, which door 1 does not yet have, and a change to the shared core then lands twice, in two queues. Moving a crate out later is compatible |
| a feature of nife's own binary | one package would build two kernels, so no link line of its own shows that the library serves a second consumer, which is one reason for a kernel apart |

Prior art:

- OpenBSD's `boot(8)` for amd64 lists `/bsd`, `/bsd.sp`, `/bsd.mp` and `/bsd.rd`, and `boot` loads the
  one it is given.
- FreeBSD's `build(7)` takes one or more kernels in `KERNCONF`. It installs the first as
  `INSTKERNNAME` and each other as `INSTKERNNAME` with the configuration's name after a dot.
- `nextboot(8)` (FreeBSD) sets a kernel for one boot and returns to the previous configuration if it
  hangs, which is the shape of step F's trial.
