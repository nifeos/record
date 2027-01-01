---
status: BUILT
raised: 2026-10-12
built: 2026-12-30
delivered_by: nifeos/basalt#48, nifeos/basalt#50, nifeos/basalt#173, nifeos/basalt#178, nifeos/basalt#179, nifeos/basalt#183, nifeos/basalt#184, nifeos/basalt#187, nifeos/basalt#387, nifeos/nife#2894, nifeos/nife#2902, nifeos/nife#2918, nifeos/nife#2981, nifeos/nife#3038, nifeos/nife#4342, nifeos/nife#4371, nifeos/nife#4388, nifeos/nife#4389, nifeos/nife#4392, nifeos/nife#4398, nifeos/nife#5335, nifeos/nife#5446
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

Built. Basalt's `packages.yml` gate boots an image it composed from its own packages on
aarch64, riscv64 and x86_64, and `script/swish-check --composed` passes on it. Run 52663251843 at
nifeos/basalt@60c8913, with nife at nifeos/nife@d13f81d1c, passed both composed boots and both
`swish-check` jobs, and run 52724697824 at nifeos/basalt@b6e6990, with nife at nifeos/nife@77715fff2,
passed too.

nife composes an image from packages. `packages/base-image.toml` (provisional; minted
2026-10-28 UTC) names the programs an image carries and one version for the base, because a
package releases together and an image carries what it boots. It lists the `drivers` package's
programs because the kernel's filesystem service panics without `block_driver`: an image that left
the drivers out boots to the progenitor and stops there. `cargo xtask package --package <name>
--arch <arch> [--version <v>]` packs one package from its milestone 611 (every program and crate
belongs to a package) definition, and `cargo xtask base-packages <arch> [--test] [--release]`
builds the base set. It composes the archive it measures and packs the `kernel` package: the built
kernel as `bin/kernel`, and on x86_64 the built boot file `BOOTX64.EFI` as a second member.
`--release` packs the release profile, and `base-image --from --release` trusts that the packages
were built with it. `--test` also packs every package the tree's own archive draws on beyond the
release set (today `fixtures`, which holds `std_exerciser`, and `demos`), because the boot self-test and
the shell's check run them and no release image carries them. It packs one package per test recipe
as well. The shell's check installs most of them, from its disk or its package source. Two are
never installed: `run-by-path` and `run-by-path-std` (provisional) carry the programs it runs by
path.

`cargo xtask base-image <arch> [--from <dir>] [--catalog <path>] [--out <dir>] [--test] [--boot]`
composes the image. It takes every program's `bin/<program>` member out of the archive of the
package that owns it, and refuses a program the catalog does not vouch for or whose bytes disagree
with it. It takes the kernel, and on x86_64 the boot file, from that architecture's `kernel`
package in the packages directory, checked against the catalog handed with `--catalog`, and refuses
a directory without that package (and on x86_64 without the boot file). It builds no kernel and no
loader. It writes `CATALOG` and the measurement table with the archive build's own writer. An
aarch64 image composed this way boots to the `swish` prompt with the boot self-test green. In
nife's merge queue, `script/ci-build`'s `base-image` row composes an aarch64 one from the tree's
packages through `--from`, boots it, and runs `swish-check --composed` and `region-check --composed`
on it.

`--test` adds every program the tree's own archive declares, which no release image carries: the
kernel's boot self-test runs `kernel_test_subject` and `memory_region_depleter`, and the shell's
check runs the rest. A `--test` image's catalog also lists each test recipe's package once.
`--from <dir> --test` builds no program, no package, no kernel and no loader. It takes each
recipe's package from `<dir>`, checks it against the catalog it reads, and copies the packages it
vouched for beside the image. Each release or `--test` image needs a `kernel` package of its own,
because the kernel's measurement table differs. The image's own catalog cannot list the kernel
package, and only the catalog handed with `--catalog` vouches for it. Every composed catalog,
release or test, must fit the 4096-byte page `jig` receives.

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
packages in `rolling` and in a `test` channel beside it. The release packages are the owners of the
programs of the pin's release image, and the `kernel` package when the pin's package definitions
name the `kernel` program. Every other package goes to `test` only: `fixtures`, `demos` and each
test recipe's package. An index names them all. `publish` never serves the `test` channel, so a
test archive cannot reach a published index while the composer still reads it. Without `--test`
such a package fails the build. The `kernel` package that `--test` lays in `rolling` is the test
image's, so a release image refuses to compose from that `rolling`.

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
   reaches the prompt; the kernel comes from the `kernel` package. The same job then runs
   `script/swish-check --arch <arch>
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
- **Done.** `nifeos/nife#5446` packs the `kernel` package from the composed archive's measurement
  table and makes `base-image --from <dir>` take the kernel and the x86_64 boot file from it. Each
  release or `--test` image needs its own kernel package while the kernel holds the trust root.
  Milestones 908 (the kernel is a package: `jig` installs it, the next boot runs it, and a failed
  boot rolls back) and 976 part 4 consume it, and milestones 695 and 697 end the per-image kernel.

## BUGS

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
  notes), which follows milestone 697 (the trust root leaves the kernel binary).
- **`design/decisions/0297-software-reaches-nife-as-a-package-jig-installs-from-basalt.md`'s BUGS line is now false.** It reads "Until milestone 909 lands, every image is still built in this tree from binaries it compiled." A lane may not edit a decision; the architect may update it.

## Index row

basalt composes the bootable image from the packages it builds, so the kernel and the base reach a
system the same way every other program does.
