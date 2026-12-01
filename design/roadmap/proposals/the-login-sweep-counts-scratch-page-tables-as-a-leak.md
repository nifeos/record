---
status: PROPOSED
raised: 2026-12-01
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# The login sweep counts scratch page tables as a leak

Raised 2026-12-01 (UTC) by lane `maintainer/strip-shipped-symbols`, whose change (nifeos/nife#4275,
shipped programs drop their symbol table) turned the sweep red on riscv64.

Reuse: the mapping log's page-table records (`kernel/src/revoke.rs`, `TABLE`), which already say
which region paid for each table and at what address. No outside crate applies, since the census is
nife's own test.

Name: provisional. The lane mints no name.

## What fails

`login_gives_back_everything_when_any_retype_of_a_login_fails`
(`system_tests/src/user/nth_retype_tests.rs`, milestone 757 (a test kernel fails a process on its Nth retype)) takes a census of `login`'s regions
after one clean login and requires every failed login after it to leave that census unchanged. On
riscv64, in full-suite order, with #4275's stripped programs, it fails at retype 23: region slot 9
spent 3 pages where the census said 2. It fails the same way on every full run, passes when run alone,
and passes in full order with main's strip flags.

## Why

A kernel probe on that run showed the extra page is a page table for VA `0x10200000`, paid by slot 9.
That region is `login`'s `own_ut`, and the address is the second 2 MiB of `process_builder`'s
`SCRATCH_WINDOW`. `map_scratch`'s cursor advances through the window build by build, and a builder
pays one last-level table the first time the cursor reaches each 2 MiB (`SCRATCH_TABLE_PAGES`
documents it). That growth is by design and bounded at 32 pages. It is not a cleanup path keeping
anything. Where the crossing lands depends on how many scratch pages every earlier build used, so
any change to program sizes or to the tests before this one can move it into the sweep.

## The work

- Make the census exclude page tables `own_ut` pays for `SCRATCH_WINDOW` mappings, read from the
  mapping log's `TABLE` records under the test kernel. A leaked page frame or object still shows,
  and only the documented one-time growth drops out.
- Run the sweep in full order on all three architectures with #4275's programs.
- #4275 cannot pass `script/test` until this lands, so it lands first.
