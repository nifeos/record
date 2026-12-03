# Journey 8: the provisional rulings on doors 2, 4, 6 and 7

The appendix to [journey 8](../08-a-second-kernel-for-moho.md) for four of its doors. Each ruling is
the maintainer's, provisional and two-way: nothing installed or published depends on it. The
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

The waivers expected at the start are `uname`'s version text (door 7), which services appear as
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

## Door 7: a read-only page of its own

The ruling, 2026-12-02 (UTC): the kernel fills one read-only frame at boot, and the boot information
page names it to the first process. Each spawner holds the frame as a capability and passes it on. A
program finds it as a window on its startup page, so it needs no fixed address.

- A program holds the page only if its manifest declares it, in byte 55, the descriptor's last spare
  byte. A program that does not declare it gets `Moho`, the release, and a version text that names
  no kernel. `uname` never fails for want of the page. An unvouched program is endowed without the
  page, so it names no kernel either.
- The page holds one text of at most 64 bytes. Its first word is the kernel's name, for the programs
  that print the boot lines, and the rest is free text: the build and the Moho interface version the
  kernel serves. The system name
  and the release come from no page: one is `Moho`, and the other is the `moho_abi` version the
  program was built for, which the version gate already holds the kernel to.
- Byte 55 stays, so that a launcher can withhold the text. The kernel's name and exact build tell an
  attacker which faults to try. A program may still infer its kernel from what it can observe.
  Giving it to more programs later is compatible, and taking it away is not.
- The reader checks the magic, and uses the lookup that returns nothing for a missing window.

The names of the page, its crate and its field stay provisional. Reversing the ruling costs one pull
request. The door closes at the first install, or the first program outside the project that reads
the page. From then the window kind, the magic and the layout are fixed.
Milestone 1121 (the Moho rename) rules that the version text of `uname` names the kernel, and this
is how.

| option | why not |
|---|---|
| each spawner fills the page from a fact the kernel gave it | the delivery is the same, and every spawner becomes a writer |
| a kernel object whose one method answers | an object kind, a slot per program and a method number, for a constant. It gains only that a launcher cannot substitute an answer |
| a kernel thread on an endpoint | milestone 391 (kernel introspection over an endpoint, rather than one system call per fact) holds that fork for milestone 269 (`machine` at the prompt: ask what this computer is without rebooting it) |
| a system call that needs no capability | nothing can withhold it |
| words on the current-CPU page | the kernel maps it into every process with no capability, so nothing can withhold it |
| the spare words of the machine page's header | sixteen bytes cannot hold the text, and a reader of it also gets the load counters |
| a start word | eight bytes cannot hold the text, so it could carry only a page's address, and the startup page gives that already |
| a field on the environment page | it holds the user's settings, and its identity is frozen |
| the page in every process | each spawn pays a mapping and a slot for a text most programs never read, and a program would hold what it did not ask for |
| no page, and a version text that never names the kernel | a report from a program loses the kernel, and the two programs that print boot lines keep `nife` compiled in |
| a release the page carries | a program without the page needs the other answer anyway, so there would be two |
| leave `nife` compiled in | it misreports on the second kernel |

Prior art:

- OpenBSD's and NetBSD's `uname.c` and FreeBSD's `__xuname.c` ask the kernel by `sysctl`
  (`KERN_OSTYPE`, `KERN_OSRELEASE`, the version), so none compiles the name in.
- OpenBSD's `kern_pledge.c` allows those reads under every promise. FreeBSD marks the name readable
  in capability mode and lets `UNAME_s` in the environment override it, as a launcher here can pass
  a false page.
- The Hurd's `proc/host.c` takes the kernel's name as the first word of Mach's version text.
- Zircon gives its version to any program, and `zx_system_get_version_string` cannot fail, though
  Fuchsia's `uname` can, on the node name. FreeBSD's capability mode gives the system name and
  release and withholds the version, which is the cut here. Its `uname` then fails, unless `UNAME_v`
  is set; nife's does not.
