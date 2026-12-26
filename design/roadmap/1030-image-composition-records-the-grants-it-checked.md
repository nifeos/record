---
status: BUILT
raised: 2026-11-03
built: 2026-12-26
delivered_by: nifeos/nife#4863, nifeos/nife#5380
promoted_from: image-composition-records-the-grants-it-checked
milestone_dependencies: 990
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1030. Image composition records the grants it checked

Raised 2026-11-03 (UTC) by the security audit
[2026-11-03-from-the-package-to-the-grant.md](../audit-reports/2026-11-03-from-the-package-to-the-grant.md),
finding 3. Severity: low (availability only). Every name below is provisional.

Built 2026-12-26 (UTC). `xtask/src/base_image.rs`'s `first_generation_of` reads each carried
program's asks with `asks_of_carried` (`program_asks::checked_asked_grants_of`), the same reader
as `compose`'s approval check. It refuses an ask no approval file answered, naming the program.
Tests in `xtask/src/base_image/tests.rs` cover a foreign-machine program's unanswered ask and an
unreadable note. Under §339 (a vouched manifest within the spawner's holdings), the
installed-programs table carries no `grant` lines (nifeos/nife#4863), so the composition records
the base rows and no grants. `program_asks::asked_grants_of`'s doc says it reads only the build
host's machine.

Reuse: `program_asks::checked_asked_grants_of`, which already exists and is what the check uses.

## What the audit found

`xtask/src/base_image.rs` checked each carried program's asks with
`program_asks::checked_asked_grants_of`, which reads the note from an ELF of any machine. It then
wrote the first generation's grant lines with `program_asks::asked_grants`, which went through
`elf::Elf::parse`. That parser refuses an ELF whose machine is not its own build target's, and
`asked_grants` turns the refusal into no asks. Composing an image on a host of another
architecture than the image's therefore checks the asks and then records no grants for them.

This only narrows. A program that should hold the network or a resolver zone starts without it,
and nothing reports the difference. The audit did not run a cross-architecture composition to
confirm it; the reading is from the code.

## Follow-on

- **None.**

## Index row

Image composition reads each carried program's asks with the architecture-independent reader its
approval check uses, and the first installed-programs table carries no `grant` lines under §339 (a
vouched manifest within the spawner's holdings).
