---
status: NOT-STARTED
raised: 2026-11-01
promoted_from: the-base-programs-carry-their-manifests-in-notes
milestone_dependencies: 697, 976, 909
decision_dependencies: 208, 235
machine_requirements: none
specific_machine: none
needs_person: no
---
# 992. The base programs carry their manifests in notes, and the progenitor endows them from the note

Raised 2026-11-01 (UTC) by lane `milestone/909-item-3-composition-checks-the-approval`, from the
ruling on #2981. Every name below is provisional.

Ruled 2026-11-01 (UTC), option B on #2981: for a program the image's archive carries, the
composer's approval check and the first installed-programs table read the program's own manifest
note. The base programs carry their real manifests in notes, and the progenitor endows an archive
program from its note as it endows an installed one. The compiled table in `grant_plan` retires a
few programs at a time, as each program's note takes over. The base is to become ordinary packages,
so that milestone 976 (an OS update is a set of packages that lands through a slot) can update it
with packages. This milestone starts after milestone 697 (the trust root leaves the kernel binary)
lands its code, which waits on milestone 976's item 4.

Reuse: `capability_manifest_note`'s `carry!` and its one encoding, `program_asks` as the one
reading, `endowed_image` as the one endowment path, `approval_file::File::check` in
`cargo xtask base-image`. No new dependency.

## What the tree does today

A program the archive carries runs by name, and the progenitor endows it from
`grant_plan::Program::manifest`, compiled into the progenitor. An installed program runs by its
digest, and `endowed_image` endows it from the note in its own bytes. Of the programs
`packages/base-image.toml` lists, only `jig` carries a note, and that note asks for nothing; the
compiled table gives the image's `jig` the network, the installer endpoint and the catalog. So
milestone 909 (basalt composes the bootable image from its packages) item 3's approval check passes the base against any approval file (measured
2026-10-31 UTC on aarch64), and `packages/base-image.toml` names no approval file.

## The work

1. Each base program carries its manifest in a note, through `carry!`, taken from the row the
   compiled table holds today, so the note and the table agree while both exist.
2. The progenitor endows an archive program from its note, through the path an installed program
   takes. While a program has both a note and a table row, a gate holds the two equal.
3. The compiled rows retire a few programs at a time. Each step removes the rows whose notes the
   boot now reads, and the swish-check rows pass on all three architectures at every step.
4. `packages/base-image.toml` names the base image's approval file once a base program carries a
   note that asks. Under §339 (a vouched manifest within the spawner's holdings), milestone 990
   (the base image's first installed-programs table) writes no `grant` lines, and the approval
   file still bounds what a scripted install accepts.

## Done when

No base program takes its authority from a compiled table. The composer's check refuses a base
image whose approval file does not allow what the base programs' notes ask. The first table
carries no `grant` lines under §339.

## The rule: installed bytes may ask for the authorities only built-ins hold today

Under [§339](../decisions/0339-a-vouched-manifest-is-granted-within-the-spawners-holdings.md),
installed bytes may ask for the seven authorities that only built-in programs hold today, and the
spawner's holdings decide. The seven are `reboot`, `sync`, the installer, the catalog, the index
store, the activation directory and console input.

The progenitor's check of base rows at read time is item 3 of milestone 990 (the base image's first
installed-programs table), and that block holds its ruling.

## Index row

The base programs carry their manifests in notes and the progenitor endows them from the note, so
the base installs, updates and is checked the way every package is.
