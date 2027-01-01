---
status: BUILT
raised: 2026-12-17
built: 2026-12-26
delivered_by: partsfoundry/master_boot_record#1, partsfoundry/master_boot_record#25, nifeos/nife#5056
milestone_dependencies: 1017
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1326. `master_boot_record`: what an outside maintainer would fix before the move

Raised by a read-only outside review of `master_boot_record`, as a stranger meeting it would,
before the crate leaves nife at step 2 of [milestone 1017 (the contract crates leave in this
order)](1017-the-contract-crates-leave-in-this-order.md), under the provisional maintainer ruling
in [nifeos/nife#5014](https://github.com/nifeos/nife/issues/5014). The review uses
[the review package](../../notes/crate-reviews/master-boot-record.md) as its baseline and ratifies
nothing. It lists what the fix pull request and the move change, graded P0 to P2, and the two
decisions for the architect. The number is provisional.

Reuse: the template `partsfoundry/crate-workflows` at v33 (`1d2ff66281e0`) and v34
(`cc7b36fa1475`), its scaffold and `standalone.py`, the crate's three Kani harnesses and their
patches, and nife's `script/crate-move` dry run. No new tool.

## Goal

A stranger who finds `master_boot_record` in its own repository can build, test, prove and falsify
it from the README alone. The repository's `check` and `proofs` runs are green for the crate's own
reasons. The crate says one word for each thing: the 512-byte record at offset 0 and the disk's
logical blocks. The architect ratifies every public name, and no shipped text points back into
nife.

## What was checked, and how

- `script/crate-review-packet master_boot_record` gathered the public API, dependencies, harnesses,
  `unsafe` sites and dependents in the package.
- `cargo test -p master_boot_record` ran 10 unit tests and 3 doctests: all pass.
- `script/crate-standalone --no-kani master_boot_record` proved the crate stands alone: the
  manifest, files, citations and the build for the host and the three bare-metal targets on 1.88
  pass. The lane brief keeps heavy proof gates in CI.
- `script/crate-move --dry-run --no-build --into <scratch> master_boot_record` used template v34
  (`cc7b36fa1475`). It copied 15 tracked files, removed `Name:` blocks from 5 files, regenerated
  the 3 patches for `-p1` and found each applies with no offset and no fuzz. It reports 5 findings:
  three passives in `README.md`, `ENTRY_TABLE_OFFSET` in the fuzz target, the package
  service-model kept form, the README badge row, and the `crates/publish-allowlist.txt` path in
  `Cargo.toml`.
- The template's naming gates pass on every public name except the package service-model check.
  `python3 helpers/falsify.py --manifest-path Cargo.toml --check` on the staged tree exits 0 with a
  warning that each patch carries no `Region:` line.
- The crates.io API answered for `master_boot_record` (not found) and for the prior-art crates
  below.
- `partsfoundry/master_boot_record` at `c0eb5cde4a` (template v33, `1d2ff66281e0`) exists with
  `publish = false` and no tag. `check` failed in `supply-chain` and `standalone`, `proofs` failed
  in `falsify plan`, and `tests`, `clippy`, `fmt`, `coverage`, `miri build` and `kani` passed.

Not run: Kani locally (the repository's `kani` job passed at `c0eb5cde4a`), the stranger test, a
mutation run, `cargo-semver-checks`, the publish rehearsal and any hardware run. No check needs
hardware, since every function is pure computation over bytes.

## Prior art

| crate | latest | all-time downloads | recent downloads | shape |
|---|---|---|---|---|
| `mbr` | 0.2.2 | 8,049 | 69 | legacy MBR parser; last updated 2017-07-25 |
| `mbrman` | 0.7.0 | 678,018 | 172,739 | read and manage MBR partition tables |
| `mbr-nostd` | 0.1.0 | 157,549 | 74,975 | `no-std` crate to parse and interact with an MBR |
| `mbr-partition-core` | 0.6.3 | 3,903 | 481 | read-only MBR parser with EBR chains and GPT/VBR comparison |
| `mbrs` | 0.3.1 | 40,172 | 2,257 | MBR parsing, manipulation and binary export |
| `hadris-part` | 3.0.0-rc.4 | 52,696 | 37,385 | partition tables for MBR, GPT and hybrid MBR |
| `pure_mbr` | 1.1.0 | 51 | 4 | parse the master boot record |
| `gptman` | 3.1.1 | 1,084,242 | 189,552 | GPT only, for context |

The descriptions and counts come from the crates.io API on 2026-12-17 (UTC); their proof,
`no_std` and `unsafe` claims: this review leaves them unverified. The verdict:
`master_boot_record` occupies a narrow space beside them. It is `no_std`, has no `unsafe` and no dependency, proves the parse, the
scratch range and the protective check with three Kani harnesses, and adds a protective MBR writer
and validator. The crate name is free on crates.io.

## The items

Each item gives the finding, its evidence, the change, the door and the effort. Effort: XS under an
hour, S half a day, M a day or two. A door is two-way unless it says one-way, and a public name is
one-way only at the first publish.

### P0

1. The new repository's check run is red.
   Finding: on `partsfoundry/master_boot_record` at `c0eb5cde4a`, `check / supply-chain` fails
   because the eleven workflow pins carry no trailing `# v33` comment. `check / standalone` fails
   on a provenance block in `fuzz/Cargo.toml`'s header comment and a section citation in
   `src/record.rs`'s module doc. The repository copy still carries `Name:` blocks in `Cargo.toml`,
   `src/lib.rs`, `src/record.rs`, `src/protective.rs`, `src/verification.rs` and
   `fuzz/Cargo.toml`. The template's helpers at v34 also refuse the README badge row, three
   passives in `README.md`, the package service-model kept form, and `ENTRY_TABLE_OFFSET` in the
   fuzz target.
   Evidence: [partsfoundry/master_boot_record run 50144036308](https://github.com/partsfoundry/master_boot_record/actions/runs/50144036308),
   the `script/crate-move --dry-run` above.
   Change: one pull request in `partsfoundry/master_boot_record` strips every `Name:` block and
   deletes the section citation with its block. It adds the badge row, puts the three passives
   into the active voice, opens the crate root docs with `(master_boot_record, <source>)`, renames
   the fuzz constant to `ENTRY_TABLE_OFFSET_BYTES`, and adds `# v33` to each workflow pin. It
   keeps the template pin at v33 and also takes P1-6 and P1-7.
   Door: two-way. Effort: S.

2. The new repository's proofs run is red.
   Finding: `proofs / falsify plan` fails because each of the three patches carries no `Region:`
   line, and `proofs.yml` sets `require-falsification-regions: true`. `proofs / kani` passed.
   Evidence: [partsfoundry/master_boot_record run 50144036335](https://github.com/partsfoundry/master_boot_record/actions/runs/50144036335),
   the `falsify.py --check` warnings above.
   Change: in the same pull request, move each `Falsification:` record to the head of its harness's
   comment run, then run `python3 helpers/falsify.py --record verification::<harness>` for each of
   the three harnesses. The region headers record the stripped source, so this follows P0-1's
   rewrite. Proofs replay in CI.
   Door: two-way. Effort: XS.

### P1

3. The README does not carry a stranger through build, proof and falsification.
   Finding: the README has the contract, one example, a proof summary, BUGS and the license. It
   lacks the build, test and bare-metal commands, the Kani install before the first `cargo kani`
   mention, the measured proof time and peak memory, the one-harness command, one falsification
   replay example, and the minimum-Rust-version commands. [The template's README shape](https://github.com/partsfoundry/crate-workflows/blob/v34/scaffold/README-crate.md)
   and `docs/stranger-test.md` ask for each. Its BUGS line "the names are provisional" would read
   false after ratification.
   Evidence: `README.md`; the template's `docs/stranger-test.md`.
   Change: rewrite the README to the template's `README-crate.md` shape with measured figures, and
   drop the provisional-names BUGS line. Keep the limits already in BUGS.
   Door: two-way. Effort: S.

4. The API calls the disk's logical block both sector and block.
   Finding: `PartitionEntry::start` (doc "First sector") and `sectors` ("Length in sectors"),
   `scratch_sector_range` and the README use sector; `protective::block_count`,
   `Problem::SizeBlocks` and `Problem`'s Display use block. The entry's start and length words
   hold logical block addresses (LBAs), so on a 4096-byte logical-block disk they count blocks,
   not 512-byte sectors.
   Evidence: `src/record.rs`, `src/protective.rs`, `README.md`; `globally_unique_id_partition_table`
   spells the same unit `logical_block_address` and `block_count`.
   Change: in the crate root docs, README and `PartitionEntry` docs, state that `start`, `sectors`
   and `scratch_sector_range` count the disk's logical blocks (the specification's LBA), and that
   the 512-byte record is a sector. Decision 1 offers the rename alternative.
   Door: two-way for the documentation; one-way at the first publish for a rename. Effort: XS.

5. The mutation exemption is missing from the crate repository.
   Finding: `.github/mutants-exempts` carries no line for the equivalent survivor, and the crate's
   census records 107 tested mutants, 105 caught, 1 missed, 0 timeout and 1 unviable. Triage
   classes `MasterBootRecord::scratch_sector_range`'s `replace < with <=` survivor equivalent:
   at `want == gap` both arms give the same count.
   Evidence: `notes/project-metrics/mutation-census.csv` (2026-12-07),
   `notes/project-metrics/mutation-triage.csv` in nife; `.github/mutants-exempts` in the
   repository.
   Change: add `src/record.rs: replace < with <= in MasterBootRecord::scratch_sector_range` with
   that reason, in the same pull request. The move removes the crate's rows from nife's ledgers.
   Door: two-way. Effort: XS.

6. Shipped text keeps three references to nife's tree.
   Finding: the `Cargo.toml` manifest comment carries a `Name:` note whose marker ends a wrapped
   comment line, so the move's strip misses it and it names `designware_mobile_storage`. The
   `publish = false` comment cites `crates/publish-allowlist.txt`. The `fuzz/Cargo.toml` header
   speaks of the top-level `fuzz/` and the root `Cargo.toml`.
   Evidence: `Cargo.toml`, `fuzz/Cargo.toml`; the dry run's staged tree.
   Change: delete the wrapped name note and the allowlist path, and rewrite the fuzz comment to
   stand alone. In the same pull request.
   Door: two-way. Effort: XS.

7. The fuzz caller does not opt into public crash inputs.
   Finding: `.github/workflows/fuzz.yml` sets `public-crash-inputs: false`, while the crate has
   `#![forbid(unsafe_code)]` and no `unsafe` site. [The crate-move runbook](../../notes/crate-move.md)
   sets `true` only for a crate without `unsafe`, and the dry run missed this crate's fuzz workspace
   because it sits inside the crate directory, not in nife's top-level `fuzz/`.
   Evidence: `.github/workflows/fuzz.yml`; `src/lib.rs`.
   Change: set `public-crash-inputs: true` with the reason beside it, in the same pull request.
   Door: two-way. Effort: XS.

### P2

8. `scratch_sector_range` treats a zero-length protective record as protective.
   Finding: the check `entries.iter().any(|e| e.kind == PROTECTIVE_OPERATING_SYSTEM_TYPE)` ignores
   `is_used`, while `is_used` and `validate` ignore a record whose size is zero, as UEFI 2.10
   section 5.2.1 allows. A table with a zero-length `0xEE` slot beside a used partition receives
   no scratch range.
   Evidence: `src/record.rs` `scratch_sector_range`; `src/protective.rs` `validate`.
   Change: require `e.is_used()` in the protective check, add a host test, and keep the three
   harnesses and patches green. In the same pull request.
   Door: two-way. Effort: XS.

## Decisions for the architect

### Decision 1. The public names

Background. Names belong to the architect.
`python3 helpers/name_release.py --draft master_boot_record` lists 18 rows: 2 already ratified and
16 provisional. The 16 pass the mechanical naming gates after P0-1's kept form and the private
fuzz constant's rename. The crate name is free on crates.io. The package also publishes fields and
variants without `Name:` blocks, and P1-4 finds the sector and block split.

Recommendation: A. Ratify the public names as built, add P1-4's unit sentence, and let the move
strip every `Name:` block. The two callers in nife already read the names, and a published rename
breaks callers.

- A. Ratify the public names as built, with P1-4's documentation sentence.
- B. Rename `PartitionEntry::start` to `first_logical_block_address`, `PartitionEntry::sectors` to
  `logical_block_count` and `scratch_sector_range` to `scratch_logical_block_range`, update the
  two callers, and ratify that API.
- C. Ratify with other changes the architect names, and let the move lane apply them before the
  move.

Door: one-way at the first publish.
Prior art. `globally_unique_id_partition_table` spells LBA as `logical_block_address` and its
table has `block_count`; the `mbr` crate uses `first_lba` and `sectors`; UEFI 2.10 names the record
fields `StartingLBA` and `SizeInLBA`. Concrete example: a caller writes
`table.scratch_sector_range(8)` and reads `entry.start` and `entry.sectors`; Option B makes it
`table.scratch_logical_block_range(8)` with `entry.first_logical_block_address` and
`entry.logical_block_count`.
Blocks: the move, because the architect ratifies the names before the move and the `Name:` blocks
do not travel.

### Clearing the package

Clearing this package is [not the architect's
decision](../../notes/crate-reviews.md#clearing-a-package).
`partsfoundry/master_boot_record` exists from the template at `c0eb5cde4a` with `publish = false`,
no tag and no publish. P0-1 and P0-2 no longer block clearance: `check` and `proofs` passed at
`5b870d8834`, where the fix pull request
[partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1)
landed on 2026-12-18.

## Finding status

- P0-1, the new repository's check run is red: Done, [partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1), where check is green.
- P0-2, the new repository's proofs run is red: Done, [partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1), where proofs are green.
- P1-3, the README does not carry a stranger through build, proof and falsification: Done, [partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1).
- P1-4, the API calls the disk's logical block both sector and block: Done, [partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1), applying Decision 1's names.
- P1-5, the mutation exemption is missing from the crate repository: Done, [partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1).
- P1-6, shipped text keeps three references to nife's tree: Done, [partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1).
- P1-7, the fuzz caller does not opt into public crash inputs: Done, [partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1).
- P2-8, `scratch_sector_range` treats a zero-length protective record as protective: Done, [partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1).
- Decision 1, the public names: Done, [nifeos/nife#5056](https://github.com/nifeos/nife/pull/5056#issuecomment-7826426917), ruled 2026-12-18 (UTC), and [partsfoundry/master_boot_record#25](https://github.com/partsfoundry/master_boot_record/pull/25), which renamed `Problem` to `ValidateError` as ruled 2026-12-26 (UTC).
- The review package is cleared: Done, [partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1) and [nifeos/nife#5056](https://github.com/nifeos/nife/pull/5056); [the review package](../../notes/crate-reviews/master-boot-record.md) says nothing blocks it.

## Done when

- The architect rules Decision 1.
- The fix pull request merges in `partsfoundry/master_boot_record`, and `check` and `proofs` pass
  at its landed `main` commit, with `publish = false`, no tag and no publish.
- Each finding above closes as Done, At the move, At the release or Will not fix with its reason.
- `kernel` pins `master_boot_record` by `rev` at the fix's landed commit, and
  `globally_unique_id_partition_table` (moved out of nife before this review) pins it by `rev` at
  its later `main`. Nife deleted `crates/master_boot_record` and its fuzz workspace, and updated
  the workspace, packages, trust-boundary, verify, lint and mutation ledger files.

## BUGS

- The crate-move dry run's `strip_name_blocks` misses a `Name:` block whose marker ends a wrapped
  `#` comment line, so the `Cargo.toml` manifest comment keeps it in the staged tree.
- The dry run reports `no fuzz target of this crate alone` for a crate whose fuzz workspace sits
  inside the crate directory, and leaves `public-crash-inputs: false` in its caller workflow.
- The template's `service_model.py` refuses the package `master_boot_record` because the name ends
  in `d`; the crate root docs must carry the kept form although nife's name table already exempts
  the name as the standard term.
- The template's proofs workflow requires a `Region:` line on every patch, and a crate staged
  from nife without `falsify.py --record` starts with a red `falsify plan`.

## Follow-on

- **Milestone 1017.** The move to `partsfoundry/master_boot_record` takes the items marked At the
  move.
- **Done.** The close-out of this block: the Finding status names the pull request that closed each item.

## First publish

- [The first-publish appendix](1326-master-boot-record-outside-review/first-publish.md) records the crate's four conditions and next step; the soak judgment reads the pre-release tag `v0.1.0-pre.1`, at `e7dbc30`.
- [Its release review](1342-master-boot-record-release-review.md) under milestone 1129 (the
  combine review: each crate's interface against the best in its space) reads BUILT.
  [partsfoundry/master_boot_record#33](https://github.com/partsfoundry/master_boot_record/pull/33)
  and [partsfoundry/master_boot_record#37](https://github.com/partsfoundry/master_boot_record/pull/37)
  built its P0 and P1 findings, its P2 findings are Will not fix for 0.1.0, D4 and D6 have
  rulings, and condition 3 of the appendix reads met with it as its source.

## Index row

An outside review of `master_boot_record` before its move to its own repository. Two P0 findings:
the new repository's `check` and `proofs` runs were red, from unstripped `Name:` blocks, missing
workflow pin tags, naming-gate refusals and patches without `Region:` lines. Five P1 findings and
one P2 completed it. The P1 items were a README that did not yet carry a stranger, sector and block
used for one unit, a missing mutation exemption, three nife references in shipped text, and a
fuzz caller that did not opt in. The P2 item was a zero-length protective record. The architect
ruled the public names on 2026-12-18 (UTC).
