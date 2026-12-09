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
project does. Until it publishes, nife takes it as a git dependency pinned by revision with its
version requirement stated, such as `{ git = "https://github.com/partsfoundry/<crate>", rev =
"<commit>", version = "0.1.0-pre.2" }` (ruled 2026-11-01 (UTC)). The revision is the commit of a
tag whose manifest carries that version. The tag is a label and the semver baseline, never what
Cargo follows. Each cleared crate takes `v0.1.0-pre.1` once its move check passes and its release
dry run is green, then a later pre-release tag when its `main` moves on. The plain `v0.1.0` is kept
for the crates.io release. How a consumer's revision follows a producer's release is a
[proposal](../roadmap/1011-a-producer-release-moves-each-consumers-pin.md).

The journey covers every crate that something outside nife could consume (ruled 2026-11-01
(UTC), recorded in milestone 857). Every move goes bottom-up, and the architect reads each crate by
hand before it moves. A crate's first publish depends on its own readiness alone, under the four
conditions of [the first-publish note](../../notes/first-publish.md), and each first publish
still needs the architect's go. The fourth condition is the soak, which ends when its
[five end conditions](../../notes/crate-move.md#the-soaks-five-end-conditions) hold: 1, 2, 3, 4,
5a, 5b and 5c. A lane reads the next unbuilt step from the table.

## Contract crates fold into `moho_abi`

Ruled 2026-12-01 (UTC), under ruling 03b of
[milestone 1129's contract layout](../roadmap/1129-crate-interfaces-best-in-class/contract-layout.md#03b-where-the-contracts-live):
the eleven contract crates fold into `nifeos/moho_abi` as modules, and none publishes on its own.
For this journey, ruled 2026-12-01 (UTC):

- A contract crate's step has one end condition, the fold. It is done when the crate is a module
  of `nifeos/moho_abi` that keeps its own `INTERFACE_ID` and `VERSION`, its `partsfoundry`
  repository is retired, and nife takes it from `moho_abi`.
- Its next action is the fold, which waits until rulings 03c to 03e are ruled and built in that
  crate. The soak in `partsfoundry` and its five end conditions no longer apply to these crates.
- Publishing `moho_abi` is outside these steps and needs its own go.
- `boot_ladder`, `grant_plan` and `file_system_fixture` go back to nife unpublished, so they have no
  row here. `address_space_layout` has already folded, as `moho_abi::layout`.

## The steps

Facts read 2026-12-09 (UTC): tags from each repository, pins from nife's `main` at `1d9de7a`, and
crates.io from its API. Condition 1 holds for every crate in partsfoundry: no nife manifest names one
by path, and nife's `ci.yml` passed at `1d9de7a`. A 5b result names the commit it ran against; where
a repository's `main` has moved since, the row says what changed. A row marked *provisional* is
placed by the maintainer, not by a ruling. No crate below is on crates.io unless its row says so.

| step | milestone | decision | what this step needs |
|---|---|---|---|
| 1 | 887 | | Built. The shared template, the allowlist lint that keeps `publish = false` the default, the `crate-maintainers` team as the crates.io owner, and trusted publishing, with each release waiting in the `crates-io` environment for calef. The template holds the scoped-token first publish and the semver baseline against the newest tag |
| 2 | 813 | | Done. `file_allocation_table` 0.1.0 is on crates.io, built from tag `v0.1.0` (`c50e412`). nife's `components` and `xtask` require `"0.1.0"` from crates.io, with the registry checksum in `Cargo.lock`. The trusted publisher is bound and the first-publish token is deleted |
| 3 | 820 | | `extensible_host_controller_interface`, which publishes with step 14. Tag `v0.1.0-pre.7` (`d58cca3`, release dry run green), manifest `0.1.0-pre.7`; nife pins the tag's commit (nifeos/nife#4569), and `main` is at `ab29a07`. Soak: every condition holds. For 5b, `cargo semver-checks --baseline-rev v0.1.0-pre.7 --release-type minor` passes 202 checks against `main` at `ab29a07`, and no check fails. Next: the remaining hardware checks of milestone 1060 (`extensible_host_controller_interface`: the outside review's findings land before its first release), those not presented on 2026-12-02 (UTC) |
| 4 | 1033 | | Done. `generational_table` 0.1.0 is on crates.io, built from tag `v0.1.0` (`8f85f90`). nife's `kernel` and `memory_regions` require `"0.1.0"` from crates.io, with the registry checksum in `Cargo.lock`. 0.2.0 is on crates.io (the handle is a key, partsfoundry/generational_table#42; tag `v0.2.0` at `b885c2a`), and nife requires `"0.2.0"` since the merge commit `nifeos/nife@7429f42fe5e108c9b5f88d54d7d484cd29b14090`. 0.2.1 is on crates.io too (`drain` and `extract_if`, partsfoundry/generational_table#44; tag `v0.2.1` at `454e2b4`, which `main` holds); nife still requires `"0.2.0"` |
| 5 | 814 | | `non_volatile_memory_express`. Tag `v0.1.0-pre.7` (`278492e`, release run [47195052003](https://github.com/partsfoundry/non_volatile_memory_express/actions/runs/47195052003)), manifest `0.1.0-pre.7`; every name spells id as id. nife pins the tag's commit (nifeos/nife#4497). Soak: 1, 2, 3, 4, 5a, 5b and 5c hold. For 5b, `cargo semver-checks --baseline-rev v0.1.0-pre.7 --release-type minor` passes 202 checks against `main` at `278492e`, and no check fails, the tag's own commit; `main` is at `a080f35`, two commits past it that change only workflow files. Next: the names round of milestone 1149 (`non_volatile_memory_express`: the release review's findings), held until work on the first publish starts |
| 6 | 815 | | `e1000e_ethernet`, the name decision 0333 gives `e1000e`, at `partsfoundry/e1000e_ethernet`. Tag `v0.1.0-pre.7` (`485b65f`), manifest `0.1.0-pre.7`; every name spells id as id. nife pins the tag's commit (nifeos/nife#4497). Soak: every condition holds but 5c. For 5b, `cargo semver-checks --baseline-rev v0.1.0-pre.7 --release-type minor` passes 202 checks against `main` at `485b65f`, and no check fails, the tag's own commit. 5c stays open because milestones 1145 (`e1000e`: the release review's findings) and 1201 (the shared network-driver pieces) keep it open. 1201's doors are ruled: the move makes `LinkReport` `{ NotChecked, Checked(Link) }` over the shared link crate and takes `LinkSpeed` out of the interface. That crate's repository exists, `partsfoundry/ethernet_link_state`: its first version (`Link`, `Up`, `MegabitsPerSecond` and `Duplex`) is PR #1, merged 2026-12-09 (UTC), and PR #2 prepares its `0.1.0-pre.1`, open. The move of this crate onto it is partsfoundry/e1000e_ethernet#73, a draft. `main` is at `10382ed`, past the tag by workflow files and two fuzz targets. Next: measure the receive tail write of 1057's P2-4, settle the open findings of 1145, and land #73 once the link crate has its tag; the PHY crate of 1201 has no repository yet |
| 7 | 816 | | `designware_ethernet_quality_of_service`, the name decision 0333 gives `designware_ethernet`. Tag `v0.1.0-pre.4` (`d45568e`), manifest `0.1.0-pre.4`. nife pins the tag's commit. Soak: every condition holds but 5c, which milestone 1201 (the shared network-driver pieces) keeps open. P2-2 and P2-5 of milestone 1147 (`designware_ethernet`: the release review's findings) carry provisional rulings: each waits past 0.1.0 as an addition. Next: milestone 1201, whose doors are ruled: `mac_configuration` and `start` take the shared `Up` and refuse a link the MAC cannot run with `UnsupportedLink`, and the crate's own `Link` and `LinkSpeed` leave its interface. The shared link crate's repository exists, `partsfoundry/ethernet_link_state` (its first version, PR #1, merged 2026-12-09 (UTC); PR #2 prepares its `0.1.0-pre.1`, open), and the move of this crate onto it is partsfoundry/designware_ethernet_quality_of_service#43, a draft. `main` is at `f132c53`, past the tag by workflow files and a link-decode change that reads the gigabit registers only on a device that reports them (#42). The PHY crate of 1201 has no repository yet |
| 8 | 817 | | `designware_mobile_storage`. Tag `v0.1.0-pre.7` (`6d49d7b`), manifest `0.1.0-pre.7`; every name spells id as id, and every public name stands ratified. Its release dry run ([47198600465](https://github.com/partsfoundry/designware_mobile_storage/actions/runs/47198600465)) passed. nife pins the tag's commit (nifeos/nife#4497). Soak: every condition holds. For 5b, `cargo semver-checks --baseline-rev v0.1.0-pre.7 --release-type minor` passes 202 checks against `main` at `ceb3226`, and no check fails; `main` is at `0cc4074`, past that commit by workflow and mutation-exemption files only. 1142's open interface findings carry provisional rulings that defer each past 0.1.0 as an addition. The publish also waits on the board run of milestone 1050 (`designware_mobile_storage`: the outside review's findings land before its first release) |
| 9 | 818 | | `jh7110_entropy`, the soak pilot. Tag `v0.3.0-pre.3` (`af8cd17`), manifest `0.3.0-pre.3`; nife pins `f0cd1be`, a later commit whose manifest still reads `0.3.0-pre.3`. Every soak condition holds. Next: close the outside review of milestone 1049 (`jh7110_entropy` is ready to publish: the release review's findings). Milestone 1035 (a crate names the version that ran on hardware) decides which version its README may say ran on a VisionFive 2 |
| 10 | 819 | | `jh7110_clock_and_reset`. Tag `v0.1.0-pre.3` (`627cf09`, release dry run [48107513392](https://github.com/partsfoundry/jh7110_clock_and_reset/actions/runs/48107513392) green, tag run [48107669012](https://github.com/partsfoundry/jh7110_clock_and_reset/actions/runs/48107669012)), manifest `0.1.0-pre.3`; it carries the sealed `DeviceProperties` (partsfoundry/jh7110_clock_and_reset#21) and the bring-up walk (#23). nife pins the tag's commit (nifeos/nife#4601). Soak: every condition holds. For 5b, `cargo semver-checks --baseline-rev v0.1.0-pre.3 --release-type minor` passes 202 checks against `main` at `627cf09`, the tag's own commit, and no check fails. Every ruled door of milestone 1212 (`jh7110_clock_and_reset`: the release review's findings) is built; its P2-1, P2-2, P2-4 and P2-5 wait past 0.1.0 as additions, a provisional ruling of the maintainer on 2026-12-08 (UTC), accepted. The names round for the names 1212's changes added is partsfoundry/jh7110_clock_and_reset#26 (the `Domain` accessors and counts, `BringUpError::step_index`, `error` and `into_error`, `maximum_polls`, the duplicate GMAC0 transmit parent constant, and the `_count` fields of `Error`; rulings of 2026-12-09 UTC, the first three ratified and the rest provisional). It is merged (2026-12-09 03:10 UTC, `c9f57ab`), and `main`'s manifest reads `0.1.0-pre.4`. No `v0.1.0-pre.4` tag exists yet, and nife still pins `v0.1.0-pre.3`'s commit. Next: the pre.4 tag after a green release dry run, the nife pin bump, then the publish go |
| 11 | 1158 | | Contract: `block_roster_contract`. Folded as `moho_abi::block_roster` at `nifeos/moho_abi@d8ec566`, keeping id 5, with rulings 03a, 03c and 03e built; nife takes the module from `moho_abi` since `nifeos/nife@b44c72f` (nifeos/nife#4355) and no longer pins the crate. End condition: the fold into `moho_abi`. The repository `partsfoundry/block_roster_contract` is archived |
| 12 | 1162 | | Contract: `entropy_contract`. Folded as `moho_abi::entropy` at `nifeos/moho_abi@41804f7`, keeping id 12, with rulings 03a and 03c to 03e built, and takes `OPERATION_SHIFT` from the crate root (nifeos/moho_abi#36); nife takes the module from `moho_abi` since `nifeos/nife@f58b071` (nifeos/nife#4496) and no longer pins the crate. End condition: the fold into `moho_abi`. The repository `partsfoundry/entropy_contract` is archived |
| 13 | 1161 | | Contract: `counter_frequency_contract`. Folded as `moho_abi::counter_frequency` at `nifeos/moho_abi@7d2fb63`, keeping id 9, with rulings 03a and 03e built; nife takes the module from `moho_abi` since `nifeos/nife@572ccbe` (nifeos/nife#4498) and no longer pins the crate. End condition: the fold into `moho_abi`. The repository `partsfoundry/counter_frequency_contract` is archived |
| 14 | 857 | | `universal_serial_bus_host`, the USB host crate that publishes on its own, second in the ruled order, before step 3 (ruled 2026-12-07 UTC). Tag `v0.1.0-pre.2` (`f8c4194`), manifest `0.1.0-pre.2`, the commit `main` holds; `v0.1.0-pre.1` is `60e9e5e`. nife pins the tag's commit under the package's name (nifeos/nife#4538). P1-11, P1-13 and P2-10 of 1148 are built as additions (partsfoundry/universal_serial_bus_host#54, in the tag), D13 takes a `BusAddress` and D14 keeps `EnumerationProgress` exhaustive (both ruled 2026-12-08 UTC). Soak: every condition holds. For 5b, `cargo semver-checks --baseline-rev v0.1.0-pre.2 --release-type minor` passes 202 checks against `main` at `f8c4194`, and no check fails, the tag's own commit. `main` is at `7cc747d`, 18 commits past the tag: decoded structs take private fields read through accessors (#58, ruled 2026-12-07 UTC), and the shared workflows move to v16 (#59). The last step before the publish go is the README, partsfoundry/universal_serial_bus_host#61 (links valid on docs.rs, and when to use another crate): open, ready, with auto-merge armed 2026-12-09 00:29 UTC and not yet merged |
| 15 | 857 | | `static_elf`, the release order's `elf`. Tag `v0.1.0-pre.1` (`ae5b40a`, release dry run green), manifest `0.1.0-pre.1`; nife pins the tag's commit (nifeos/nife#4569). Soak: every condition holds. For 5b, `cargo semver-checks --baseline-rev v0.1.0-pre.1 --release-type minor` passes 202 checks against `main` at `0a6b1e4`, and no check fails; `main` is at `d11bd68`, past that commit by `.gitignore` only. Next: the first publish, which waits its turn in the ruled order |
| 16 | 857 | | `device_tree_blob`. Tag `v0.1.0-pre.2` (`f6b5b85`), manifest `0.1.0-pre.2`, the commit `main` holds; nife pins that tag's commit. It carries the PCI `ranges` decoder (row 23); `v0.1.0-pre.1` is `3b07534`. Soak: every condition holds; `Region::start` stays `u64` by a provisional ruling that milestone 1194 (MMIO register addresses stop being bare `u64`) records. Next: the first publish, which waits its turn in the ruled order |
| 17 | 857 | | `byte_glob`. Tag `v0.1.0-pre.2` (`50817b4`), manifest `0.1.0-pre.2`; nife pins that tag's commit. Soak: every condition holds; for 5a, every nife manifest pins tag `v0.1.0-pre.2`'s commit, `50817b4`. Next: the first publish, which waits its turn in the ruled order |
| 18 | 857 | | `domain_name_stub_resolver`, the release order's `domain_name_system`. Tag `v0.1.0-pre.4` (`cea54e8`), manifest `0.1.0-pre.4`. The names are ratified. nife pins that tag's commit. Soak: 1, 2, 3, 5a, 5b and 5c hold; 4 is open. A stranger run on `main` at `703d33e`, in a folder holding only one clone, passed every step (tests, documentation, bare-metal builds, seven of seven Kani harnesses, one falsification, the minimum Rust version and the fuzz target) and left seven findings against the README; [partsfoundry/domain_name_stub_resolver#32](https://github.com/partsfoundry/domain_name_stub_resolver/pull/32) fixed the seven findings, and `main` is at `cb6e029`, past the tag (`95c0db2` is the fix; the later commits are workflow and `.gitignore` files). The appendix is not recorded: [#31](https://github.com/partsfoundry/domain_name_stub_resolver/pull/31) closed unmerged, because its findings no longer hold. A later stranger run can record a fresh one against `main`. Not published (ruled 2026-12-04 UTC): nife keeps the crate; [why nife keeps the stub resolver](#why-nife-keeps-the-stub-resolver) weighs the `domain` crate against it. Next: nothing toward a publish |
| 20 | 857 | | *Provisional.* `intrusive_queue`. Tag `v0.1.0-pre.1` (`6a844eb`), manifest `0.1.0-pre.1`, and nife pins that tag's commit. Every soak condition holds. Not published (ruled 2026-12-09 UTC): [the decision](../roadmap/1097-intrusive-queue-outside-review/first-publish.md#the-publish-decision) says why and what reopens it. Next: nothing until it reopens |
| 21 | 857 | | *Provisional.* `line_editor`. Tag `v0.1.0-pre.1` (`5bbee66`), manifest `0.1.0-pre.1`. nife pins that tag's commit. Every soak condition holds. Not published now (ruled 2026-12-04 UTC): [the decision](../roadmap/1098-line-editor-outside-review/first-publish.md#the-publish-decision) says why and what reopens it. Next: nothing until it reopens |
| 22 | 857 | | *Provisional.* `capability_table`. Tag `v0.1.0-pre.2` (`c7417e5`), manifest `0.1.0-pre.2`; nife pins that tag's commit. Every soak condition holds. `main` is at `07b3f85`, past the tag by the names that stand (the provisional note of `Key`, `StaleKey` and `Iter` removed, #24), the README and workflow files. Next: settle P2-3 of milestone 1151 (`capability_table`: the release review's findings), in flight as partsfoundry/capability_table#27 ("Lend a capability by reference; bound only delegate and derive", `0.1.0-pre.3`): open, not armed |
| 23 | 857 | | *Provisional.* `pci_configuration_space`. Tag `v0.1.0-pre.1` (`a83bde2`, release dry run green), manifest `0.1.0-pre.1`; nife pins the tag's commit (nifeos/nife#4569). Soak: every condition holds. For 5b, `cargo semver-checks --baseline-rev v0.1.0-pre.1 --release-type minor` passes 202 checks against `main` at `c5e74d0`, and no check fails. The open items of milestone 1211 (`pci_configuration_space`: the release review's findings) are additions. D9 is ruled B (2026-12-07 UTC) and built: `device_tree_blob` decodes a PCI host bridge's `ranges` into `PciRange` windows (partsfoundry/device_tree_blob#19, `2273b0c`, with #20 and #22, tagged `v0.1.0-pre.2`), and `memory_window_32_bit` has left this crate. P2-1 (the extended capability list) and P2-3 (a simulated configuration space) are built (partsfoundry/pci_configuration_space#19); `main` is at `9a360ae` and its manifest reads `0.1.0-pre.2`, with no tag yet. Next: settle the remaining P2 items of 1211 |
| 24 | 200 | | *Provisional.* `memory_address_kinds`, which `moho_abi` and the driver crates take. No tag, manifest `0.1.0`; nife pins an untagged commit, `15bc377`. Soak: 1 holds; it has no weekly run and no stranger test yet. Next: milestone 200 (a virtual address and a physical address stop being the same type), then a weekly run, a stranger test and a first tag |
| 25 | 1160 | | Contract: `clock_contract`. Folded as `moho_abi::clock` at `nifeos/moho_abi@970fd07`, keeping id 8, with rulings 03a and 03c to 03e built, and takes `OPERATION_SHIFT` from the crate root (nifeos/moho_abi#36 defined it there once; nifeos/nife#4537 takes it from there); nife takes the module from `moho_abi` since `nifeos/nife@5bad125` (nifeos/nife#4386) and no longer pins the crate. End condition: the fold into `moho_abi`. The repository `partsfoundry/clock_contract` is archived |
| 26 | 1164 | | Contract: `file_system_contract`. Folded as `moho_abi::block` and `moho_abi::file_system` at `nifeos/moho_abi@507eaa0`, keeping ids 14 and 15, with rulings 03a and 03c to 03e built; `file_system_fixture` is back in nife, unpublished. nife still pins the crate at an untagged commit, `bbb23be`. End condition: the fold into `moho_abi`. Next: nifeos/nife#4563 moves nife onto the two modules and drops the pin, then the repository is archived. Opcode 0 is free in the crate (its verb table runs from `OPEN`, 1, to `NARROW`). The reservation of operation 0 in every message contract (proposal [every message contract answers which versions it serves](../roadmap/proposals/every-message-contract-answers-which-versions-it-serves.md), merged in record#491) lands in the `file_system` module of `moho_abi` (nifeos/moho_abi#49, open), so the fold takes it from `moho_abi` |
| 27 | 1152 | | Contract: `interfaces_note`. Folded as `moho_abi::interfaces_note` at `nifeos/moho_abi@b710d59`, keeping id 21, with rulings 03a and 03e built; 03c and 03d do not apply, since the note carries no operation and no reply. nife takes the module from `moho_abi` since `nifeos/nife@61a5991` (nifeos/nife#4573) and no longer pins the crate. End condition: the fold into `moho_abi`. The repository `partsfoundry/interfaces_note` is archived |
| 28 | 1159 | | Contract: `byte_sink_contract`. Folded as `moho_abi::byte_sink` at `nifeos/moho_abi@303585e`, keeping id 6, and takes `OPERATION_SHIFT` from the crate root; nife takes the module from `moho_abi` since `nifeos/nife@a76f674` (nifeos/nife#4382) and no longer pins the crate. End condition: the fold into `moho_abi`. The repository `partsfoundry/byte_sink_contract` is archived |
| 29 | 1157 | | Contract: `program_argument_contract`. Folded as `moho_abi::program_argument` at `nifeos/moho_abi@68154c8`, keeping id 18; nife takes the module from `moho_abi` since `nifeos/nife@8b055f3` (nifeos/nife#4345) and no longer pins the crate. End condition: the fold into `moho_abi`. The repository `partsfoundry/program_argument_contract` is archived |
| 30 | 1156 | | *Provisional.* Contract: `grant_contract`. Folded as `moho_abi::grant` at `nifeos/moho_abi@462a80f`, keeping id 17; nife takes the module from `moho_abi` since `nifeos/nife@18dd244` (nifeos/nife#4494) and no longer pins the crate. End condition: the fold into `moho_abi`. The repository `partsfoundry/grant_contract` is archived |
| 31 | 1163 | | Contract: `environment_contract`. Folded as `moho_abi::environment` at `nifeos/moho_abi@141fe26`, keeping id 13, with rulings 03a, 03c and 03e built; nife takes the module from `moho_abi` since `nifeos/nife@8eff3c7` (nifeos/nife#4368) and no longer pins the crate. End condition: the fold into `moho_abi`. The repository `partsfoundry/environment_contract` is archived |
| 32 | 1165 | | *Provisional.* Contract: `terminal_contract`. Folded as `moho_abi::terminal` at `nifeos/moho_abi@66697fd`, keeping id 25, with rulings 03a and 03c to 03e built, and takes `OPERATION_SHIFT` from the crate root. nife still pins the crate at an untagged commit, `a392744`. End condition: the fold into `moho_abi`. Next: nifeos/nife#4576, which waits for nifeos/nife#4563, moves nife onto the module and drops the pin, then the repository is archived. Opcode 0 is free in the crate (its operations start at `WRITE`, 1). The reservation of operation 0 (the proposal named under row 26) lands in the `terminal` module of `moho_abi` (nifeos/moho_abi#49, open), so the fold takes it from `moho_abi` |

Where nife pins a commit that is not a tag's, the next step is a pre-release tag on that `main`,
then a pull request that moves nife's pins to the tagged commit and cites it as
`partsfoundry/<repository>@<commit>`.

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
as its own; `boot_ladder`, `grant_plan` and `file_system_fixture`, which return to nife;
`address_space_layout`, already folded; `subtree_scope`, which transferred from `partsfoundry` to
`nifeos` on 2026-12-08 (UTC) and stays there because it holds nife's file servers' path-walk rules
(nife pins it at `02115e8`); and `moho_abi` itself, a `nifeos` crate whose publish needs its own go.
Nor do the crates useful only to nife or its sibling capability monokernel, which stay in
`nifeos` (ruled 2026-12-08 UTC; milestone 1017's "Where a crate goes" states the rule):
`user_mode_runtime` leaves as `nifeos/user_mode_runtime`, and the `ext4` package's crates leave as
`nifeos/ext4`. A step number names its row and is not reused, so the table has no step 19.

## Why nife keeps the stub resolver

Ruled 2026-12-04 (UTC): `domain_name_stub_resolver` does not publish, and nife keeps it. nife's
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
