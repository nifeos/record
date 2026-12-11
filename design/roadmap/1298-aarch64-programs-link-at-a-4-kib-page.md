---
status: NOT-STARTED
raised: 2026-12-01
promoted_from: aarch64-programs-link-at-a-4-kib-page
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1298. aarch64 programs link at a 4 KiB page

Raised 2026-12-01 (UTC) by lane `maintainer/strip-shipped-symbols`, while measuring
nifeos/nife#4275 (shipped programs strip their symbol table).

Reuse: `lld`'s own `-z max-page-size` option and `script/build-is-reproducible`. No outside crate
applies, since the change is a linker argument.

Name: provisional. The lane mints no name.

## The cost

`lld`'s default maximum page size for aarch64 is 64 KiB, so it places an aarch64 program's first
loadable segment at file offset 0x10000. Everything between the program headers and that offset is
zeros. nife maps user memory in 4 KiB pages (`crates/page_tables/src/page_size.rs`), so nothing
needs the larger alignment.

In the stripped programs that `script/build-is-reproducible` built for nifeos/nife#4275
(`target/stripped/`), the 64 aarch64 programs total 8,973,216 bytes, and 4,177,216 of
them are that leading padding. The 64 riscv64 programs carry 241,640 bytes of it, and the 138 x86_64
programs carry 527,464. The kernel reserves the aarch64 initial ramdisk's RAM for the whole boot
(nifeos/record:notes/progenitor-and-loading.md), so the padding costs about 4 MB of RAM on every
aarch64 boot, more than the symbol tables #4275 removes.

It also sets the timetable staging bound: `crates/timetable/src/contract.rs` keeps 128 KiB because
an aarch64 fixture's first loadable segment sits at 64 KiB.

## The work

- Link aarch64 user programs with `-z max-page-size=4096` (in `crates/user_mode_runtime/link.ld`'s
  callers or the target's linker arguments), and check whether riscv64 and x86_64 want the same.
- Confirm the loader and spawn accept the new layout on all three architectures, and that
  `script/build-is-reproducible` still passes.
- Measure the aarch64 initial ramdisk and the packages before and after, and shrink the timetable
  staging bound to what the fixture then needs.
- Every package digest changes, so basalt takes a pin bump with `--update-digests` after it merges.

## Index row

aarch64 programs link at a 4 KiB page, so their images and mappings stop wasting 64 KiB of every segment.
