---
status: PROPOSED
raised: 2026-10-29
---
# 4. Install a system composed from packages, and update it from packages

*The slug is this lane's coinage and provisional; calef names things.*

This sequence was asked for as a journey on 2026-10-29 (UTC), in the maintainer's session.
The story: a person installs a nife system composed from packages, updates it from packages, and
never builds the tree to do either. The ruling of 2026-10-28 (UTC) set the order: the update path goes
first, and the first repository cut waits for its conditions. `script/journeys` reads the milestone
blocks and prints each step's state; this file holds the steps, the order, and why each is on the
path.

| step | milestone | decision | what this step needs |
|---|---|---|---|
| 1 | 911 | | item 5's standing delegation form, which waits on milestone 910 (a package declares a service) |
| 2 | 909 | | the kernel package, with the UEFI loader in it on x86_64; milestone 990 (the base image's first installed-programs table) item 3; milestone 992 (the base programs carry their manifests in notes) |
| 3 | 976 | | part 4c, the chooser and the version 2 header; part 5, the device updater, after milestones 1006 (what an OS update writes into a boot slot) and 1032 (the system manifest check refuses a stem held twice) |
| 4 | 756 | | `ledger_page_contract` leaving, and a home outside `program_table` for the ledger page's slot, the split of `components` (milestone 691 (packages move out of this repository, one per pull request)), the S2 archive (milestone 1306 (a third party builds a program from the SDK archive, with no clone of nife)), and the three repositories |
| 5 | 1338 | | the base packages, the kernel and loader packages, the system manifest and an install stick from the composed image; x86_64 first |

## Where each step stands

**Step 1, milestone 911 (scripted installs grant only what the owner's approval file allows).**
Items 1 to 4, 6 and 7 and item 5's one-run form are built; only item 5's standing delegation form is
left, and it waits on milestone 910 (a package declares a service), NOT-STARTED, whose declaration
in a service manifest carries it (`design/roadmap/0911-scripted-installs-grant-only-what-an-approval-file-allows.md`).
Milestone 1029 (a delegated install is refused before it writes a byte), NOT-STARTED, is an audit
finding against the same approval bound: `crates/system_initializer/src/activation.rs` calls
`place_program` before `approval_gate` refuses the package.

**Step 2, milestone 909 (basalt composes the bootable image from its packages).**
Built: basalt builds the base packages from the pinned nife commit, composes each architecture's
image from them and boots it on aarch64, riscv64 and x86_64 in the `composed` job of its
`packages.yml`, then types `script/swish-check --composed` at its prompt. The kernel, and on
x86_64 the UEFI boot file, come from the `kernel` package that nifeos/nife#5446 packs:
`cargo xtask base-packages` packs them and `base-image --from` takes them from that package,
checked against `--catalog`. Basalt's `packages.yml` run 52663251843 at nifeos/basalt@60c8913,
with nife at nifeos/nife@d13f81d1c, passed both composed boots and both `swish-check` jobs, and
run 52724697824 at nifeos/basalt@b6e6990, with nife at nifeos/nife@77715fff2, passed too. Milestone 990 (the base image's first
installed-programs table), PARTIAL, has item 3's read-time check left: `crates/system_initializer/src/image_request.rs`
does not compare an owner-shaped base row with `program_measurements`. Milestone 992 (the base
programs carry their manifests in notes), NOT-STARTED, gives the base programs their own notes
and retires the compiled table. Milestones 695 (the kernel trusts two digests handed to it by the
loader) and 697 (the trust root leaves the kernel binary), both PARTIAL, end the per-image kernel
package. Milestone 1030 (image composition records the grants it checked) is BUILT:
`xtask/src/base_image.rs` reads each carried program's asks with `asks_of_carried`, the same
reader as the approval check, and under §339 (a vouched manifest is granted within the spawner's
holdings) the installed-programs table carries no `grant` lines.

**Step 3, milestone 976 (an OS update is a set of packages that lands through a slot).**
Built: parts 1, 2, 3, 4a, 4b and 6, and part 7's host-callable check, which nothing calls yet. Left:
part 4c, where the x86_64 chooser still reads the version 1 slot header
(`uefi_loader/src/chooser.rs` calls `SlotHeader::decode`), the version 2 header in
`crates/boot_slot/src/lib.rs` is 188 bytes rather than the ruled 252, and `xtask` writes version 1;
and part 5, the device updater, where no updater program exists and `base_update` in
`crates/approval_file` has no caller. It needs milestone 1006 (what an OS update writes into a boot
slot), NOT-STARTED, for replacing the chooser on an installed disk before the first version 2 slot,
and milestone 1032 (the system manifest check refuses a stem held twice), NOT-STARTED, before the
updater reads `SystemManifest::check`: `crates/system_manifest/src/lib.rs` looks each stem up with
`find` and accepts a held stem named twice. Milestones 695 and 697 bear here because part 4's
interim kernel package goes when they land. Milestone 712 (the install gates run nowhere, so rung
2a can rot without anybody hearing), NOT-STARTED, bears on the install and slot path: no workflow
or test leg runs `install-boot`, `rollback-boot` or `confirm-boot`. Milestone 607 (nife is built
and updated from packages, and its source divides by purpose) holds other work outside this story;
its item 5 is milestone 976, which this step cites.

**Step 4, milestone 756 (`process-tools`, `core-tools` and `disk-tools` are the first code to leave
this repository).**
Built: milestone 956 (the linked interfaces carry checkable versions), BUILT, is the cut's gate on
checkable versions. The shared crates `disk-tools` and `core-tools` link have left nife:
`user_mode_runtime` left as `nifeos/user_mode_runtime`, `current_cpu_contract` and `socket_contract`
folded into `nifeos/moho_abi`, and `master_boot_record` and
`globally_unique_id_partition_table` left for `partsfoundry` (milestone 1017 (the contract crates
leave in this order) gives each destination). `machine_statistics_contract`, which `process-tools`
links, has folded into `nifeos/moho_abi` too. `moho_abi` carries what the packages used from
`grant_plan`, `moho_partition_types` and `file_system_fixture`: `components/src/rm.rs` uses
`moho_abi::grant::rm_options` and `moho_abi::grant::rm_report`.
`components/src/disk_partitioner.rs` and `components/src/disk_surveyor.rs` use
`moho_abi::partition_type`, and `disk_partitioner.rs` also uses `moho_abi::blank_disk`.
Left: for `process-tools`, `free` and `slabtop` still link `ledger_page_contract`, a contract
crate that folds into `moho_abi` by the rule of milestone 1017 (the contract crates leave in this
order) and has no step in its
table yet, and `program_table`, which stays in nife, for the slot in its `ledger_page` module;
where that slot goes is not settled, and no milestone holds it; milestone 691 (packages move out of
this repository, one per
pull request), NOT-STARTED, splits `components`, whose `[[bin]]` targets still hold the programs of
all three packages (`components/Cargo.toml`); milestone 1306 (a third party builds a program from
the SDK archive, with no clone of nife), NOT-STARTED, builds the S2 archive for condition 3; and
none of the three package repositories exists, so their `home` lines stay provisional.
The packages leave in the order `disk-tools`, `process-tools`, `core-tools`.
`grant_plan` and `moho_partition_types` stay in nife unpublished, and `file_system_fixture` is
`nifeos/file_system_fixture`, unpublished (nifeos/nife#5035).

**Step 5, milestone 1338 (basalt publishes an installable system).**
NOT-STARTED: a basalt release holds add-on packages only today. When this step is built, each
x86_64 basalt release carries the base packages, the kernel and loader packages, the system
manifest that names them by digest, and an install stick made from the composed image. Its gate
will download the published release, run the stick's install under QEMU, boot the installed disk to
a shell and build nothing from source. Milestone 568 (the boot file has nowhere to go on a
device-tree machine) and milestone 908 (the kernel is a package: `jig` installs it, the next boot
runs it, and a failed boot rolls back) carry the other two architectures.

**Slots today.** The boot slots, tries, priority, chooser and confirmation exist on x86_64 only:
`uefi_loader/src/main.rs` compiles its `chooser` module only for x86_64, `kernel/src/user.rs`
compiles `install_service` only for x86_64 because the aarch64 and riscv64 loaders hand over no
copy of the boot file (`uefi_loader/src/arch/aarch64/mod.rs` and
`uefi_loader/src/arch/riscv64/mod.rs` take `_boot_file` as `None`), and
`kernel/src/arch/x86_64/machine.rs` is the only reader of the chooser's slot line. Milestone 568
(the boot file has nowhere to go on a device-tree machine), NOT-STARTED, covers that boot-file
handoff on aarch64 and riscv64. Milestone 908 (the kernel is a package: `jig` installs it, the
next boot runs it, and a failed boot rolls back), NOT-STARTED, covers kernel packages on all three
architectures and lists milestone 568 among its dependencies. Milestone 908 and milestone 976
overlap: 908's item 1, the kernel package, is the interim kernel package of 976 part 4, which
milestone 909 (basalt composes the bootable image from its packages) built; and both describe
installing a kernel into a slot: 908's item 2 hands
the bytes to the progenitor from `jig install` to write the inactive slot, while 976's part 5
writes the version 2 slot through the device updater, on milestone 525 (A bad upgrade cannot
brick the machine: two boot slots, tries and priority)'s slots and milestone 554 (A good upgrade
sticks: what marks a trial boot successful)'s confirmation.

The rulings of 2026-11-01 (UTC) still hold: journeys 4 and 5 run in parallel and are not ordered as
wholes; steps 1 to 3 do not depend on journey 5; a contract crate leaves as a module of
`nifeos/moho_abi` or as a repository of its own, and milestone 1017 places the linked crates,
though `ledger_page_contract` has no step in its table yet and the home of the ledger page's slot
is not settled. The dependency is recorded here only, on the blocked side (§201 (one roadmap until
a citation has to cross)). `script/journeys` prints the milestone block's status, so step 4 reads
NOT-STARTED while milestone 756 waits.

Steps 1 to 4 run in order, and step 5 follows steps 2 and 3 without waiting on step 4. Step 2's
composition tests each package's asks against step 1's approval file, step 3's update lands in the
slot the composed image boots from, and step 4's conditions include basalt taking a component's
output as a package by digest, which step 2 builds.

The x86_64 path runs these milestones, in order:

- 911 (scripted installs grant only what the owner's approval file allows)
- 909 (basalt composes the bootable image from its packages)
- 976 (an OS update is a set of packages that lands through a slot)
- 515 (the installer: a stick that puts itself on the machine's disk and is then not needed)
- 1338 (basalt publishes an installable system)
- 802 (the trivial install that makes a second customer possible: a web page a stranger follows)

Milestone 515 (the installer: a stick that puts itself on the machine's disk and is then not
needed) has enough built for a QEMU install (`cargo xtask install-boot`). What its block still has
open that the path needs is the installer installing a release image. Step 4, milestone
756 (`process-tools`, `core-tools` and `disk-tools` are the first code to leave this repository),
stays a step of this journey and its done condition. The x86_64 install path does not wait on it.

The gate on the x86_64 path ends at step 5. Milestone 802 (the trivial install that makes a second
customer possible: a web page a stranger follows) lists in its own block what else the path of a
stranger needs.

**Beside the path, not on it.** Milestone 858 (lab machines update themselves through packages, and
only a new kernel reboots them), NOT-STARTED, rides the slot mechanism step 3 fills: its
unattended updates install only within an approval file (911's bound), on silicon, with a person
present, while this journey's steps run under QEMU; its base services also wait on milestone 910.
Milestone 979 (interfaces a peer can check:
version constants, bind-time checks, and what a package declares), NOT-STARTED, sits beside
milestone 956's checkable versions.

## What "done" looks like

Every step above at `BUILT`. At that point a person installs a system composed by basalt from
packages, updates it through a boot slot, and builds nothing to do either. The first three packages
live in repositories of their own, with interfaces a peer can check, so a package can release
without this repository, as §151 (the goal of the repository split is independent release) rules.
