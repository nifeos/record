---
status: PARTIAL
promoted_from: a-generation-grows-past-one-page
raised: 2026-11-01
milestone_dependencies: 919
decision_dependencies: 208
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1009. A generation of the installed-programs table grows past one page

Raised 2026-11-01 (UTC) by lane `milestone/990-the-base-images-first-installed-programs-table`.
Every name below is provisional.

Reuse: the table's own grammar and readers. `crates/installed_programs` already parses a
generation of any length from a `&str`, so the work is the readers' buffers, not a second format.

## The failure

The progenitor and the shell read the live generation of the installed-programs table into one
4,096-byte page. `with_live_table` in `crates/system_initializer/src/image_request.rs` reads it
that way, and so do the installer's read of the old generation in
`crates/system_initializer/src/activation.rs` and the shell's `live_generation_listing` in
`components/src/swish/capabilities.rs`. The progenitor takes a larger generation for no table at
all, so it vouches for no image spawn, and the installer cannot read the generation it would
succeed. `jig` reads the file through std and holds no such limit.

An installed row with its default pointer takes about 170 bytes, so a page holds about two dozen
installed programs. A base row has no pointer and takes about 100.
`crates/installed_programs` records that limit in its `BUGS`. Milestone 990 (the base image's
first installed-programs table) measured the base image's generation 1 on aarch64 on 2026-11-01
(UTC), after the ruling that a base row carries no pointer: 58 rows, 5,691 bytes. The test image,
which adds the `fixtures` package's programs, holds 121 rows in 12,256 bytes. Neither fits a page.

## Ruled

Ruled 2026-11-01 (UTC) by the architect. Every reader of a generation takes as many pages as the
generation holds, up to a named constant bound of 64 KiB (16 pages). A reader refuses a generation
past the bound with a phrase that names the generation and the bound. It never truncates a
generation and never reads one as a shorter table. The readers are `with_live_table` in
`crates/system_initializer/src/image_request.rs`, the installer's read in
`crates/system_initializer/src/activation.rs`, and `live_generation_listing` in
`components/src/swish/capabilities.rs`.

Not taken: one 64 KiB buffer, and chunked streaming. The architect revisits streaming if a table nears
64 KiB, about 650 rows.

## The work

1. Every reader of a generation takes it in as many pages as it holds, up to the 64 KiB bound, which
   one named constant states, and refuses a generation past the bound by name and by the bound.
2. The installer writes within the same bound and refuses to write a generation past it.
3. A host test in `crates/installed_programs` runs at the composed base image's size (5,691 bytes
   for generation 1; the test image is 12,256 bytes), and the swish-check gate installs a package
   over one.

## Done when

A boot whose live generation holds the composed base image's rows vouches for an installed
program, and `jig install` writes the next generation over it, on all three architectures.

## Follow-on

- **Done.** Items 1 to 3 in nifeos/nife: `installed_programs::GENERATION_MAXIMUM_BYTES` (64 KiB)
  bounds every reader and the installer. The progenitor and the shell read a generation one page
  per `READ`, and each refuses one past the bound with a sentence that names it. Host tests read
  and install into generations of 5,691 and 12,256 bytes and refuse one past the bound. CI's
  base-image job boots the composed aarch64 test image, whose generation 1 is past a page, and
  `swish-check --composed` installs over it.
- **Outstanding.** Half of the done-when. `jig install` writes the next generation over the composed
  test image's generation 1 (135 rows, 13,840 bytes): nifeos/nife#5335 checks it, and it passed on
  all three architectures on 2026-12-25 (UTC). No check then runs the installed program on that
  volume, so none shows that a boot vouches for a program over a generation of that size.

## Index row

The installed-programs table holds as many programs as an image carries, not two dozen.
