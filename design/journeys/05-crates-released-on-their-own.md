---
status: PARTIAL
raised: 2026-10-29
---
# 5. Crates leave nife and are consumed back by version

*The slug is provisional.*

This journey tracks the crates as one unit and directs the milestones that move and release them
(raised 2026-10-29 (UTC)). It holds only what nife controls: adoption is out of nife's control, so
the journey tracks externalization and nothing past it (ruled 2026-10-29 (UTC)). The aim, set
2026-10-18 (UTC), is not a set of crates that nife maintains alone, but crates that a stranger
could confidently use to build a system like nife.
[Milestone 857 (crates released on their own)](../roadmap/0857-crates-released-on-their-own.md)
holds the program: one repository per crate under `partsfoundry` (ruled 2026-11-24 (UTC)), each
crate publishing through its own milestone at its review, in the release order ruled 2026-10-27
(UTC). The program serves [risk 8](../fatal-risks/8-nobody-else-builds-on-nife.md): nife shrinks by
pushing its mechanisms out into the Rust ecosystem.

The story, per crate: nife builds and proves it, moves it to its own `partsfoundry` repository,
soaks it there, publishes it to crates.io, and consumes it back by semantic version, as any outside
project does. Until it publishes, nife takes it as a git dependency whose pin is its release tag,
with its version requirement stated, such as `{ git = "https://github.com/partsfoundry/<crate>",
tag = "v0.1.0-pre.2", version = "0.1.0-pre.2" }` (ruled 2026-12-25 (UTC)). While a crate has no
release tag, the pin is a `rev` naming a full landed commit (§305 (git dependencies on `nifeos/*`
only)). `Cargo.lock` records the exact commit a tag names. Each cleared crate takes `v0.1.0-pre.1`
once its move check passes and its release dry run is green, then a later pre-release tag when its
`main` moves on. The plain `v0.1.0` is kept for the crates.io release. Dependabot moves the pin to
a newer release tag, so a producer's tagged release moves every consumer's pin
([milestone 1011 (a producer's tagged release moves each consumer's pinned
revision)](../roadmap/1011-a-producer-release-moves-each-consumers-pin.md)).

A crate a stranger could use starts in its `partsfoundry` repository, made from the crate template
under a provisional name, and never sits in nife's `crates/`. The architect's approval comes at its
first publish, where the name becomes permanent (ruled 2026-12-10 (UTC), in milestone 1017's
"Where a crate goes"). Creating the repository waits for the architect's one-line confirmation as an
outward step ([the crate move runbook](../../notes/crate-move.md#creating-the-repository), step 5).

The journey covers every crate that something outside nife could consume (ruled 2026-11-01
(UTC), recorded in milestone 857). Every move goes bottom-up. A crate's first publish depends on its own readiness alone, under the four
conditions of [the first-publish note](../../notes/first-publish.md), and each first publish
still needs the architect's go, which also ratifies the crate's name. The architect reads each
crate by hand once, at that first publish, and not before it moves (ruled 2026-12-10 (UTC)). The
fourth condition is the soak, which ends when its
[end conditions](../../notes/crate-move.md#the-soaks-end-conditions) hold. A lane reads the next
unbuilt step from the table.

## Contract crates fold into `moho_abi`

Ruled 2026-12-01 (UTC), under ruling 03b of
[milestone 1129's contract layout](../roadmap/1129-crate-interfaces-best-in-class/contract-layout.md#03b-where-the-contracts-live):
the eleven contract crates fold into `nifeos/moho_abi` as modules, and none publishes on its own.
For this journey, ruled 2026-12-01 (UTC):

- A contract crate's step has one end condition, the fold. It is done when the crate is a module
  of `nifeos/moho_abi` that keeps its own `INTERFACE_ID` and `VERSION`, its `partsfoundry`
  repository is retired, and nife takes it from `moho_abi`.
- Every one of the eleven has folded. Each is a module of `nifeos/moho_abi` that keeps its own
  `INTERFACE_ID` and `VERSION`, no `partsfoundry` repository holds one, and no nife manifest names
  one, so nife takes each from `moho_abi`. A fold milestone that reads PARTIAL holds release-review
  findings that the module carries on in `moho_abi`, not the fold. The soak in `partsfoundry` and
  its end conditions do not apply to these crates.
- Publishing `moho_abi` is outside these steps and needs its own go.
- `file_system_fixture` leaves as `nifeos/file_system_fixture`, unpublished (nifeos/nife#5035),
  and `boot_ladder` and `grant_plan` stay in nife unpublished; they have no row here.
  `address_space_layout` has already folded, as `moho_abi::layout`.

## The steps

Each row names its crate and links the one record of its state: the crate's first-publish
appendix, whose frontmatter says which of the four conditions of
[notes/first-publish.md](../../notes/first-publish.md) are met, what holds the publish and the next
step, or, for a contract crate, the milestone that folds it into `moho_abi`. The table restates no
tag, commit or pin: `script/first-publish` reads those live, from each repository, nife's `main`
and crates.io, and prints where every crate stands. A row marked *provisional* is placed by the
maintainer, not by a ruling.

| step | milestone | decision | what this step needs |
|---|---|---|---|
| 1 | 887 | | Built. The shared template, the allowlist lint that keeps `publish = false` the default, the `crate-maintainers` team as the crates.io owner, and trusted publishing, with each release waiting in the `crates-io` environment for calef. The template holds the scoped-token first publish and the semver baseline against the newest tag |
| 2 | 813 | | `file_allocation_table`: [its first publish](../roadmap/1061-file-allocation-table-outside-review/first-publish.md). Published |
| 3 | 820 | | `extensible_host_controller_interface`: [its first publish](../roadmap/1060-extensible-host-controller-interface-outside-review/first-publish.md) |
| 4 | 1033 | | `generational_table`: [its first publish](../roadmap/1048-generational-table-outside-review/first-publish.md). Published |
| 5 | 814 | | `non_volatile_memory_express`: [its first publish](../roadmap/1058-non-volatile-memory-express-outside-review/first-publish.md) |
| 6 | 815 | | `e1000e_ethernet`: [its first publish](../roadmap/1057-e1000e-outside-review/first-publish.md). The name decision 0333 gives `e1000e` |
| 7 | 816 | | `designware_ethernet_quality_of_service`: [its first publish](../roadmap/1074-designware-ethernet-outside-review/first-publish.md). The name decision 0333 gives `designware_ethernet` |
| 8 | 817 | | `designware_mobile_storage`: [its first publish](../roadmap/1050-designware-mobile-storage-outside-review/first-publish.md) |
| 9 | 818 | | `jh7110_entropy`: [its first publish](../roadmap/1049-jh7110-entropy-release-review/first-publish.md). The soak pilot |
| 10 | 819 | | `jh7110_clock_and_reset`: [its first publish](../roadmap/1072-jh7110-clock-and-reset-outside-review/first-publish.md). Published |
| 11 | 1158 | | Contract: `block_roster_contract`, folded into `moho_abi`: [its milestone](../roadmap/1158-block-roster-contract-release-review.md) |
| 12 | 1162 | | Contract: `entropy_contract`, folded into `moho_abi`: [its milestone](../roadmap/1162-entropy-contract-release-review.md) |
| 13 | 1161 | | Contract: `counter_frequency_contract`, folded into `moho_abi`: [its milestone](../roadmap/1161-counter-frequency-contract-release-review.md) |
| 14 | 857 | | `universal_serial_bus_host`: [its first publish](../roadmap/1111-usb-outside-review/first-publish.md). The USB host crate, which publishes on its own, second in the ruled order, before step 3 (ruled 2026-12-07 UTC). Published |
| 15 | 857 | | `static_elf`: [its first publish](../roadmap/1088-elf-outside-review/first-publish.md). The release order's `elf`. Published |
| 16 | 857 | | `device_tree_blob`: [its first publish](../roadmap/1085-device-tree-blob-outside-review/first-publish.md). Published |
| 17 | 857 | | `byte_glob`: [its first publish](../roadmap/1092-glob-outside-review/first-publish.md). Not published (ruled 2026-12-09 UTC) |
| 18 | 857 | | `domain_name_stub_resolver`: [its first publish](../roadmap/1087-domain-name-system-outside-review/first-publish.md). The release order's `domain_name_system`. The architect lifts the hold, 0.1.0 publishes to crates.io once four steps complete, and nife keeps the crate rather than `domain` (ruled 2026-12-27 UTC): [why nife keeps the stub resolver](#why-nife-keeps-the-stub-resolver) |
| 20 | 857 | | *Provisional.* `intrusive_queue`: [its first publish](../roadmap/1097-intrusive-queue-outside-review/first-publish.md). Not published (ruled 2026-12-09 UTC) |
| 21 | 857 | | *Provisional.* `line_editor`: [its first publish](../roadmap/1098-line-editor-outside-review/first-publish.md). Not published now (ruled 2026-12-04 UTC) |
| 22 | 857 | | *Provisional.* `capability_table`: [its first publish](../roadmap/1081-capability-outside-review/first-publish.md). Published |
| 23 | 857 | | *Provisional.* `pci_configuration_space`: [its first publish](../roadmap/1105-pci-outside-review/first-publish.md). Published |
| 24 | 200 | | *Provisional.* `memory_address_kinds`: [its first publish](../roadmap/0200-address-kinds-are-types/first-publish.md). `moho_abi` and the driver crates take it |
| 25 | 1160 | | Contract: `clock_contract`, folded into `moho_abi`: [its milestone](../roadmap/1160-clock-contract-release-review.md) |
| 26 | 1164 | | Contract: `file_system_contract`, folded into `moho_abi`: [its milestone](../roadmap/1164-file-system-contract-release-review.md) |
| 27 | 1152 | | Contract: `interfaces_note`, folded into `moho_abi`: [its milestone](../roadmap/1152-interfaces-note-release-review.md) |
| 28 | 1159 | | Contract: `byte_sink_contract`, folded into `moho_abi`: [its milestone](../roadmap/1159-byte-sink-contract-release-review.md) |
| 29 | 1157 | | Contract: `program_argument_contract`, folded into `moho_abi`: [its milestone](../roadmap/1157-program-argument-contract-release-review.md) |
| 30 | 1156 | | *Provisional.* Contract: `grant_contract`, folded into `moho_abi`: [its milestone](../roadmap/1156-grant-contract-release-review.md) |
| 31 | 1163 | | Contract: `environment_contract`, folded into `moho_abi`: [its milestone](../roadmap/1163-environment-contract-release-review.md) |
| 32 | 1165 | | *Provisional.* Contract: `terminal_contract`, folded into `moho_abi`: [its milestone](../roadmap/1165-terminal-contract-release-review.md) |
| 33 | 857 | | *Provisional.* `jh7110_watchdog` has moved out of nife's `crates/` to its own repository (ruled 2026-12-10 UTC): [its first publish](../roadmap/1322-jh7110-watchdog-outside-review/first-publish.md). Published |
| 34 | 857 | | *Provisional.* [Its record](../roadmap/1330-jh7110-clock-and-reset-devices-outside-review/first-publish.md): `jh7110_clock_and_reset_devices` folds into `jh7110_clock_and_reset` (ruled 2026-12-24 UTC on [nifeos/record#832](https://github.com/nifeos/record/pull/832#issuecomment-8042867999)) and does not publish on its own, so [partsfoundry/jh7110_clock_and_reset#69](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/69) moved its table, plans, walks and rates there; the names round ([partsfoundry/jh7110_clock_and_reset#71](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/71)) and the next release ([partsfoundry/jh7110_clock_and_reset#73](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/73)) are outstanding |
| 35 | 857 | | *Provisional.* `jh7110_pci_express` has moved out of nife's `crates/` to its own repository (ruled 2026-12-10 UTC): [its first publish](../roadmap/1323-jh7110-pci-express-outside-review/first-publish.md). Published |
| 36 | 857 | | *Provisional.* `jh7110_audio_output` lives in its own repository from its first commit, and nife pins it instead of carrying it in `crates/` (ruled 2026-12-10 UTC): [its first publish](../roadmap/1321-jh7110-audio-output-outside-review/first-publish.md) |
| 37 | 1201 | | *Provisional.* `ethernet_link_state`: [its first publish](../roadmap/1201-shared-network-driver-pieces/ethernet-link-state-first-publish.md) |
| 38 | 1093 | | *Provisional.* `globally_unique_id_partition_table`: [its first publish](../roadmap/1093-globally-unique-id-partition-table-outside-review/first-publish.md) |
| 39 | 1326 | | *Provisional.* `master_boot_record`: [its first publish](../roadmap/1326-master-boot-record-outside-review/first-publish.md) |
| 40 | 1102 | | *Provisional.* `network_time_protocol`: [its first publish](../roadmap/1102-network-time-protocol-outside-review/first-publish.md) |
| 41 | 1103 | | *Provisional.* `page_frames`: [its first publish](../roadmap/1103-page-frames-outside-review/first-publish.md) |
| 42 | 1104 | | *Provisional.* `page_tables`: [its first publish](../roadmap/1104-paging-outside-review/first-publish.md) |
| 43 | 1328 | | *Provisional.* `sha256_digest`: [its first publish](../roadmap/1328-sha256-digest-outside-review/first-publish.md) |
| 44 | 1109 | | *Provisional.* `test_and_set_lock`: [its first publish](../roadmap/1109-spin-lock-outside-review/first-publish.md) |
| 45 | 1201 | | *Provisional.* `ethernet_physical_layer_device`: [its first publish](../roadmap/1201-shared-network-driver-pieces/ethernet-physical-layer-device-first-publish.md) |

Where nife pins a commit that is not a tag's, the crate's next step is a pre-release tag on that
`main`. A separate pull request moves nife's pins from `rev` to the release tag and cites its
commit as `partsfoundry/<repository>@<commit>`; the publish does not wait for it (ruled 2026-12-26
UTC).

## Remaining tasks

Each step's tasks up to its end condition, and the issue that carries each, in the repository that
owns the work. A blocked issue names its blockers in `Blocked-by:` lines. An issue labeled
`needs-bench` needs calef at the bench, and no lane runs it alone.

| step | what is left | issues |
|---|---|---|
| 1 | nothing; built |  |
| 2, 4, 10, 14, 15 and 16 | nothing; published, and nife takes each by version |  |
| 3 | the hardware checks of 1060 (bench), the `memory_address_kinds` release, a later tag, the publish, nife by version | partsfoundry/extensible_host_controller_interface#67, partsfoundry/memory_address_kinds#19, partsfoundry/extensible_host_controller_interface#69, nifeos/nife#5111 |
| 5 | the `FLBAS` bench row (bench), the `memory_address_kinds` release, the names round and a later tag, the publish, nife by version; not the interrupt parameters of milestone 1123 (the NVMe driver learns of a completion by interrupt, not by polling), which wait for a later release as ruled provisionally on partsfoundry/non_volatile_memory_express#98 | partsfoundry/non_volatile_memory_express#76, partsfoundry/memory_address_kinds#19, partsfoundry/non_volatile_memory_express#78, partsfoundry/non_volatile_memory_express#79, nifeos/nife#5114 |
| 6 | the receive tail on the I219 (bench), the combine findings, the releases of `memory_address_kinds`, `ethernet_link_state` and `ethernet_physical_layer_device`, the publish, nife by version | partsfoundry/e1000e_ethernet#87, partsfoundry/e1000e_ethernet#88, partsfoundry/memory_address_kinds#19, partsfoundry/e1000e_ethernet#90, nifeos/nife#5119 |
| 7 | item 16 of 1074 (bench), the dependency pins by release tag and a later tag, the releases of `memory_address_kinds`, `ethernet_link_state` and `ethernet_physical_layer_device`, the publish, nife by version | partsfoundry/designware_ethernet_quality_of_service#60, partsfoundry/designware_ethernet_quality_of_service#94, nifeos/nife#5402, partsfoundry/memory_address_kinds#19, partsfoundry/designware_ethernet_quality_of_service#59, nifeos/nife#5120 |
| 8 | the eMMC run (bench), the `memory_address_kinds` release, the names round and a later tag, the publish, nife by version | partsfoundry/designware_mobile_storage#80, partsfoundry/memory_address_kinds#19, partsfoundry/designware_mobile_storage#105, nifeos/nife#5112 |
| 9 | the names round and a later tag, the publish, nife by version | partsfoundry/jh7110_entropy#70, partsfoundry/jh7110_entropy#71, nifeos/nife#5115 |
| 11 to 13 and 25 to 32 | nothing; each contract has folded into `moho_abi` |  |
| 17, 20 and 21 | nothing; not published, as ruled |  |
| 18 | the four steps of [the publish decision](../roadmap/1087-domain-name-system-outside-review/first-publish.md#the-publish-decision), the publish, nife by version | partsfoundry/domain_name_stub_resolver#49 |
| 22 | nothing; trusted publishing only, and the first-publish token is deleted (done) | partsfoundry/capability_table#53 |
| 23 | the soak's end condition 2 (two repository settings differences, the 2026-12-28 stranger record and a green weekly run on main), the release of 0.2.0, nife by version; trusted publishing only, and the first-publish token is deleted (done) | partsfoundry/crate-workflows#554, partsfoundry/pci_configuration_space#96, partsfoundry/pci_configuration_space#82, nifeos/nife#5307, partsfoundry/pci_configuration_space#64 |
| 24 | milestone 200 (a virtual address and a physical address stop being the same type), the outside review of 1250, the combine review, the publish, nife by version | nifeos/nife#5110, nifeos/record#728, partsfoundry/memory_address_kinds#17, partsfoundry/memory_address_kinds#18, partsfoundry/memory_address_kinds#19, nifeos/nife#5118 |
| 33 | nothing; trusted publishing only (done) | partsfoundry/jh7110_watchdog#28 |
| 34 | the fold is built; the combined crate names round, its next release and nife's version pin; each device on a board (bench); `jh7110_clock_and_reset_devices` does not publish on its own | partsfoundry/jh7110_clock_and_reset#69, partsfoundry/jh7110_clock_and_reset#71, partsfoundry/jh7110_clock_and_reset#73, nifeos/nife#5267, partsfoundry/jh7110_clock_and_reset_devices#25 |
| 35 | nothing; trusted publishing only (done) | partsfoundry/jh7110_pci_express#30 |
| 36 | the soak, the playback run (bench), the publish, nife by version | partsfoundry/jh7110_audio_output#23, partsfoundry/jh7110_audio_output#25, partsfoundry/jh7110_audio_output#26, nifeos/nife#5113 |
| 37 | the release-tag pin, the combine review (the open findings of [1344](../roadmap/1344-ethernet-link-state-release-review.md)), the publish, nife by version | nifeos/nife#5402, partsfoundry/ethernet_link_state#24, nifeos/record#970 |
| 38 | the soak's end condition 5c, the combine review (the open findings, one-way doors and names of [1340](../roadmap/1340-globally-unique-id-partition-table-release-review.md)), the publish, nife by version | partsfoundry/globally_unique_id_partition_table#30 |
| 39 | the release-tag pin, the combine review (the open findings of [1342](../roadmap/1342-master-boot-record-release-review.md)), a later pre-release tag that carries them and the soak judged at it, the publish, nife by version | partsfoundry/master_boot_record#27, partsfoundry/globally_unique_id_partition_table#40, nifeos/nife#5402, partsfoundry/master_boot_record#28, partsfoundry/master_boot_record#34, partsfoundry/master_boot_record#35, nifeos/record#965 |
| 40 | a first tag and the soak judged at it, the combine review (the open findings, one-way doors and names of [1345](../roadmap/1345-network-time-protocol-release-review.md)), the publish, nife by version | partsfoundry/network_time_protocol#28, partsfoundry/network_time_protocol#29 |
| 41 | the `memory_address_kinds` release, a green weekly run at the release commit, a first tag and the soak judged at it, the combine review (the open findings, one-way doors and names of [1336](../roadmap/1336-page-frames-release-review.md)), the publish, nife by version | partsfoundry/memory_address_kinds#19, partsfoundry/page_frames#17, partsfoundry/page_frames#18 |
| 42 | the release-tag pin, the soak's end condition 5c, the `moho_abi` release or a manifest without the version, the `memory_address_kinds` release, the combine review (the open findings and names of [1335](../roadmap/1335-page-tables-release-review.md)), the publish, nife by version | partsfoundry/page_tables#53, partsfoundry/page_tables#39, nifeos/moho_abi#108, partsfoundry/memory_address_kinds#19, nifeos/nife#5447, nifeos/record#955 |
| 43 | a second pre-release tag, the `measured_boot` and nife pins at it, the soak, the publish, nife by version | partsfoundry/sha256_digest#40, partsfoundry/sha256_digest#38 |
| 44 | the hardware litmus run (bench), a first tag and the soak judged at it, the publish, nife by version | partsfoundry/test_and_set_lock#27; the bench hold is in [the review package](../../notes/crate-reviews/test-and-set-lock.md#what-still-blocks) |
| 45 | the names round, the publish, nife by version | none for the names round, which follows the release review |

## Order, and what has no row

Two orderings govern the program. The soak order starts with `jh7110_entropy` (step 9), the pilot,
the smallest crate with a real cut. The publication order was ruled 2026-10-27 (UTC) in
[milestone 857](../roadmap/0857-crates-released-on-their-own.md): `file_allocation_table` first,
`extensible_host_controller_interface` with the USB host crate second, `generational_table`
third, then `elf`, `device_tree_blob`, `byte_glob` and `domain_name_system`, and the device set
after their cuts. Ruled 2026-12-07 (UTC), option A: the second place is split.
`universal_serial_bus_host` publishes on its own once its first-publish conditions hold, and
`extensible_host_controller_interface` follows when the hardware checks of milestone 1060 pass. Steps 15 to 18 follow that order. The contract rows follow milestone 1017 (the
contract crates leave in this order). A row marked provisional is a crate neither order names,
placed by the maintainer. A soak that ends does not publish by itself: each publication waits for
its own conditions, the architect's go and its turn. Its turn is defined by readiness (ruled
2026-12-09 UTC, option A): a crate whose four first-publish conditions hold asks for its go even when
an earlier crate in the order is held, and the order only ranks crates that are ready at the same
time.

The ruling of 2026-10-27 (UTC) also holds offers to other projects until a published crate has
users who ask for them upstream. That wait covers the offer only; the crates move and publish as
their rows say (ruled 2026-11-01 (UTC)). Milestone 821 (`portable_executable`) was refused on
2026-10-21 (UTC), since its input is nife's own build product, and the conversion lives in
`xtask`.

These have no row: `rsext4`, a fork whose fixes go to its upstream and which nife does not publish
as its own; `boot_ladder` and `grant_plan`, which stay in nife; `file_system_fixture`, which leaves
as `nifeos/file_system_fixture` (nifeos/nife#5035);
`address_space_layout`, already folded; `subtree_scope`, which transferred from `partsfoundry` to
`nifeos` on 2026-12-08 (UTC) and stays there because it holds nife's file servers' path-walk rules
(nife pins it at `02115e8`); and `moho_abi` itself, a `nifeos` crate whose publish needs its own go.
Nor do the crates useful only to nife or its sibling capability monokernel, which stay in
`nifeos` (ruled 2026-12-08 UTC; milestone 1017's "Where a crate goes" states the rule):
`user_mode_runtime` leaves as `nifeos/user_mode_runtime`, and the `ext4` package's crates leave as
`nifeos/ext4`. A step number names its row and is not reused, so the table has no step 19.

## Why nife keeps the stub resolver

Ruled 2026-12-27 (UTC): the architect lifts the hold of 2026-12-04 on publishing
`domain_name_stub_resolver`. The crate publishes 0.1.0 to crates.io once four steps complete, and
nife keeps the crate rather than `domain`. [The first-publish
appendix](../roadmap/1087-domain-name-system-outside-review/first-publish.md#the-publish-decision)
lists the four steps. nife's
resolver program (`components/src/domain_name_resolver.rs`), its socket test client,
`domain_name_resolution_contract`, that contract's fixture and the boot tests pin it at
`v0.1.0-pre.4`. They take `Query::for_name` to ask for one name's IPv4 addresses, `Query::accept`
as the one judgment of a reply, `TcpReply` to reassemble a reply over TCP, and `Name` for the zones
a grant names, with no allocator, on the three bare-metal targets.

The `domain` crate of NLnet Labs was weighed against that use on 2026-12-04 (UTC), with a wrapper
of about 70 lines built the way nife would use it, outside every repository:

- **Build.** `domain` 0.13.1 with its default features off builds without the standard library or
  an allocator for the riscv64, aarch64 and x86_64 bare-metal targets, composing the request in a
  fixed 512-byte buffer. It adds `octseq` 0.6.1 and needs `jiff` 1.1 with `jiff-core`, which nife
  already takes at 1.0. `domain` and `octseq` are BSD-3-Clause, `jiff` is Unlicense OR MIT. Its
  minimum Rust version is 1.87, and this crate's is 1.88.
- **Upkeep.** Breaking releases came on 2025-05-21 (0.11.0), 2026-04-23 (0.12.0) and 2026-11-24
  (0.13.0), and 0.13.1 on 2026-11-27, with 2.61M downloads in the last 90 days. Its own dependency
  requirements are current. The one open issue on the reply check,
  [NLnetLabs/domain#197](https://github.com/NLnetLabs/domain/issues/197) (open since 2023-04-14),
  asks `is_answer` to accept a reply that carries no question, which would loosen the check.
- **The cases this crate's tests hold.** The wrapper passes them: a reply with another id; a
  reply with no question, or two, under every response code, a name error included; a truncated
  reply whose question is not ours, refused as not ours before the truncation is reported; and a
  question echoed in another case, which is ours. `Message::is_answer` alone settles all but the
  truncation, where the order is the wrapper's. The three replies captured from a real server give
  the same addresses and the same name error.
- **Where it falls short.** `is_answer` does not check the opcode, so a reply with opcode NOTIFY
  and our question passes it. `Message::canonical_name` follows a canonical name record of any
  class: given one in class CHAOS from our name to another name, the wrapper took that name's
  address, where this crate takes ours. It also skips a canonical name record that does not parse
  where this crate refuses the reply, and follows 19 links where this crate stops at 8. Closing
  those gaps means the wrapper walks the chain itself, which is most of what this crate does.
  `domain` has no proofs; this crate's seven Kani harnesses cover its name decoder and its verdict.
- **What [§46 (we take what meets our bar)](../decisions/0046-dependency-rule.md) asks.** An architect
  rules on each third-party crate: `domain` and `octseq` are new, and `jiff` and `jiff-core` move
  from 1.0 to 1.1. Of the bar, condition 1 (a safety argument at every `unsafe`) is unshown: a
  count finds 271 lines that name `unsafe` and 78 safety comments in `domain`, and 12 and 4 in
  `octseq`. Condition 2 (proofs matching ours) fails, since nife proves the verdict. Conditions 3
  and 4 hold. Contributing upstream until it meets the bar is closed, because the NLnet Labs LLM
  policy refuses code and documentation that a language model wrote, which §46 names as a reason to
  write.
- **The strictest prior art.** OpenBSD's `asr` (`validate_packet` in `res_send_async.c`) is
  stricter than both: it takes a reply only with our id, exactly one question, zero reserved
  bits, opcode QUERY and the response flag, the question's type, class and name (compared without
  regard to case), then reports truncation, then refuses a record that does not unpack and any
  bytes after the last record. FreeBSD and NetBSD carry the ISC resolver's `res_send.c`, which
  checks the id and the source address, acts on a format error before matching the question (a
  cue to retry without EDNS), and only then matches the question. This crate follows OpenBSD's
  order and refuses a format error with no question.

Recommendation: keep `domain_name_stub_resolver`. Revisit if nife needs what `domain` has and this
crate lacks (EDNS, DNSSEC, more record types) and `domain` by then checks the opcode and the class
along the chain.

## What "done" looks like

Every step done. A publishable crate's step is done when it has moved to its own `partsfoundry`
repository, its soak's end conditions hold, it has published through trusted publishing with the
architect's go, and nife consumes the release from crates.io by version, with its checksum in
`Cargo.lock`. A contract crate's step is done at the fold, as ruled above. That is the whole bar,
and it holds only work nife controls. Adoption is out of scope:
[risk 8](../fatal-risks/8-nobody-else-builds-on-nife.md) measures it separately, and publishing
alone counts as none of its five observations.
