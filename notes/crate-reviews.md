# Review packages for the crates on journey 5

*Name: provisional, minted 2026-11-05 (UTC) by lane/journey-5-review-packages. The file name says what the page holds: the evidence a crate's review starts from.*

The architect reads every crate by hand once, at its first publish
([journey 5](../design/journeys/05-crates-released-on-their-own.md), steps 2 to 8 and 10, and the
first contract crates of milestone 1017 (the contract crates leave in this order)).
This note is the index of one package per crate, so a review starts from evidence and not from a
search. Each package is a file in [`notes/crate-reviews/`](crate-reviews/README.md) and has a row
under The packages, below; a new one is a new file and a row, never a section here. Each package
follows the review of `jh7110_entropy` in
[milestone 818 (proven JH7110 TRNG logic, released on its own)](../design/roadmap/0818-the-jh7110-entropy-crate-released-on-its-own.md).
It gives the exact name and version, what the API exposes, what the proofs cover and what the crate
depends on. It also gives the provenance still owed, what the move still needs, and a
recommendation. A package gathers facts. The architect judges the API's vocabulary at ratification.

## Clearing a package

Ruled 2026-12-21 (UTC). An independent reviewer clears a review package by finding nothing blocking
in it. The lane records that and carries on. The package goes to the architect only if at least one
of these is true:

- A release would publish the crate. Others can then depend on it, and nobody can take that back.
- A name is up for ratification. Names are the architect's call.
- A finding has a real choice with lasting consequences, and nothing has decided it yet.
- The review would change what the architect ruled (scope, destination or whether to move), which
  reopens that decision.

Clearing a package does not confirm the creation of its repository. Creating a repository is an
outward step, so the lane posts the one-line confirmation and creates it only after the architect
confirms, also when a ruling already sent the move there ([the crate move runbook](crate-move.md#creating-the-repository), step 5).

An outside review or a release review lists a finding that a standing ruling or a ratified
convention already decides as work that applies the standard, with a link to the ruling, and not
among its open one-way doors. A finding that fails the two-way test still names its category and
gets its ask. When a ruling decides a one-way door, that ask is one line to confirm, and nothing is
acted on before the architect replies.
[Asking for a ruling](https://github.com/nifeos/agent_workflow/blob/main/skills/writing/SKILL.md#asking-for-a-ruling)
holds the test, its categories and the form.

## What was run

Every result below comes from `main` as it stands.

| check | command | scope |
|---|---|---|
| packet | `script/crate-review-packet <crate>` | size, public API, dependencies, harness and patch pairing, dependents |
| names | `script/names <crate>` and `python3 helpers/name_release.py --draft <crate>` | every `Name:` block in the crate |
| standalone | `script/crate-standalone <crate>` | manifest, files, citations of this tree, build and tests at the manifest's `rust-version` (1.88) for the host and the three bare-metal targets, every Kani harness, every falsification patch |

Not run, and so not claimed: the stranger test, coverage, mutation, `cargo-semver-checks` (a first
release has no baseline) and the publish rehearsal. The template's `check`, `proofs` and `weekly`
workflows did not run either, because at review a repository existed for only eight of these crates:
`file_allocation_table`, `non_volatile_memory_express`, `generational_table`, `e1000e`,
`designware_mobile_storage`, `extensible_host_controller_interface`, `designware_ethernet` and
`universal_serial_bus_host`. The stranger record lives in the crate repository, in
`docs/stranger-test.md`. The `file_allocation_table` package is the exception: it ran the README's commands in a scratch copy and `cargo-semver-checks`
against itself.

## What is the same for all of them

- Version. Every manifest says `0.1.0`, edition 2024, `rust-version = "1.88"`, license
  `MIT OR Apache-2.0` unless a package says otherwise. The first version is `0.1.0`; a crate's
  tag and nife's pin are live facts, which `script/first-publish` reads for each crate whose
  first-publish appendix journey 5's steps table links.
- Publish flag. At review every manifest carries `publish = false`, and
  `crates/publish-allowlist.txt` lists no crate; the caller of the template sets
  `allow-unpublished` until the architect approves a publication. Whether a crate has published
  is a live fact too, read the same way.
- Dependencies in nife. At review every consumer reaches these crates by a path dependency with a
  `version` key (the packet's dependents tables list the manifests), except `generational_table`,
  reached by `git` and `rev`. Each move converts every consumer's line to the form §305 (git
  dependencies on `nifeos/*` only) rules: a release tag, or `rev` while the crate has no release
  tag.
- Unsafe. No crate has an `unsafe` site except `counter_frequency_contract`, whose reader names a
  raw address. Each other crate is pure computation behind a caller's volatile accesses.
- Template status. [Milestone 887 (crate repositories share one CI template)](../design/roadmap/0887-crate-repositories-share-one-ci-template.md)
  stands built: the template's workflows, the allowlist lint and the `crates-io` environment exist and a
  canary repository adopts each release. What a crate gets at its move is that template. The local
  stand-in for the template's `standalone` job is `script/crate-standalone`, whose result is in each
  package. No further check can run before a repository exists.
- README readiness. Every README has the sections a stranger looks for: what the crate does, the
  proofs with their harness names, usage, limitations and license. Every other README that names harnesses tells a newcomer how to install Kani. Three
  crates record a stranger test in their repository, and no other has run one.
- References to nife in shipped text. Crate repositories stand alone and do not mention nife, except on a line marked `// wire literal` (a wire literal keeps its bytes; ruled 2026-11-14 UTC).
  Each package lists the mentions that remain, each a small edit for the move lane.
- Harnesses and patches. In every crate, each Kani harness has exactly one falsification patch
  (the packet pairs them), and `script/crate-standalone` ran each patch and saw its harness fail.
- Parameter names. A parameter name is no part of a Rust signature's compatibility, so the
  maintainer rules a package's parameter names provisionally, pending the architect, and no caller
  changes.
- Units in names. The rule of 2026-11-03 spells every unit out (`_HERTZ`, not `_HZ`). A release
  review re-opens a name ratified before a later rule.

## The packages

One file each, in `notes/crate-reviews/`. The step is journey 5's. Each row links the one record of
the crate's state. A contract crate links its fold milestone, or milestone 1017 (the contract crates
leave in this order) where it has none. Any other crate links its first-publish appendix, or its
outside review where it has no appendix. The table restates no tag, commit or pin.
`script/first-publish` reads those live for each crate whose first-publish appendix journey 5's steps
table links.

| crate | step | record |
|---|---|---|
| [`file_allocation_table`](crate-reviews/file-allocation-table.md) | 2 | [its first publish](../design/roadmap/1061-file-allocation-table-outside-review/first-publish.md) |
| [`extensible_host_controller_interface`](crate-reviews/extensible-host-controller-interface.md) | 3 | [its first publish](../design/roadmap/1060-extensible-host-controller-interface-outside-review/first-publish.md) |
| [`universal_serial_bus_host`](crate-reviews/universal-serial-bus.md) | 3 | [its first publish](../design/roadmap/1111-usb-outside-review/first-publish.md) |
| [`generational_table`](crate-reviews/generational-table.md) | 4 | [its first publish](../design/roadmap/1048-generational-table-outside-review/first-publish.md) |
| [`non_volatile_memory_express`](crate-reviews/non-volatile-memory-express.md) | 5 | [its first publish](../design/roadmap/1058-non-volatile-memory-express-outside-review/first-publish.md) |
| [`grant_plan`](crate-reviews/grant-plan.md) | 5 | [its first publish](../design/roadmap/1094-grant-plan-outside-review/first-publish.md) |
| [`grant_contract`](crate-reviews/grant-contract.md) | contract | [its fold milestone](../design/roadmap/1156-grant-contract-release-review.md) |
| [`domain_name_system`](crate-reviews/domain-name-system.md) | 5 | [its first publish](../design/roadmap/1087-domain-name-system-outside-review/first-publish.md) |
| [`interfaces_note`](crate-reviews/interfaces-note.md) | 3 | [its fold milestone](../design/roadmap/1152-interfaces-note-release-review.md) |
| [`static_elf`](crate-reviews/static-elf.md) | kernel | [its first publish](../design/roadmap/1088-elf-outside-review/first-publish.md) |
| [`e1000e`](crate-reviews/e1000e.md) | 6 | [its first publish](../design/roadmap/1057-e1000e-outside-review/first-publish.md) |
| [`designware_ethernet`](crate-reviews/designware-ethernet.md) | 7 | [its first publish](../design/roadmap/1074-designware-ethernet-outside-review/first-publish.md) |
| [`designware_mobile_storage`](crate-reviews/designware-mobile-storage.md) | 8 | [its first publish](../design/roadmap/1050-designware-mobile-storage-outside-review/first-publish.md) |
| [`jh7110_clock_and_reset`](crate-reviews/jh7110-clock-and-reset.md) | 10 | [its first publish](../design/roadmap/1072-jh7110-clock-and-reset-outside-review/first-publish.md) |
| [`jh7110_watchdog`](crate-reviews/jh7110-watchdog.md) | 33 | [its first publish](../design/roadmap/1322-jh7110-watchdog-outside-review/first-publish.md) |
| [`jh7110_clock_and_reset_devices`](crate-reviews/jh7110-clock-and-reset-devices.md) | 34 | [its first publish](../design/roadmap/1330-jh7110-clock-and-reset-devices-outside-review/first-publish.md) |
| [`jh7110_audio_output`](crate-reviews/jh7110-audio-output.md) | 36 | [its first publish](../design/roadmap/1321-jh7110-audio-output-outside-review/first-publish.md) |
| [`block_roster_contract`](crate-reviews/block-roster-contract.md) | contract | [its fold milestone](../design/roadmap/1158-block-roster-contract-release-review.md) |
| [`capability_manifest_note`](crate-reviews/capability-manifest-note.md) | contract | [the contract crates' order](../design/roadmap/1017-the-contract-crates-leave-in-this-order.md) |
| [`counter_frequency_contract`](crate-reviews/counter-frequency-contract.md) | contract | [its fold milestone](../design/roadmap/1161-counter-frequency-contract-release-review.md) |
| [`entropy_contract`](crate-reviews/entropy-contract.md) | contract | [its fold milestone](../design/roadmap/1162-entropy-contract-release-review.md) |
| [`clock_contract`](crate-reviews/clock-contract.md) | contract | [its fold milestone](../design/roadmap/1160-clock-contract-release-review.md) |
| [`pci_configuration_space`](crate-reviews/pci-configuration-space.md) | 9 | [its first publish](../design/roadmap/1105-pci-outside-review/first-publish.md) |
| [`page_tables`](crate-reviews/page-tables.md) | milestone 1104 (`paging`: what an outside maintainer would fix before the move) | [its first publish](../design/roadmap/1104-paging-outside-review/first-publish.md) |
| [`subtree_scope`](crate-reviews/subtree-scope.md) | step 9 | [its first publish](../design/roadmap/1110-subtree-scope-outside-review/first-publish.md) |
| [`network_time_protocol`](crate-reviews/network-time-protocol.md) | 1102 | [its first publish](../design/roadmap/1102-network-time-protocol-outside-review/first-publish.md) |
| [`intrusive_queue`](crate-reviews/intrusive-queue.md) | 10 | [its first publish](../design/roadmap/1097-intrusive-queue-outside-review/first-publish.md) |
| [`current_cpu_contract`](crate-reviews/current-cpu-contract.md) | contract | [the contract crates' order](../design/roadmap/1017-the-contract-crates-leave-in-this-order.md) |
| [`domain_name_resolution_contract`](crate-reviews/domain-name-resolution-contract.md) | 6 | [the contract crates' order](../design/roadmap/1017-the-contract-crates-leave-in-this-order.md) |
| [`socket_contract`](crate-reviews/socket-contract.md) | contract | [the contract crates' order](../design/roadmap/1017-the-contract-crates-leave-in-this-order.md) |
| [`machine_statistics_contract`](crate-reviews/machine-statistics-contract.md) | contract | [the contract crates' order](../design/roadmap/1017-the-contract-crates-leave-in-this-order.md) |
| [`address_space_layout`](crate-reviews/address-space-layout.md) | 3 | [its fold milestone](../design/roadmap/1153-address-space-layout-release-review.md) |
| [`user_mode_runtime`](crate-reviews/user-mode-runtime.md) | 3 | [its outside review](../design/roadmap/1112-user-mode-runtime-outside-review.md) |
| [`memory_region_heap`](crate-reviews/memory-region-heap.md) | 9 | [its outside review](../design/roadmap/1100-memory-region-heap-outside-review.md) |
| [`environment_contract`](crate-reviews/environment-contract.md) | contract | [its fold milestone](../design/roadmap/1163-environment-contract-release-review.md) |
| [`page_frames`](crate-reviews/page-frames.md) | kernel | [its first publish](../design/roadmap/1103-page-frames-outside-review/first-publish.md) |
| [`inter_process_communication`](crate-reviews/inter-process-communication.md) | - | [its outside review](../design/roadmap/1095-inter-process-communication-outside-review.md) |
| [`globally_unique_id_partition_table`](crate-reviews/globally-unique-id-partition-table.md) | 2 | [its first publish](../design/roadmap/1093-globally-unique-id-partition-table-outside-review/first-publish.md) |
| [`byte_glob`](crate-reviews/byte-glob.md) | contract | [its first publish](../design/roadmap/1092-glob-outside-review/first-publish.md) |
| [`device_tree_blob`](crate-reviews/device-tree-blob.md) | 4 | [its first publish](../design/roadmap/1085-device-tree-blob-outside-review/first-publish.md) |
| [`test_and_set_lock`](crate-reviews/test-and-set-lock.md) | 1109 | [its first publish](../design/roadmap/1109-spin-lock-outside-review/first-publish.md) |
| [`boot_ladder`](crate-reviews/boot-ladder.md) | 1078 | [its first publish](../design/roadmap/1078-boot-ladder-outside-review/first-publish.md) |
| [`capability_table`](crate-reviews/capability-table.md) | kernel | [its first publish](../design/roadmap/1081-capability-outside-review/first-publish.md) |
| [`file_system_contract`](crate-reviews/filesystem-contract.md) | 2 | [its fold milestone](../design/roadmap/1164-file-system-contract-release-review.md) |
| [`file_system_fixture`](crate-reviews/filesystem-fixture.md) | - | [its outside review](../design/roadmap/1329-file-system-fixture-outside-review.md) |
| [`byte_sink_contract`](crate-reviews/byte-sink-contract.md) | contract | [its fold milestone](../design/roadmap/1159-byte-sink-contract-release-review.md) |
| [`line_editor`](crate-reviews/line-editor.md) | 1098 | [its first publish](../design/roadmap/1098-line-editor-outside-review/first-publish.md) |
| [`terminal_contract`](crate-reviews/terminal-contract.md) | contract | [its fold milestone](../design/roadmap/1165-terminal-contract-release-review.md) |
| [`moho_abi`](crate-reviews/moho-abi.md) | contract | [its outside review](../design/roadmap/1075-abi-outside-review.md) |
| [`nifefs`](crate-reviews/nifefs.md) | - | [its outside review](../design/roadmap/1327-nifefs-outside-review.md) |
| [`master_boot_record`](crate-reviews/master-boot-record.md) | 2 | [its first publish](../design/roadmap/1326-master-boot-record-outside-review/first-publish.md) |
| [`sha256_digest`](crate-reviews/sha256-digest.md) | - | [its first publish](../design/roadmap/1328-sha256-digest-outside-review/first-publish.md) |
| [`measured_boot`](crate-reviews/measured-boot.md) | - | [its outside review](../design/roadmap/1331-measured-boot-outside-review.md) |
