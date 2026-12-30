---
status: BUILT
raised: 2026-12-27
built: 2026-12-30
delivered_by: partsfoundry/globally_unique_id_partition_table#38
milestone_dependencies: 1129, 1093
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1340. `globally_unique_id_partition_table`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/globally_unique_id_partition_table` at commit `dcf6916`, version
`0.1.0-pre.1`, under milestone 1129 (the combine review: each crate's interface against the best in
its space), whose [block](1129-crate-interfaces-best-in-class.md) sets its form. The baseline is
milestone 1093 (`globally_unique_id_partition_table`: what an outside maintainer would fix before
0.1.0), [its block](1093-globally-unique-id-partition-table-outside-review.md), and the cleared
package
[`notes/crate-reviews/globally-unique-id-partition-table.md`](../../notes/crate-reviews/globally-unique-id-partition-table.md).
The package, the decoded total functions, the mixed-endian GUID rule, the inclusive last LBA, the
backup parser and the seventeen Kani harnesses stay closed. The review reopens the public fields of
`Header`, `Entry` and `Span`, the refusals that answer `Option`, the error enum's shape and its
rule 8 splits, and the block size a table's write methods check. It also reopens public names
that wait on the names round.

Reuse: the prior-art table below, the comparison with the three leading crates, and milestone
1093's outside-Rust reading.

## The combine question

The verdict of the combine question is that the crate stays standalone. No comparator combines a
pure-computation `no_std` library with no allocation, no `unsafe`, a borrowed entry array, a
backup-only parser, seventeen Kani proofs and falsification patches. `gpt` and `gptman` require
`std` and own their partitions in collections. `hadris-part` supports MBR, GPT and hybrid tables
through a heap-backed table type. `gpt_disk_types` and `gpt_disk_io` share the work with `uguid`,
`ucs2` and `crc` and read or write blocks through a trait. Each comparator serves a different
contract, and none shares an interface shape with this crate that would fold it into another
repository. [The prior art](#prior-art) gives the differences.

## Finding status

Each line reads against `main` at `1483b77`.

- P0-1, `Header` and `Entry` expose decoded fields: Done, partsfoundry/globally_unique_id_partition_table@1483b77dba937e3bdb92ea2b1af03326fe6981f0 (partsfoundry/globally_unique_id_partition_table#38).
- P0-2, `Span` exposes public fields: Done, partsfoundry/globally_unique_id_partition_table@1483b77dba937e3bdb92ea2b1af03326fe6981f0 (partsfoundry/globally_unique_id_partition_table#38).
- P0-3, fallible value queries answer `Option`: Done, partsfoundry/globally_unique_id_partition_table@1483b77dba937e3bdb92ea2b1af03326fe6981f0 (partsfoundry/globally_unique_id_partition_table#38).
- P0-4, `Error` folds distinct causes into one variant: Done, partsfoundry/globally_unique_id_partition_table@1483b77dba937e3bdb92ea2b1af03326fe6981f0 (partsfoundry/globally_unique_id_partition_table#38).
- P0-5, named-field variants of `Error` are exhaustive: Done, partsfoundry/globally_unique_id_partition_table@1483b77dba937e3bdb92ea2b1af03326fe6981f0 (partsfoundry/globally_unique_id_partition_table#38).
- P0-6, table writes and checks accept a block of another size: Done, partsfoundry/globally_unique_id_partition_table@1483b77dba937e3bdb92ea2b1af03326fe6981f0 (partsfoundry/globally_unique_id_partition_table#38).
- P0-7, public names wait on the names round under the units rule: Done, partsfoundry/globally_unique_id_partition_table@1483b77dba937e3bdb92ea2b1af03326fe6981f0 (partsfoundry/globally_unique_id_partition_table#38).
- P1-1, the value types derive no `Hash`: Done, partsfoundry/globally_unique_id_partition_table@1483b77dba937e3bdb92ea2b1af03326fe6981f0 (partsfoundry/globally_unique_id_partition_table#38).
- P1-2, the documentation lacks examples and `# Errors` sections: Done, partsfoundry/globally_unique_id_partition_table@1483b77dba937e3bdb92ea2b1af03326fe6981f0 (partsfoundry/globally_unique_id_partition_table#38).
- P1-3, the package ships repository files and names no documentation URL: Done, partsfoundry/globally_unique_id_partition_table@1483b77dba937e3bdb92ea2b1af03326fe6981f0 (partsfoundry/globally_unique_id_partition_table#38).
- P1-4, the wrapped errors are not chained: Done, partsfoundry/globally_unique_id_partition_table@1483b77dba937e3bdb92ea2b1af03326fe6981f0 (partsfoundry/globally_unique_id_partition_table#38).
- P2-2, block addresses and block sizes are bare values: Done under D6 option B, partsfoundry/globally_unique_id_partition_table@1483b77dba937e3bdb92ea2b1af03326fe6981f0 (partsfoundry/globally_unique_id_partition_table#38).
- P2-1, no public item is `#[must_use]`: Will not fix for 0.1.0, ruled provisionally 2026-12-30 (UTC): it may follow 0.1.0 as a two-way change.
- P2-3, four named GUID types have no public constant: Will not fix for 0.1.0, ruled provisionally 2026-12-30 (UTC): it may follow 0.1.0 as a two-way change.
- P2-4, a type of another 0.x crate appears in the interface: Will not fix for 0.1.0, ruled provisionally 2026-12-30 (UTC): it may follow 0.1.0 as a two-way change.

## Open decisions

None. D2, D6 and D8 are ruled, each with its ruling linked under [One-way doors](#one-way-doors).

## Goal

A stranger who needs a GPT in a bare-metal program picks this crate over the std-based crates and
over writing the table checks beside a driver. The crate parses, validates and builds a GPT from
bytes the caller read, refuses a bad table with an error that names the cause, borrows the entry
array, allocates nothing and proves its codecs and table checks with Kani.

## What the review read and ran

[The appendix](1340-globally-unique-id-partition-table-release-review/what-was-checked.md) lists
the files, commands, comparators and the comparison on each axis.
[The guidelines table](1340-globally-unique-id-partition-table-release-review/api-guidelines.md)
marks all 54 items.

## Prior art

Measured from the crates.io API on 2026-12-27 (UTC). A stranger wants to read, check or write a
GPT without an operating system's I/O layer. Three Rust crates solve the same problem and rank by
90-day downloads; `gpt_disk_types` and `gpt_disk_io` sit below the third and do not rank.
`uguid` and `mbrman` serve neighboring problems, so they do not rank either. `uuid` is the
identifier type the crate re-exports and `master_boot_record` is its sister dependency; neither is
on the same-problem list. The outside-Rust reading is [1093's prior-art
appendix](1093-globally-unique-id-partition-table-outside-review/prior-art.md), which read OpenBSD
`sys/kern/subr_disk.c` at `67bfa48`, FreeBSD `sys/geom/part/g_part_gpt.c`, Linux
`block/partitions/efi.c` and `gdisk`; this review did not re-read those trees.

| crate or system | role | version read | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `gpt` | ranked 1: reads and writes GPT over a reader and seeker | 4.1.0 | 2,735,031 | 720,667 | 28 | 2025-03-16 |
| `gptman` | ranked 2: reads and modifies GPT | 3.1.1 | 1,103,227 | 196,905 | 5 | 2026-04-28 |
| `hadris-part` | ranked 3: MBR, GPT and hybrid tables | 3.0.0-rc.5 | 70,229 | 54,409 | 4 | 2026-12-20 |
| `gpt_disk_types` | measured and read, not ranked: no_std GPT data types | 0.16.1 | 132,851 | 19,277 | 5 | 2025-04-01 |
| `gpt_disk_io` | measured and read, not ranked: no_std GPT block I/O | 0.17.0 | 112,408 | 13,777 | 5 | 2026-10-01 |
| `uguid` | neighbor: on-disk GUID type | 2.2.1 | 2,933,338 | 957,506 | 9 | 2025-04-01 |
| `mbrman` | neighbor: MBR tables | 0.7.0 | 711,351 | 193,227 | 12 | 2026-11-09 |
| `uuid` | integration: RFC 9562 identifier, re-exported | 1.30.0 | 1,176,772,548 | 343,176,858 | 26,210 | 2026-12-22 |
| `master_boot_record` | integration: sister protective-MBR crate, not on crates.io | 0.1.0-pre.1 at `9ba4855` | | | | |

The `updated` column gives the publish date of the version read.

### What `globally_unique_id_partition_table` does better

- Than `gpt`: it borrows the caller's bytes, has no `std` dependency, allocates nothing and carries
  no `unsafe`. `gpt` owns a `BTreeMap` of partitions with `String` names, opens files through
  `std::io`, stores the signature as a `String` and has no Kani proof. It also lacks a
  backup-only parser that normalizes the table to the primary's orientation.
- Than `gptman`: it is `no_std` and borrows the entry array, where `gptman` owns a `Vec` of entries
  and reads through `std::io`. It proves the codecs, the CRC and the table checks, where
  `gptman` has tests alone. `gptman` returns `Result` from a partition's `size`, where P0-3
  brings this crate's `Entry::blocks` to the same shape.
- Than `hadris-part`: it parses and validates a table without an allocator and proves the result;
  `hadris-part` needs its `alloc` feature for `Gpt`, `Disk` and the write paths, and its default
  `std` feature implies it. This crate reads the specification's entry-size range and refuses a
  hybrid MBR by design, while `hadris-part` supports hybrid MBR and MBR extended partitions. Both
  are `no_std` with no `unsafe`.
- Than `gpt_disk_types`: it checks the table-level geometry, the overlap rules and the backup
  copy in one call and proves them with Kani. `gpt_disk_types` provides typed `Lba`, `LbaLe` and
  `BlockSize` values and public on-disk struct fields; its type layer is the better one on misuse
  made unrepresentable (P2-2), and the crate has no Kani proof.
- Than `gpt_disk_io`: it stays out of I/O, so its interface names no block-device trait and no
  buffer adapter; `gpt_disk_io` binds a `BlockIo` implementation and reads or writes blocks
  through it.
- Than `uguid`: it keeps the canonical RFC 9562 `Uuid` and proves both mixed-endian byte swaps;
  `uguid` stores the on-disk order in its type. This crate re-exports `uuid`, so a caller needs no
  second identifier type.
- Than `mbrman`: it carries the GPT format and the protective MBR together and checks the MBR
  against the table's disk size; `mbrman` covers MBR tables only.
- Than Linux, OpenBSD and FreeBSD: it is a reusable library with no `unsafe` and no allocation, and
  its Kani harnesses cover the codecs and geometry checks. Linux refuses any entry size but 128,
  and OpenBSD requires a header size of exactly 92 with a 128-byte entry. FreeBSD tracks each
  header and array separately; this crate accepts the specification's wider entry size and refuses
  a bad header, array or usable range with a named error.

## The items

Effort is XS (under half a day), S (half a day), M (a day or two) or L (longer). P0 changes a
public item 0.1.0 would freeze. P1 lands before the first release. P2 may follow.

[The items appendix](1340-globally-unique-id-partition-table-release-review/items.md) carries the
P0 and P1 findings. [The P2 appendix](1340-globally-unique-id-partition-table-release-review/later-items.md)
lists the items that may follow.

### Measured performance

Not run: the interface does not shape performance. Every public function works on caller-owned
bytes with no allocation and no I/O. Parsing reads one header block and the entry array whose size
the header gives, within the buffer the caller supplies, and compares each pair of used entries.
The comparators differ in their I/O and allocation contracts rather than in what the interface
forces.

## One-way doors

- D1, the `Header` and `Entry` fields (P0-1). Ruled by the documentation standard, "Decoded input
  has accessors, not public fields": D5 of [1211](1211-pci-configuration-space-release-review.md)
  and D3 of [1210](1210-static-elf-release-review.md).
- D2, the `Span` fields (P0-2). Ruled by [the ruling of 2026-12-27 (UTC)](https://github.com/partsfoundry/globally_unique_id_partition_table/pull/38#issuecomment-8129460159): option A, private fields with const accessors `first_block()`, `blocks()` and `offset()`. B keeps the public fields.
- D3, the refusals of `Span` and `Entry` (P0-3). Ruled by §329 (one error convention for the
  library crates) rules 1 and 8: `Result` with an error enum, `#[non_exhaustive]`, one variant per
  cause, and one `SpanError` because `Span::covering` and `Span::buffer_size_bytes` share
  `ZeroTransferSize`. The names `SpanError`, `EntryRangeError` and their variants are ratified
  under D8 on 2026-12-27 (UTC).
- D4, the `Error` variants, their attributes and the splits (P0-4, P0-5). Ruled by §329 rules 4, 5,
  6 and 8: one variant per cause, named fields, `#[non_exhaustive]` on every named-field variant, a
  byte `offset` on each refusal that has one, and a separate error type where entry points share no
  variant. The new type and variant names are ratified under D8 on 2026-12-27 (UTC).
- D5, the block-size refusal on the table methods (P0-6). Ruled by the documentation standard, "A
  close call takes the stricter option": refuse the mismatched block. "A break needs an architect"
  records that while a crate is unpublished, refusing mistaken input is a fix and not a break.
- D6, typed block addresses and block sizes (P2-2). Ruled by [the ruling of 2026-12-27 (UTC)](https://github.com/partsfoundry/globally_unique_id_partition_table/pull/38#issuecomment-8129460159) and [its confirmation](https://github.com/partsfoundry/globally_unique_id_partition_table/pull/38#issuecomment-8130440219): option B, add `LogicalBlockAddress` and `BlockSize` newtypes before 0.1.0, changing every field, constructor and table method that takes one. The ruling of 2026-12-28 (UTC) at [comment 8135368768](https://github.com/partsfoundry/globally_unique_id_partition_table/pull/38#issuecomment-8135368768) adds `ByteOffset` and `ByteLength` for the adjacent values in `Span::covering`, ratifies all four type names, and names their accessors `LogicalBlockAddress::get()`, `BlockSize::size_bytes()`, `ByteOffset::offset_bytes()` and `ByteLength::length_bytes()`. The ruling at [comment 8137597422](https://github.com/partsfoundry/globally_unique_id_partition_table/pull/38#issuecomment-8137597422) ratifies `new` as the constructor name of the four newtypes. A keeps the bare values for 0.1.0, records the reason in the crate's `BUGS` section, and revisits at 1.0.
- D7, the error chain (P1-4). Ruled by §329 rules 2, 3 and 10: `BackupMismatch` implements
  `core::error::Error` as `BackupMismatchError`, and `Error::source` returns the wrapped error that
  `Display` leaves out.
- D8, the names (P0-7 and the names the findings add). Ruled by [the ruling of 2026-12-27 (UTC)](https://github.com/partsfoundry/globally_unique_id_partition_table/pull/38#issuecomment-8129460159): option A, keep `Span::buffer_size_bytes`, `Header::entry_size_bytes` and `Span::offset()`, rename `PartitionTable::block_size_bytes` and `create`'s parameter to `logical_block_size_bytes`, and take the replacements and new names in [the appendix](1340-globally-unique-id-partition-table-release-review/provisional-names.md). The names round of 2026-12-27 (UTC) at [comment 8127834251](https://github.com/partsfoundry/globally_unique_id_partition_table/pull/38#issuecomment-8127834251) ratified the names in the appendix; the ruling of 2026-12-28 (UTC) at [comment 8135368768](https://github.com/partsfoundry/globally_unique_id_partition_table/pull/38#issuecomment-8135368768) ratified the four D6 newtype names and their four accessors, and [comment 8137597422](https://github.com/partsfoundry/globally_unique_id_partition_table/pull/38#issuecomment-8137597422) ratified `new` and dropped `SpanError::OffsetPastUsize`.

## Names

The crate name of 2026-12-03 (UTC), the names the architect ratified on 2026-11-20 (UTC) and the
ruling of 2026-12-26 (UTC) that named `MasterBootRecordError` stand. The names round of 2026-12-27
(UTC) ratified the names D8 replaces and adds, and the rulings of 2026-12-28 (UTC) ratified the
four D6 newtype names `LogicalBlockAddress`, `BlockSize`, `ByteOffset` and `ByteLength`, their
four accessors `get()`, `size_bytes()`, `offset_bytes()` and `length_bytes()`, and `new` as their
constructor name. `SpanError::OffsetPastUsize` was dropped before the first release, replacing its
earlier ratification. Four constants of the P2-3 later addition remain provisional for that
addition. [The appendix](1340-globally-unique-id-partition-table-release-review/provisional-names.md)
lists the ratified names and those four.

## Evidence for the shared decisions

[The appendix](1340-globally-unique-id-partition-table-release-review/shared-decisions.md) gives
this crate's evidence for each shared decision of milestone 1129.

## Follow-on

- **Done.** P0-1 to P0-7, P1-1 to P1-4 and P2-2 under D6 option B, in
  [partsfoundry/globally_unique_id_partition_table#38](https://github.com/partsfoundry/globally_unique_id_partition_table/pull/38),
  merged at `partsfoundry/globally_unique_id_partition_table@1483b77dba937e3bdb92ea2b1af03326fe6981f0`;
  D2, D6 and D8 are ruled and the names round ratified the names this review adds and the D6
  names.
- **Recorded.** P2-1, P2-3 and P2-4 do not hold 0.1.0, ruled provisionally 2026-12-30 (UTC); each
  may follow 0.1.0 as a two-way change.
- **Recorded.** The P0 changes break the interface of a crate that nife pins by commit, so the
  pull request that made them in `partsfoundry/globally_unique_id_partition_table` carried
  `needs-architect` under
  [the documentation standard](../tenets/documentation-standard.md#a-break-needs-an-architect).
- **Recorded.** The first-publish appendix
  [1093](1093-globally-unique-id-partition-table-outside-review/first-publish.md) records condition
  2 met and condition 3 met with this block as its source; condition 4 stays open on the soak,
  whose end condition 5c stays open on [1342](1342-master-boot-record-release-review.md) P0-5.

## Done when

The review closes once every finding reads Done or Will not fix, D2, D6 and D8 have rulings, the
names round ratifies the new names, the changes land in
`partsfoundry/globally_unique_id_partition_table`, and `script/review-status` lists BUILT.

## BUGS

- The review ran no Kani, mutation, fuzz, cargo-semver-checks or bare-metal build; the crate's CI
  and its 2026-12-23 stranger run carry those.
- The review ran no benchmark, as the measured-performance section says.
- The crates.io figures are a point reading on 2026-12-27 (UTC) and will drift.
- The review read Linux, OpenBSD, FreeBSD and gdisk only through milestone 1093's prior-art
  appendix and did not re-read those trees.
- `hadris-part` is a 3.0.0 release candidate, so its interface may change before 3.0.0.

## Index row

The release review of `globally_unique_id_partition_table` against `gpt` 4.1.0, `gptman` 3.1.1,
`hadris-part` 3.0.0-rc.5, `gpt_disk_types` 0.16.1, `gpt_disk_io` 0.17.0, `uguid` 2.2.1, `mbrman`
0.7.0 and `uuid` 1.30.0. It finds that the crate stays standalone: it parses, checks and builds a
GPT from the caller's bytes with no allocation, no I/O, no `unsafe` and seventeen Kani proofs.
Seven P0 items and four P1 items came before 0.1.0, and three P2 items follow it; D2, D6 and D8
have rulings.
