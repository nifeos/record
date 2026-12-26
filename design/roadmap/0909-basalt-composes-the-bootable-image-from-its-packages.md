---
status: PARTIAL
raised: 2026-10-12
milestone_dependencies: 755, 607, 611, 810, 911, 919, 990
decision_dependencies: 297, 235, 241, 250
machine_requirements: none
specific_machine: none
needs_person: no
---
# 909. basalt composes the bootable image from its packages

*(Minted 2026-10-12 (UTC) by lane `maintainer/foreign-programs-via-jig`, under §297 (software
reaches a nife system as a package `jig` installs from basalt's index, the kernel included). The
number is provisional until the merge queue lands it; the title and slug are drafts.)*

Ruled 2026-10-12 (UTC): basalt composes the image from its packages. The programs a
system needs before `jig` runs reach it this way. They are the kernel, the progenitor, the shell,
`jig` and the network stack.

## Where it stands

Partial, and the pair of verbs is the part that ships.

nife composes an image from packages. `packages/base-image.toml` (provisional; minted
2026-10-28 UTC) names the programs an image carries and one version for the base, because a
package releases together and an image carries what it boots. It lists the `drivers` package's
programs because the kernel's filesystem service panics without `block_driver`: an image that left
the drivers out boots to the progenitor and stops there. `cargo xtask package --package <name>
--arch <arch> [--version <v>]` packs one package from its milestone 611 (every program and crate
belongs to a package) definition, and `cargo xtask base-packages <arch> [--test]` builds the base
set. `--test` also packs every package the tree's own archive draws on beyond the release set
(today `fixtures`, which holds `std_exerciser`, and `demos`), because the boot self-test and
the shell's check run them and no release image carries them. It packs one package per test recipe
as well. The shell's check installs most of them, from its disk or its package source. Two are
never installed: `run-by-path` and `run-by-path-std` (provisional) carry the programs it runs by
path.

`cargo xtask base-image <arch> [--from <dir>] [--catalog <path>] [--out <dir>] [--test] [--boot]`
composes the image. It takes every program's `bin/<program>` member out of the archive of the
package that owns it, and refuses a program the catalog does not vouch for or whose bytes disagree
with it. It writes `CATALOG` and the measurement table with the archive build's own writer, then
builds the kernel against that manifest, because a kernel built before its archive refuses to enter
the progenitor. An aarch64 image composed this way boots to the `swish` prompt with the boot
self-test green. In nife's merge queue, `script/ci-build`'s `base-image` row composes an aarch64
one from the tree's packages through `--from`, boots it, and runs `swish-check --composed` and
`region-check --composed` on it.

`--test` adds every program the tree's own archive declares, which no release image carries: the
kernel's boot self-test runs `kernel_test_subject` and `memory_region_depleter`, and the shell's
check runs the rest. A `--test` image's catalog also lists each test recipe's package once.
`--from <dir> --test` builds no program and no package; it still builds the kernel, and on x86_64
the UEFI loader (see `BUGS`). It takes each recipe's package from `<dir>`, checks it against the
catalog it reads, and copies the packages it vouched for beside the image. Every composed
catalog, release or test, must fit the 4096-byte page `jig` receives.

`script/swish-check --arch <arch> --composed` (provisional) types the shell's check at the image
`base-image` last wrote to `target/base-image-<arch>/`, and builds no image of its own. It seeds
the disk from the recipe packages beside the image and takes `jig` from the image's archive. `rg`
comes from basalt's own `ripgrep` package. The files `rg` searches are the checkout's `crates/`
sources, as `git ls-files` names them. It refuses a probe flag by name, since a probe is a feature
built into the kernel or a program and a package carries none. It also refuses an image with no
recipe packages beside it, which is any composition without `--test`, and an image whose boot file
is older than its archive, which is what a compose that failed partway leaves.
`script/region-check --arch <arch> --composed` (provisional) measures each native program the
program table names out of that archive, and refuses an archive that lacks one.

basalt builds the same set through its own entry point. `recipes/base.toml` (provisional) names no
program: it points at the pinned checkout's image definition, so membership stays nife's.
`helpers/packages.py base <nife> <repository> [--triples <t>] [--test]` stages the pin, runs that
commit's `cargo xtask base-packages` per architecture, copies the packages into the repository
layout `jig` reads, and writes each package's source archive. `base --test` lays the release
packages in `rolling` and in a `test` channel beside it. Every package that owns no program of the
pin's release image goes to `test` only: `fixtures`, `demos` and each test recipe's package. An
index names them all. `publish` never serves that channel, so a test archive cannot reach a
published index while the composer still reads it. Without `--test` such a package fails the build.

Reused rather than written twice: milestone 611's package definitions and `helpers/packages.py
--check` as the format's reader, `cargo xtask package`'s one producer (`build`, `write_out`), the
archive build's `write_archive_with` and measurement table, `boot_check::boot_image` for the boot,
and basalt's existing repository, source-archive and publish path.

## Where it starts

- Milestone 755 (basalt v0 pins nife and runs its gate) is built. basalt pins a nife commit and runs
  that commit's own image build and tests. nife's tree builds the image it tests, from binaries
  nife compiled.
- Milestone 607 (nife is built and updated from packages, and its source divides by
  purpose) planned this step as its item 1: basalt assembles the image from base packages
  by digest, on the host. 607 did not say who assembles it. §297 says basalt does.
- Milestone 611 (every program and crate belongs to a package, and every package has a home) draws
  the package boundaries this build reads.
- Milestone 810 (`ripgrep` is packaged in basalt and installed with `jig`) builds basalt's first
  package. This milestone extends that build to the base.
- Milestone 911 (scripted installs grant only what the owner's approval file allows) gives the
  composition the check it runs with nobody at a prompt. The composition tests each package's asks
  against the image's approval file, and writes the same `answered` line an interactive install
  writes. 911's block names this dependency and leaves the edge here.
- Milestone 919 (a package carries several programs, and `jig` installs, finds and removes each
  one) lets a base package such as `core-tools`, with five programs, install at all.

## The work

1. basalt builds every base package from the pinned nife commit: the kernel, the progenitor, the
   shell, `jig` and the network stack. The rest of the base is what §241 (a threadbare base: the
   boot slot holds the kernel and what boots and repairs, and every other program is a package)
   names. nife builds it as `cargo xtask base-packages`, and basalt as `helpers/packages.py base`,
   which drives the pin's own builder. The `composed` job of basalt's `packages.yml` runs it, on
   every pull request, the pin bump's included.
2. basalt composes each architecture's image from those packages, by digest, as 607's item 1
   describes. The image names basalt's index (§250 (an image names its distribution's package
   index, at `basalt.nifeos.org`, and a package's bytes may live anywhere)). `cargo xtask
   base-image` builds it: it checks each archive's digest against the catalog, and the image
   carries that catalog plus `SOURCES_ENTRY` for the index it names.
3. Each package in the image passes 911's host-side check against the image's approval file, and
   the image's first installed-programs table holds the base rows (milestone 990 (the base image's
   first installed-programs table)). Under §339 (a vouched manifest within the spawner's
   holdings), it carries no `grant` lines. A package whose manifest asks for more than the file
   allows fails the build, naming the extra grant.
   - **The composer runs the check.** When the image's definition names an approval file,
     `compose` reads each carried program's asks with `program_asks`, the reading the progenitor's
     install uses. It tests them against the package's entry with `approval_file::File::check`, and
     refuses the composition naming every extra grant of the package.
   - The composer reads a note from an ELF of any machine, and refuses a note it cannot read (the
     architect ruled so on 2026-11-01 UTC). `compose` finds each program's note through the program
     headers alone (`program_asks::checked_asked_grants_of`), which check no machine, so an image
     for another machine than the host's gets the same check. A program that is not an ELF, or whose
     note or manifest does not parse, refuses the composition and the refusal names it. A program
     with no note at all still asks for nothing. The parser's machine check stays on the paths that
     run code.
   - **The base image names no approval file** until a base program carries a note that asks. The
     check reads manifest notes, and the base's programs take their grants from the progenitor's
     compiled table (see `BUGS`). Ruled 2026-11-01 (UTC) on #2981: the check and the first table
     read the base programs' own notes, which a later milestone gives them (milestone 992 (the base
     programs carry their manifests in notes)).
   - **The table is milestone 990's** (the base image's first installed-programs table). The first
     table lives as files under `activation/` on the ext4 launch volume, with no separate seed image
     (ruled 2026-10-30 UTC on #2894). What the first generation holds, and what measured boot needs
     from it, are in
     [notes/the-first-installed-programs-table.md](../../notes/the-first-installed-programs-table.md).
4. basalt's gate boots the composed image rather than the one nife's tree built. A job of its own
   runs `helpers/packages.py base --test`. It then runs `cargo xtask base-image <arch> --from
   <repository> --catalog <index> --test --boot` once per architecture, beside the `jig install`
   legs. It boots an image composed from the base packages the pin's builder packed, and that image
   reaches the prompt; the kernel still comes from the `kernel` package's crates, the gap the
   block's `BUGS` entry records. The same job then runs `script/swish-check --arch <arch>
   --composed` on that image, so the shell's check rows run against it. Both composed rows are
   check names basalt's ruleset requires, so a composed image that stops booting or fails a row
   holds a merge.
5. nife's own image build stays for nife's tests, composed from the same package definitions, so
   nife tests a change before basalt pins it. `cargo xtask image` still packs the tree's image
   for every existing check, and `cargo xtask base-image` composes the same membership from
   packages, booted by `script/ci-build`'s `base-image` row in nife's merge queue.

## Done when

Under QEMU on aarch64, riscv64 and x86_64, basalt's gate boots an image it composed from its own
packages and reaches the swish prompt. `script/swish-check`'s rows pass on that image. No binary in
the image came from nife's tree build rather than from a package basalt built.

Reuse: 607's design for assembly by digest, 755's gate and 810's package build, extended rather
than replaced.

## Follow-on

- **Done.** Item 3's table half, under milestone 990 (the base image's first installed-programs
  table): a composed image keeps its first generation on its ext4 launch volume, and `swish-check
  --composed` installs over it there (nifeos/nife#5335).
- **Done.** `nifeos/basalt#50` carried item 4, the composed boot, into basalt's `packages.yml`.
- **Done.** `script/swish-check --composed` landed in nife as
  nifeos/nife@a8c9649fa0729baeb70e8bb3eda47a612fd6590a (nifeos/nife#4342), and basalt's composed
  job runs it from nifeos/basalt@c0a31c1e4a04dbe10f749970651f430cf1b55ba6 (nifeos/basalt#173), on
  aarch64, riscv64 and x86_64.
- **Outstanding.** The kernel package is this block's next step, and no work on it has begun. It
  finishes item 1 of the work. Milestone 908 (the kernel is a package: `jig` installs it, the next
  boot runs it, and a failed boot rolls back) consumes it in its item 1. Milestone 976 (an OS update
  is a set of packages that lands through a slot) consumes it in its part 4. The kernel, and on
  x86_64 the UEFI loader, are the last binaries in a composed image that do not come from a
  package. `base-image` builds the kernel from the `kernel` package's crates after it composes the
  archive. The kernel build reads the archive's measurement manifest and compiles the progenitor's
  digest and the measurement table's digest into its trust root. In the step's end state,
  `base-image --from <dir>` builds no kernel, and on x86_64 no loader. It takes them from that
  architecture's `kernel` package in `<dir>` and checks the package's digest against the catalog
  handed with `--catalog`. Then it writes `kernel`, and on x86_64 the boot file, from that
  package's members. The journey to it:
  1. The `kernel` package carries the kernel. Its definition names the built kernel as a member.
     While the kernel holds the trust root, three things bind the package:
     - Its build follows the archive's composition and reads that archive's measurement table, so
       a base change rebuilds it. This is the interim package of 976 part 4.
     - A release image and a `--test` image have different tables, so each image that the gate or
       a release boots needs a kernel package of its own.
     - The image's own catalog cannot list it: the kernel holds the table's digest, and the table
       holds the catalog's. Only the catalog handed with `--catalog` vouches for it.
  2. On x86_64 the boot file is the UEFI loader built around the kernel, the archive and the
     archive's two loader digests, so it belongs to one image as the kernel does. The
     `uefi_loader` crate stays in the `boot` package; the x86_64 `kernel` package (provisional)
     carries the built boot file as a second member, bound the same three ways.
  3. `base-image --from` takes the kernel, and on x86_64 the loader, from the `kernel` package and
     refuses a directory without one. This block's "Done when" then holds of the whole image.
  4. Milestones 695 (the kernel trusts two digests handed to it by the loader) and 697 (the trust
     root leaves the kernel binary) end the per-image kernel, in 697's parts 2 to 4. They are item
     6 of milestone 607 (nife is built and updated from packages, and its source divides by
     purpose). The x86_64 boot file stays per-image while it embeds the archive.

## BUGS

- **The kernel is built, not packaged.** The kernel is firmware's entry, and no archive carries it:
  its package declares crates rather than programs. `base-image` therefore builds it from those
  crates after composing the ramdisk. On x86_64 it also builds the UEFI loader from the `boot`
  package's crates. "No binary came from the tree" holds of the ramdisk and not of the kernel or
  the loader until the kernel package, this block's next step, lands (see Follow-on).
- **The base packages record no digest in a recipe.** A recipe's `[package_digest]` holds one
  package per architecture; the base is nineteen packages on each of three architectures
  (`packages/base-image.toml`). Their
  digests are the repository index lines, which the composed image's catalog read checks, and
  basalt's `reproduce` job compares two independent builds. Nothing yet compares a base package's
  bytes against a reviewed line, so a byte that moves without changing the index passes. Home: 917
  (basalt's packages build reproducibly), or a recipe table shaped for a set rather than a package.
- nife's queue runs `--composed` on aarch64 only. A nife change that breaks the composed riscv64
  or x86_64 leg shows at basalt's next pin bump rather than in nife's queue.
- The image's trust root still pins the base in the kernel until 607's item 6 lands, so a base
  package change still relinks the kernel.
- **One version number for the whole base** (`0.1.0`, provisional). The base packages release
  together, so a split version per package buys nothing yet, and the image refuses a package whose
  archive carries another version.

- The approval check reads notes, and the base's programs hold grants from a compiled table.
  `program_asks` reads what a program's manifest note asks. A program the archive carries runs by
  name, and the progenitor endows it from `grant_plan`'s compiled table, not from its note. Of the
  programs `packages/base-image.toml` lists, only `jig` carries a note, and that note asks for
  nothing, because the compiled table already gives the image's `jig` the network, the installer
  endpoint and the catalog. So the check passes the base against any approval file. Measured
  2026-10-31 (UTC): an aarch64 `--test` composition against a file holding only its `approval` line
  passed, because the fixtures whose notes ask (`dialer`, `servant`, `seeker`) are `packaged_only`
  and no archive carries them. Ruled 2026-11-01 (UTC) on #2981: the base programs carry their real
  manifests in notes, the progenitor endows archive programs from the note, and the compiled table
  retires a few programs at a time. Home: milestone 992 (the base programs carry their manifests in
  notes), which follows milestone 697 (the trust root leaves the kernel binary) and holds the open
  question of what stops an ordinary package asking for a base-only authority.

## Index row

basalt composes the bootable image from the packages it builds, so the kernel and the base reach a
system the same way every other program does.
