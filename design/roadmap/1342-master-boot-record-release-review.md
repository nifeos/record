---
status: BUILT
raised: 2026-12-27
built: 2026-12-31
delivered_by: partsfoundry/master_boot_record#33, partsfoundry/master_boot_record#37
milestone_dependencies: 1129, 1326
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1342. `master_boot_record`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/master_boot_record` at commit
`1ceaeebffb3b06fe2b4c1f17dabc001e71e55864`, version `0.1.0-pre.1`, under milestone 1129 (the
combine review: each crate's interface against the best in its space), whose
[block](1129-crate-interfaces-best-in-class.md) sets its form. The crate moved to partsfoundry
after 1129 measured its scope and joins at its move. The baseline is milestone 1326
(`master_boot_record`: what an outside maintainer would fix before the move),
[its block](1326-master-boot-record-outside-review.md) and the cleared package
[`notes/crate-reviews/master-boot-record.md`](../../notes/crate-reviews/master-boot-record.md).
The package, the outside review, the three Kani harnesses with their falsification patches, the
sector and logical block sentence and the ratified public names stay closed. The review reopens the
two decoded structs' public fields, the two `Option` return types, the unnamed scratch range and the
error variant shapes. The ruling of 2026-12-26 (UTC) on
[partsfoundry/master_boot_record#26](https://github.com/partsfoundry/master_boot_record/issues/26#issuecomment-8100517379)
renames `protective::ValidateError::ExtraRecord` to `DuplicateRecord`, with its `index` field and a
sentence that the two records need not be equal, and
[partsfoundry/master_boot_record#29](https://github.com/partsfoundry/master_boot_record/pull/29)
applies it.

Reuse: the prior-art table below and the outside review's reading of the same comparators.

## The combine question

The verdict of the combine question is that the crate stays standalone. No comparator combines a
`no_std` parse with no allocation or dependency, the scratch range, a protective MBR writer and
validator, `#![forbid(unsafe_code)]` and three Kani proofs. `mbrman` and `hadris-part` edit tables
with an allocator, `mbr-nostd` depends on `byteorder`, and the forensic parsers read disks with
`std`. None replaces this crate. [The prior art](#prior-art) gives each difference.

## Finding status

Merge commits `eca9543e722a15bae2ccf3a85e6e47d622fa20f6` ([partsfoundry/master_boot_record#33](https://github.com/partsfoundry/master_boot_record/pull/33)) and `27474d1fcc7d51a71a8f649374711c8b910c6a8c` ([partsfoundry/master_boot_record#37](https://github.com/partsfoundry/master_boot_record/pull/37)) hold the fixes.

- P0-1, `MasterBootRecord` and `PartitionEntry` expose public fields: Done, [partsfoundry/master_boot_record#33](https://github.com/partsfoundry/master_boot_record/pull/33).
- P0-2, `MasterBootRecord::parse` answers `Option` for a refusal: Done, [partsfoundry/master_boot_record#33](https://github.com/partsfoundry/master_boot_record/pull/33).
- P0-3, `scratch_logical_block_range` folds distinct refusals into `None`: Done, [partsfoundry/master_boot_record#33](https://github.com/partsfoundry/master_boot_record/pull/33).
- P0-4, `scratch_logical_block_range` returns an unnamed pair: Done, [partsfoundry/master_boot_record#33](https://github.com/partsfoundry/master_boot_record/pull/33).
- P0-5, `ValidateError` variants break the error convention: Done, [partsfoundry/master_boot_record#33](https://github.com/partsfoundry/master_boot_record/pull/33).
- P1-1, the value types lack `Hash`: Done, [partsfoundry/master_boot_record#33](https://github.com/partsfoundry/master_boot_record/pull/33).
- P1-2, the crate page and public items lack examples: Done, [partsfoundry/master_boot_record#37](https://github.com/partsfoundry/master_boot_record/pull/37).
- P1-3, the fallible entry points lack complete `# Errors` sections: Done, [partsfoundry/master_boot_record#33](https://github.com/partsfoundry/master_boot_record/pull/33).
- P1-4, the `want` parameter names no quantity: Done, [partsfoundry/master_boot_record#33](https://github.com/partsfoundry/master_boot_record/pull/33).
- P1-5, the manifest lacks its documentation link and omits `CHANGELOG.md`: Done, [partsfoundry/master_boot_record#37](https://github.com/partsfoundry/master_boot_record/pull/37).
- P2-1, no public constructor builds an entry or a record: Will not fix for 0.1.0, ruled 2026-12-31 at [nifeos/record#1104](https://github.com/nifeos/record/issues/1104); a later two-way addition.
- P2-2, no iterator over used partitions: Will not fix for 0.1.0, ruled 2026-12-31 at [nifeos/record#1104](https://github.com/nifeos/record/issues/1104); a later two-way addition.
- P2-3, no writer for a partition entry or a record: Will not fix for 0.1.0, ruled 2026-12-31 at [nifeos/record#1104](https://github.com/nifeos/record/issues/1104); a later two-way addition.

## Decisions

All six one-way doors have rulings, each recorded under [One-way doors](#one-way-doors).

## Goal

A stranger with a sector 0 buffer picks this crate over `mbrman`, `mbr-nostd`, `hadris-part` and
the forensic parsers. The crate parses sector 0 into named partition entries,
names the logical blocks before the first partition, and writes and checks the protective MBR a
`GPT` disk carries. It uses no `std`, no allocator, no dependency and no `unsafe`, and proves its
parse, scratch range and protective check with three Kani harnesses. Every refusal names its cause,
the decoded values sit behind accessors, and the scratch range is a named type.

## What the review read and ran

[The appendix](1342-master-boot-record-release-review/what-was-checked.md) lists the files,
commands, comparators and the comparison on each axis.
[The guidelines table](1342-master-boot-record-release-review/api-guidelines.md) marks all 54 items.

## Prior art

Measured from the crates.io API on 2026-12-27 (UTC). A stranger wants to parse, inspect, create or
repair an MBR partition table in a bare-metal program or a disk-image tool. Three Rust crates solve
the same problem and rank by 90-day downloads; `mbrs`, `mbr-partition-core` and `mbr` sit below the
third and do not rank. `gptman` and `gpt` serve the neighboring GPT problem and do not rank. No
integration crate applies: the crate takes raw sector arrays and owns no I/O, so `embedded-io` and
`embedded-hal` have no intersection with it.

| crate | role | version read | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `mbrman` | ranked 1: MBR parser, editor and writer | 0.7.0 | 711,351 | 193,227 | 12 | 2026-11-09 |
| `mbr-nostd` | ranked 2: `no_std` MBR parser and serializer | 0.1.0 | 168,597 | 82,726 | 3 | 2018-12-14 |
| `hadris-part` | ranked 3: MBR, GPT and hybrid partition tables on block devices | 3.0.0-rc.5 | 70,229 | 54,409 | 4 | 2026-12-20 |
| `mbrs` | measured and read, not ranked: MBR parser, tool and serializer | 0.3.1 | 40,501 | 2,506 | 0 | 2023-09-26 |
| `mbr-partition-core` | measured and read, not ranked: read-only forensic MBR parser | 0.6.3 | 3,973 | 496 | 1 | 2026-07-16 |
| `mbr` | measured and read, not ranked: legacy file-reading MBR parser | 0.2.2 | 8,050 | 69 | 0 | 2017-07-25 |
| `gptman` | neighbor: GPT only, writes a protective MBR, measured and read in part | 3.1.1 | 1,103,227 | 196,905 | 5 | 2026-04-28 |
| `gpt` | neighbor: GPT only, with a `ProtectiveMBR` type, measured and read in part | 4.1.0 | 2,735,031 | 720,667 | 28 | 2025-03-16 |

`updated` is the publish date.

### What `master_boot_record` does better

`master_boot_record` is `no_std`, has no dependency or allocator, parses a 512-byte slice and
accepts every type byte. It writes and validates the protective MBR, computes the scratch range,
gives typed errors and has three Kani proofs. Some comparators share some of these; each entry
gives the difference.

- Than `mbrman`: `mbrman`'s `MBRHeader::from_bytes` is also `no_std` and allocation-free, but `MBR`
  needs `alloc`, owns `Vec<LogicalPartition>`, uses `std` I/O and treats a protective MBR as
  another `sys` byte.
- Than `mbr-nostd`: `mbr-nostd` is also `no_std` and allocation-free, but depends on `byteorder`,
  refuses an unknown tag and has no proof.
- Than `hadris-part`: `hadris-part` edits MBR, GPT and hybrid tables over block devices, writes the
  protective record as part of a GPT disk, needs `alloc`, and has several dependencies.
- Than `mbrs`: `mbrs` depends on three crates, enables `std` by default, and enumerates a fixed type
  set.
- Than `mbr-partition-core`: `mbr-partition-core` uses `std` and `forensicnomicon`, and has no
  protective writer or scratch range query.
- Than `mbr`: `mbr` reads a path with `std::io::Error` and has no proof.
- Than `gptman`: `gptman` serves GPT only, writes a protective MBR through `std` I/O and has no MBR
  parser.
- Than `gpt`: `gpt` serves GPT only, has a `ProtectiveMBR` type and uses `std`.

## The items

Effort is XS (under half a day), S (half a day), M (a day or two) or L (longer). A P0 changes a
public item that 0.1.0 would freeze. P1 lands before the first release, and P2 may follow.

### P0: the 0.1.0 interface

#### P0-1. `MasterBootRecord` and `PartitionEntry` expose public fields

Verified in source (C-STRUCT-PRIVATE).
`MasterBootRecord` has a public `entries` field, and `PartitionEntry` has public `kind`,
`first_logical_block_address` and `logical_block_count` fields. A caller can build either with a
struct literal, and a later field breaks every caller that builds or destructures it. The rule of
2026-12-07 (UTC) in [the documentation
standard](../tenets/documentation-standard.md#decoded-input-has-accessors-not-public-fields)
requires private fields and one accessor for each value, as
[1210 D3](1210-static-elf-release-review.md#one-way-doors) and
[1211 D5](1211-pci-configuration-space-release-review.md#one-way-doors) record. `hadris-part`
keeps `MbrEntry` fields private behind `const` accessors, and `mbrs` keeps `PartInfo` fields
private. Change: private fields with `#[must_use]` `const` accessors `entries(&self) ->
&[PartitionEntry; 4]`, `kind(&self) -> u8`, `first_logical_block_address(&self) -> u32` and
`logical_block_count(&self) -> u32`. Update the doctests, README, tests, three Kani harnesses,
falsification patches, the fuzz target `fuzz/fuzz_targets/master_boot_record_parse.rs`, and nife's
`kernel/src/storage_bench.rs` and `kernel/src/storage_bench_steps.rs`. No non-breaking form exists for a field reader.
Door: one-way (D1), ruled 2026-12-07 (UTC). Effort: S.

#### P0-2. `MasterBootRecord::parse` answers `Option` for a refusal

Verified in source (C-GOOD-ERR).
`MasterBootRecord::parse` returns `Option<MasterBootRecord>` and answers `None` when bytes 510 and
511 are not `0x55 0xAA`. Rule 1 of §329 (one error convention for the library crates) calls an
input decision a refusal. `mbr-nostd` returns
`Result<MasterBootRecord, MbrError>` with `InvalidMBRSuffix { actual: [u8; 2] }`,
`mbr-partition-core` returns `Result<MbrSector, Error>` with `BadSignature(u16)`, and `mbrman`
returns `Result<MBRHeader, Error>` with `InvalidSignature`. Change: `parse` returns
`Result<MasterBootRecord, SignatureError>` with an `# Errors` section. `SignatureError` is a
`#[non_exhaustive]` struct with a private `found: [u8; 2]` field and a `const fn found(&self) ->
[u8; 2]` accessor. It implements `Debug`, `Display`, `core::error::Error`, `Clone`, `Copy`,
`PartialEq` and `Eq`, and its `Display` reads `invalid MBR signature: expected 0x55 0xAA` in lower
case with no closing period. Update the parse harness, its falsification patch and the fuzz target,
and callers in the crate and nife. Door: settled by §329 rule 1 (D2). Effort: S.

#### P0-3. `scratch_logical_block_range` folds distinct refusals into `None`

Verified in source (C-GOOD-ERR, C-FAILURE).
`MasterBootRecord::scratch_logical_block_range` returns `Option<(u32, u32)>` and answers `None` for
a `want` of 0, a table with a used protective record, a table with no used partition, and a first
used partition at block 0 or 1. A caller cannot tell a bad request from a table with no gap, and
rule 1 of §329 (one error convention for the library crates) calls an input decision a refusal.
`hadris-part` returns `Result<_, TableError>` for its table operations, and
`mbrman::find_first_place` returns `Option` only for a search that finds no place. Change:
`scratch_logical_block_range` returns `Result<ScratchRange, ScratchRangeError>` with an `# Errors`
section. `ScratchRangeError` is a `#[non_exhaustive]` enum with the variants `ProtectiveRecord`,
`NoPartitions`, `NoGapBeforeFirstPartition { first_logical_block_address: u32 }` and `ZeroLogicalBlocks`. It implements
`Debug`, `Display`, `core::error::Error`, `Clone`, `Copy`, `PartialEq` and `Eq`, and each `Display`
reads a lower-case sentence with no closing period. Update the scratch harness, its patch and the fuzz target, and
callers in the crate and nife. Door: settled by §329 rules 1 and 5 (D3). Effort: S.

#### P0-4. `scratch_logical_block_range` returns an unnamed pair

Verified in source.
`MasterBootRecord::scratch_logical_block_range` returns `(u32, u32)`, a first logical block and a
count that a caller can swap. `hadris-part` returns named `Partition` and `Run` values with
accessors, and `mbrs` returns `PartInfo` with named accessors. Change: a `ScratchRange` type with
private `first_logical_block_address: u32` and `logical_block_count: u32` fields and `const`
accessors of those names; `scratch_logical_block_range` returns it under the D4 ruling. Update
the doctests, README, tests, scratch harness, its patch and the fuzz target, and nife's pattern
matches. Door:
one-way (D4). Effort: S.

#### P0-5. `ValidateError` variants break the error convention

Verified in source (C-GOOD-ERR).
`protective::ValidateError` is `#[non_exhaustive]`, and `DuplicateRecord { index: usize }` lacks
`#[non_exhaustive]` on the variant, against rule 4 of §329 (one error convention for the library
crates). `StartLogicalBlockAddress(u32)` and `SizeBlocks(u32)` hold values in tuple variants,
against rule 5, which reserves a tuple variant for one wrapped error. `Signature` carries no bytes
found, where `mbr-nostd` records `InvalidMBRSuffix { actual: [u8; 2] }` and `mbr-partition-core`
records `BadSignature(u16)`, and [the documentation
standard](../tenets/documentation-standard.md#a-close-call-takes-the-stricter-option) takes the
stricter option. The ruling of 2026-12-26 (UTC) on
[partsfoundry/master_boot_record#26](https://github.com/partsfoundry/master_boot_record/issues/26#issuecomment-8100517379)
makes `DuplicateRecord` the variant's name, keeps its `index` field, and says the two records need
not be equal; [partsfoundry/master_boot_record#29](https://github.com/partsfoundry/master_boot_record/pull/29)
applies it, and this review names `DuplicateRecord`. Change: mark `DuplicateRecord`, `Signature`,
`StartLogicalBlockAddress` and `SizeBlocks` `#[non_exhaustive]`. Give `Signature` the named field
`found: [u8; 2]`, and give `StartLogicalBlockAddress` and `SizeBlocks` the named field `found: u32`.
Keep `NoProtectiveRecord` a unit variant, the enum `#[non_exhaustive]`, and `Debug`, `Display`,
`core::error::Error`, `Clone`, `Copy`, `PartialEq` and `Eq`. Update the Display messages, tests,
protective harness and patch, and the tests of `partsfoundry/globally_unique_id_partition_table`
that build a variant (`src/error.rs`, `tests/table.rs` and `tests/real_disks.rs`). Such a test can
match the variant or get the value from `validate`, since another crate cannot build a
`#[non_exhaustive]` variant. Door: settled by §329 rules 4 and 5 (D5). Effort: S.

### P1: before the first release

#### P1-1. The value types lack `Hash`

Verified in source (C-COMMON-TRAITS).
`MasterBootRecord` and `PartitionEntry` derive `Debug`, `Clone`, `Copy`, `PartialEq` and `Eq` and
no `Hash`. `PartitionEntry` also derives `Default`; `MasterBootRecord` has no `Default`. `mbrs` and
`mbr-nostd` derive `Hash` on their value types. Change: derive `Hash` on `MasterBootRecord`,
`PartitionEntry`, `ScratchRange`, `ValidateError`, `SignatureError` and `ScratchRangeError`. Door:
two-way. Effort: XS.

#### P1-2. The crate page and public items lack examples

Verified in source (C-CRATE-DOC, C-EXAMPLE, C-QUESTION-MARK).
The crate page has no code example. Only `MasterBootRecord::parse`,
`MasterBootRecord::scratch_logical_block_range` and `protective::write` carry a code example
among the public items, so `MasterBootRecord`, `PartitionEntry`, `is_used`, `contains`,
`protective::validate`, `PROTECTIVE_OPERATING_SYSTEM_TYPE` and `ValidateError` have none. The
README's `EXAMPLES` block runs as a doctest through `#[cfg(doctest)]`, not on the crate page, and
the examples call `unwrap` where no example uses `?`. `mbrman` and `hadris-part` put examples on
their crate pages. Change: add a crate-level example, one example on each public item a caller
starts from, and use `?` in examples that return `Result`. Door: two-way. Effort: S.

#### P1-3. The fallible entry points lack complete `# Errors` sections

Verified in source (C-FAILURE).
`protective::validate` carries an `# Errors` section that gives only the order of its variants.
After P0-2 and P0-3, `MasterBootRecord::parse` and `MasterBootRecord::scratch_logical_block_range`
return `Result` and need `# Errors` sections. Rule 8 of §329 (one error convention for the library
crates) says each fallible function's `# Errors` section lists the variants it returns. Change: list
the variants in the `# Errors` sections of `parse`, `scratch_logical_block_range` and `validate`.
Door: two-way. Effort: XS.

#### P1-4. The `want` parameter names no quantity

Verified in source (Names).
`MasterBootRecord::scratch_logical_block_range` takes `want: u32`, a maximum number of logical
blocks that names a request rather than the quantity. The naming rules apply to parameters, and a
count of things names the things. Change: rename the parameter to `maximum_logical_blocks` in the
method, its documentation and its tests. A parameter name is no part of a Rust signature. Door:
two-way. Effort: XS.

#### P1-5. The manifest lacks its documentation link and omits `CHANGELOG.md`

Verified by a run (C-METADATA).
`cargo package --list --allow-dirty` lists 13 files and leaves out `CHANGELOG.md`, which the
manifest's `include` list omits. The manifest has no `documentation` key, where `mbrman` and
`mbr-partition-core` name `https://docs.rs/<name>` and the other partsfoundry crates name their
docs.rs page. Change: add `documentation = "https://docs.rs/master_boot_record"` and add
`"CHANGELOG.md"` to the `include` list. Door: two-way. Effort: XS.

### P2: may follow

The P2 items are in [the appendix](1342-master-boot-record-release-review/later-items.md). Each is a
two-way addition.

### Measured performance

Not run: the interface does not shape performance. Each public function is constant arithmetic over
a fixed 512-byte sector or four entries, allocates nothing, does no I/O and holds no lock. The
review marks no measurement and estimates none.

## One-way doors

- D1, the decoded struct fields (P0-1). Ruled 2026-12-07 (UTC): private fields with one accessor
  for each value, as [1210 D3](1210-static-elf-release-review.md#one-way-doors) and
  [1211 D5](1211-pci-configuration-space-release-review.md#one-way-doors) record and [the
  documentation
  standard](../tenets/documentation-standard.md#decoded-input-has-accessors-not-public-fields)
  states.
- D2, the `parse` refusal (P0-2). Settled by §329 rule 1: `Result<MasterBootRecord, SignatureError>`
  with a `#[non_exhaustive]` struct whose private `found` field holds the two bytes read. Rules 2,
  4, 9 and 10 set its traits, shape, `Copy` and name; rule 8 keeps it apart from
  `protective::ValidateError`, whose protective causes `parse` cannot return.
- D3, the scratch refusals (P0-3). Settled by §329 rule 1: `Result<ScratchRange, ScratchRangeError>`
  with a variant for each cause. Rules 2, 4, 5 and 9 set its traits, non-exhaustiveness, named
  fields and `Copy`; rule 8 keeps it apart from the other error types, whose causes these entry
  points cannot return.
- D4, the scratch range type (P0-4). Ruled 2026-12-27 (UTC), option A: a `ScratchRange` type with
  private `first_logical_block_address` and `logical_block_count` fields and `const` accessors of
  those names, as [comment 8127166366](https://github.com/partsfoundry/master_boot_record/pull/33#issuecomment-8127166366)
  records.
- D5, the `ValidateError` variants (P0-5). Settled by §329 rules 4 and 5: a `#[non_exhaustive]`
  variant with named fields for each variant that carries data, a unit variant for
  `NoProtectiveRecord`, and the stricter choice to carry the two signature bytes. The ruling of
  2026-12-26 (UTC) on
  [partsfoundry/master_boot_record#26](https://github.com/partsfoundry/master_boot_record/issues/26#issuecomment-8100517379)
  settles the variant's name, `DuplicateRecord`.
- D6, the names (P0-1 to P0-5, P1-4). Ruled 2026-12-27 (UTC), option A: the names round keeps every
  name this review proposes for those findings, as [comment 8127245373](https://github.com/partsfoundry/master_boot_record/pull/33#issuecomment-8127245373)
  records. [The appendix](1342-master-boot-record-release-review/provisional-names.md) lists them.

## Names

The names that the ruling of 2026-12-18 (UTC) on
[nifeos/nife#5056](https://github.com/nifeos/nife/pull/5056#issuecomment-7826426917) ratified stand.
The rulings of 2026-12-26 (UTC) on
[partsfoundry/master_boot_record#24](https://github.com/partsfoundry/master_boot_record/issues/24#issuecomment-8081082186) and
[partsfoundry/master_boot_record#26](https://github.com/partsfoundry/master_boot_record/issues/26#issuecomment-8100517379)
renamed `Problem` to `ValidateError` and `ExtraRecord` to `DuplicateRecord`, and
[partsfoundry/master_boot_record#25](https://github.com/partsfoundry/master_boot_record/pull/25) and
[partsfoundry/master_boot_record#29](https://github.com/partsfoundry/master_boot_record/pull/29)
apply them. No ratified name fails a naming rule in force at release. The findings add new public names. The ruling of 2026-12-27 (UTC) on D6 ratified those of the P0
and P1 findings, and those of the P2 items stay provisional; [the
appendix](1342-master-boot-record-release-review/provisional-names.md) lists them.

## Evidence for the shared decisions

[The appendix](1342-master-boot-record-release-review/shared-decisions.md) gives this crate's
evidence for each shared decision.

## Follow-on

- **Done.** P0-1 to P0-5, P1-1, P1-3 and P1-4 in [partsfoundry/master_boot_record#33](https://github.com/partsfoundry/master_boot_record/pull/33); P1-2 and P1-5 in [partsfoundry/master_boot_record#37](https://github.com/partsfoundry/master_boot_record/pull/37); D4, D6 and the P0 and P1 names ruled.
- **Recorded.** The P0 changes broke an interface that `nifeos/nife` and `partsfoundry/globally_unique_id_partition_table` pin, so the pull request carried the `needs-architect` label, under [the documentation standard](../tenets/documentation-standard.md#a-break-needs-an-architect).
- **Recorded.** P2-1 to P2-3 are Will not fix for 0.1.0, may follow as two-way additions with provisional names.
- **Recorded.** The first-publish appendix [1326](1326-master-boot-record-outside-review/first-publish.md) records condition 3 met, condition 4 open on a later pre-release tag and soak, and item 5c met.

## Done when

The review closes once every finding reads Done or Will not fix, D4 and D6 have rulings, and
`script/review-status` lists BUILT.

## BUGS

- The review ran no Kani, mutation, fuzz or bare-metal build; the crate's workflows and the
  2026-12-23 stranger run carried them.
- The review read pre-release `hadris-part` `3.0.0-rc.5`; `2.5.0` is its newest stable.
- The crates.io figures move after the measurement date.
- The crate had no tag and no published archive at the review, which read `main` at the commit above. `v0.1.0-pre.1` was cut at `e7dbc30` on 2026-12-27 (UTC).

## Index row

The release review of `master_boot_record` against `mbrman` 0.7.0, `mbr-nostd` 0.1.0,
`hadris-part` 3.0.0-rc.5, `mbrs` 0.3.1, `mbr-partition-core` 0.6.3, `mbr` 0.2.2 and the `gptman`
3.1.1 and `gpt` 4.1.0 neighbors. It finds that the crate stays standalone: it is `no_std`, allocates
nothing, has no dependency or `unsafe`, writes and validates the protective MBR, names the scratch
range, and proves its invariants with three Kani harnesses. Five P0 items and five P1 items came
before 0.1.0, and three P2 items may follow; D1 to D6 have rulings.
