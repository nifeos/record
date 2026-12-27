# Review package: `master_boot_record`

*Name: provisional, minted by lane lane/5014-master-boot-record-review. The `master_boot_record`
package of [crate-reviews.md](../crate-reviews.md); it is the evidence for clearing the crate for
its move to its own repository at step 2 of [milestone 1017 (the contract crates leave in this
order)](../../design/roadmap/1017-the-contract-crates-leave-in-this-order.md), under the provisional
maintainer ruling in [nifeos/nife#5014](https://github.com/nifeos/nife/issues/5014). Its outside
review is [milestone 1326 (`master_boot_record`: what an outside maintainer would fix before the
move)](../../design/roadmap/1326-master-boot-record-outside-review.md). The package gathers facts
and proposes; it ratifies nothing.*

## In one paragraph

The master boot record (MBR): sector 0 of a disk, four primary partition entries and a two-byte
signature, as pure computation. The crate parses sector 0, names the sectors before the first
partition that a caller may use as scratch space, and writes and checks the protective MBR that a
`GPT` disk carries. It is `no_std`, allocates nothing, has no `unsafe`, has no dependency and owns
no I/O. Three Kani harnesses prove that the parse is total and reads each entry from its own bytes,
that the scratch range touches no partition or sector 0, and that the protective check is total.
At the review, every `Name:` block read provisional except `PROTECTIVE_OPERATING_SYSTEM_TYPE`,
ratified 2026-10-27 in [nifeos/nife#2797](https://github.com/nifeos/nife/pull/2797), and
`verification`, which the standing-module rule ratifies. The error type's block now reads
`ValidateError`, ratified 2026-12-26 in
[partsfoundry/master_boot_record#24](https://github.com/partsfoundry/master_boot_record/issues/24#issuecomment-8081082186),
and its second-record variant reads `DuplicateRecord`, ratified 2026-12-26 in
[partsfoundry/master_boot_record#26](https://github.com/partsfoundry/master_boot_record/issues/26#issuecomment-8100517379).

## Identity

| item | value |
|---|---|
| crate | `master_boot_record`, provisional (minted 2026-11-19 (UTC)) |
| version | `0.1.0`; no tag |
| edition, `rust-version` | 2024, 1.88 |
| license | `MIT OR Apache-2.0`, both texts at the crate root; nothing adapted |
| `publish` | `false` |
| size | 672 lines of `src` in four files: `protective.rs` 279, `record.rs` 249, `verification.rs` 111, `lib.rs` 33; 15 tracked files |
| dependencies | none |
| `unsafe` | none; `#![forbid(unsafe_code)]` |
| Kani harnesses | 3 in `src/verification.rs`, each with one falsification patch under `falsifications/` |
| mutation census | 2026-12-07: 107 tested, 105 caught, 1 missed, 0 timeout, 1 unviable; the missed mutant is equivalent |
| identity values | none: no `INTERFACE_ID`, `VERSION` or `MAGIC`. `helpers/interface_declarations_check.py` lists `master_boot_record` in `NOT_A_FORMAT`, since the IBM PC's sector 0 is a format nife does not own |
| consumers in nife | direct path dependencies: `globally_unique_id_partition_table` and `kernel`. The trust-boundary table lists the crate as shared for `components`, `fixtures`, `kernel`, `redoxfs_server` and `uefi_loader` |

## What was run

Run in this lane's worktree at nife `fb60e9dd57`.

| check | result |
|---|---|
| `script/crate-review-packet master_boot_record` | the packet behind the API, dependency, harness and dependents tables below |
| `cargo test -p master_boot_record` | 10 unit tests and 3 doctests pass |
| `script/crate-standalone --no-kani master_boot_record` | clean: the manifest, files and citations pass; the build passes for the host and the three bare-metal targets on 1.88; 16 names report as provisional |
| `script/crate-move --dry-run --no-build --into <scratch> master_boot_record` | template v34 (`cc7b36fa1475`): 15 tracked files copied; `Name:` blocks removed from 5 files and 3 patches regenerated for `-p1`, each applying with no offset and no fuzz; 5 findings: 3 passives in `README.md`, `ENTRY_TABLE_OFFSET` in the fuzz target, the package service-model kept form, the README badge row, and the `crates/publish-allowlist.txt` path in `Cargo.toml` |
| `script/names master_boot_record`; `python3 helpers/name_release.py --draft master_boot_record` | 16 provisional names, `verification` standing, `PROTECTIVE_OPERATING_SYSTEM_TYPE` ratified |
| `python3 helpers/falsify.py --manifest-path Cargo.toml --check` on the staged tree | exit 0; the 3 records hold, and each warns that its patch carries no `Region:` line |
| `partsfoundry/master_boot_record` at `c0eb5cde4a` (template v33, `1d2ff66281e0`) | `check` failed in `supply-chain` and `standalone`; `proofs` failed in `falsify plan`; `tests`, `clippy`, `fmt`, `coverage`, `miri build` and `kani` passed |

Not run, and so not claimed: Kani locally, the stranger test, a mutation run, `cargo-semver-checks`
(a first release has no baseline), the publish rehearsal and any hardware check. The pre-created
repository's first `proofs / kani` job passed at `c0eb5cde4a`, and the census figures come from
nife's ledger. No function here needs hardware: every one is pure computation over bytes.

## Public API

| kind | items |
|---|---|
| root | `MasterBootRecord`, with public field `entries: [PartitionEntry; 4]`; `parse(sector: &[u8; 512]) -> Option<MasterBootRecord>`; `scratch_sector_range(&self, want: u32) -> Option<(u32, u32)>` |
| entry | `PartitionEntry`, with public fields `kind: u8`, `start: u32`, `sectors: u32`; `is_used(&self) -> bool`; `contains(&self, sector: u64) -> bool`; `Default` |
| protective | `PROTECTIVE_OPERATING_SYSTEM_TYPE: u8 = 0xEE`; `write(sector: &mut [u8; 512], block_count: u64)`; `validate(sector: &[u8; 512], block_count: u64) -> Result<(), ValidateError>`; `ValidateError`, `#[non_exhaustive]`, with variants `Signature`, `NoProtectiveRecord`, `DuplicateRecord { index: usize }`, `StartLogicalBlockAddress(u32)` and `SizeBlocks(u32)`; `Display` and `core::error::Error` |

No public signature names a type from another crate. `MasterBootRecord` and `PartitionEntry`
derive `Debug`, `Clone`, `Copy`, `PartialEq` and `Eq`; `PartitionEntry` also derives `Default`. No
type holds a lock or runs in interrupt context.

What a stranger may find surprising:

- `MasterBootRecord` and `PartitionEntry` publish their fields and callers can build both directly;
  only `ValidateError` is `#[non_exhaustive]`. Adding a field after the first publish breaks those
  callers.
- The crate calls the 512-byte record a sector, and calls the disk's address unit sector in
  `PartitionEntry::sectors` and `scratch_sector_range` and block in `protective::block_count` and
  `ValidateError::SizeBlocks`. The entry's start and length words hold logical block addresses
  (LBAs), so on a disk whose logical block is larger than 512 bytes they count those blocks, not
  512-byte sectors.
- `validate` accepts the saturated size `0xFFFFFFFF` on any disk, and not only on a disk too large
  for 32 bits. A host test pins that choice, and the documentation says "either size".
- `ValidateError::DuplicateRecord` carries the zero-based index of the second record among the
  four. Its documentation states that the two records need not be equal. The variant fields of
  `StartLogicalBlockAddress` and `SizeBlocks` show the value the sector holds.
- The `Display` message for `StartLogicalBlockAddress` prints `LBA` ("the protective record starts
  at LBA {n}, not 1").

## Proofs and falsification patches

Three harnesses in `src/verification.rs`, each with one patch under `falsifications/`.

| harness | what it proves |
|---|---|
| `the_scratch_range_never_touches_a_partition_or_sector_zero` | for every table of four arbitrary entries and every `want: u32`, an accepted range starts at sector 1 or later, holds 1 to `want` sectors, and contains no sector that a used entry claims |
| `the_master_boot_record_parse_is_total_and_reads_each_entry_from_its_own_bytes` | for every 512-byte sector, `parse` returns `Some` exactly when the signature is present; each entry is the type byte and two little-endian words at its own offsets; `contains` holds only for a used entry and inside its extent |
| `the_protective_master_boot_record_check_is_total` | for every sector and block count, `validate` never panics; when it accepts, the signature, the protective record at start 1, a covering size (exact or `0xFFFFFFFF`) and the absence of a second typed non-zero record hold, stated against the layout and not `validate`'s helpers |

The patches apply with `patch -p1` from the crate directory. In the staged tree each also applies
with git at no offset and no fuzz. The template's proofs gate reads a `Region:` line on every hunk,
and all three patches lack one (P0-2).

The census of 2026-12-07 records 107 mutants: 105 caught, 1 missed, 0 timeout and 1 unviable. The
missed mutant replaces `<` with `<=` in `MasterBootRecord::scratch_sector_range`. Triage classes
that mutant equivalent because at `want == gap` both arms yield the same count, so the minimum of
two values stays the same. The crate repository's `.github/mutants-exempts` carries no line for it
yet (P1-5).

## Names

At nife `fb60e9dd57`, `python3 helpers/name_release.py --draft master_boot_record` listed 18 rows.
Two read ratified: `verification` by the standing-module rule (2026-11-20 (UTC)) and
`PROTECTIVE_OPERATING_SYSTEM_TYPE` on 2026-10-27 in
[nifeos/nife#2797](https://github.com/nifeos/nife/pull/2797). The other 16 read provisional, among
them `Problem`, which the table below lists under its ruled name, `ValidateError`.
The draft table has no row for a public field or for an enum variant without a ruling, because
neither carries a `Name:` block. The other names follow here too: `entries`; `kind`, `start` and
`sectors`; `Signature`, `NoProtectiveRecord`, `DuplicateRecord { index }`,
`StartLogicalBlockAddress` and `SizeBlocks`.

Two names fail a mechanical naming check on the staged tree: the package name `master_boot_record`
ends in `d` in the template's service-model check, and the private fuzz constant
`ENTRY_TABLE_OFFSET` ends in `_OFFSET`. P0-1 fixes both without renaming a public item: the crate
root docs state the kept form for the package name, and the constant becomes
`ENTRY_TABLE_OFFSET_BYTES`. Every other mechanical naming gate passes on the public names.

| name | kind | status | proposal |
|---|---|---|---|
| `master_boot_record` | crate | ratified 2026-12-18 | no action; the standard term for sector 0 of a disk; free on crates.io |
| `protective` | module | ratified 2026-12-18 | no action |
| `record` | module (private) | provisional | ratify; the move strips the block |
| `verification` | module | ratified standing | no action |
| `PROTECTIVE_OPERATING_SYSTEM_TYPE` | item | ratified 2026-10-27 | no action; the `0xEE` constant |
| `ValidateError` | item | ratified 2026-12-26 | the error of `protective`; [the ruling](https://github.com/partsfoundry/master_boot_record/issues/24#issuecomment-8081082186) |
| `DuplicateRecord` | item (variant) | ratified 2026-12-26 | the second-record variant of `protective::ValidateError`; it keeps its `index` field and the two records need not be equal; [the ruling](https://github.com/partsfoundry/master_boot_record/issues/26#issuecomment-8100517379) |
| `SIZE_BLOCKS` | item (private) | provisional | ratify; the move strips the block |
| `START_LOGICAL_BLOCK_ADDRESS` | item (private) | provisional | ratify; the move strips the block |
| `SizeBlocks` | item | ratified 2026-12-18 | no action |
| `StartLogicalBlockAddress` | item | ratified 2026-12-18 | no action; doc alias `StartingLBA` |
| `validate` | item | ratified 2026-12-18 | no action |
| `write` | item | ratified 2026-12-18 | no action |
| `MasterBootRecord` | item | ratified 2026-12-18 | no action |
| `PartitionEntry` | item | ratified 2026-12-18 | no action |
| `contains` | item | ratified 2026-12-18 | no action; the standard library's spelling |
| `is_used` | item | ratified 2026-12-18 | no action; the standard predicate form |
| `parse` | item | ratified 2026-12-18 | no action; the common constructor name |
| `scratch_logical_block_range` | item | ratified 2026-12-18 | no action; with P1-4's unit sentence |

The fields and variants take the same pass: `entries`, `kind`, `first_logical_block_address`,
`logical_block_count`, `Signature`, `NoProtectiveRecord`, `DuplicateRecord`, `index`,
`StartLogicalBlockAddress` and `SizeBlocks`. The ruling adds P1-4's unit sentence to
`first_logical_block_address` and `logical_block_count`.

The ruling of 2026-12-18 (UTC) on
[nifeos/nife#5056](https://github.com/nifeos/nife/pull/5056#issuecomment-7826426917) ratified the
public names. It renamed three, to `first_logical_block_address`, `logical_block_count` and
`scratch_logical_block_range`, and kept the rest as built. The table and the list under it use the
ruled names. The rest of this package keeps the names and statuses that the review read.

The ruling of 2026-12-26 01:16 UTC on
[partsfoundry/master_boot_record#24](https://github.com/partsfoundry/master_boot_record/issues/24#issuecomment-8081082186)
renames `Problem` to `protective::ValidateError` before the first publish, with no alias for the old
name. The rename follows rule 10 of decision 329 (one error convention for the library crates). The
ruling also renames the name `MasterBootRecordProblem` that
`partsfoundry/globally_unique_id_partition_table` gives this type to `MasterBootRecordError`, and
ratifies both `ValidateError` and `MasterBootRecordError`
([partsfoundry/globally_unique_id_partition_table#27](https://github.com/partsfoundry/globally_unique_id_partition_table/issues/27)).

The ruling of 2026-12-26 18:43 UTC on
[partsfoundry/master_boot_record#26](https://github.com/partsfoundry/master_boot_record/issues/26#issuecomment-8100517379)
renames `protective::ValidateError::ExtraRecord` to `DuplicateRecord` before the first publish, under
the naming rule of 2026-12-25 (UTC) in [design/naming.md](../../design/naming.md) ("Shapes"). The
variant keeps its `index` field, and its documentation says the two records need not be equal. The
rename leaves no alias for the old name
([partsfoundry/master_boot_record#29](https://github.com/partsfoundry/master_boot_record/pull/29)).

## Identity values

The crate declares no `INTERFACE_ID`, no `VERSION` and no `MAGIC`.
`helpers/interface_declarations_check.py` lists `master_boot_record` in `NOT_A_FORMAT` with the
reason that the IBM PC's sector 0 is a format nife does not own and the crate reads and writes it
only through the disk. The signature `[0x55, 0xaa]` and the protective type `0xEE` belong to the
format. No value changes at the move.

## What points back into nife

The crate points nowhere into nife: no path dependency, no dev-dependency, no fixture, and no
citation of a nife path once the move strips the `Name:` blocks. Two places in the shipped text
still name nife's tree, and P1-6 deletes them: the `Cargo.toml` comment on `publish = false` cites
`crates/publish-allowlist.txt`, and the `fuzz/Cargo.toml` header speaks of the top-level `fuzz/`
and the root `Cargo.toml`. A `Name:` note in `Cargo.toml`'s manifest comment names
`designware_mobile_storage` and survives the move's strip because its marker ends a wrapped comment
line; it goes at the move.

Pointing from nife to the crate:

- the consumer manifests `crates/globally_unique_id_partition_table/Cargo.toml` and
  `kernel/Cargo.toml`, both by path;
- the fuzz workspace at `crates/master_boot_record/fuzz`, excluded in nife's root `Cargo.toml` and
  built by `script/lint` and `script/fmt`; it moves with the crate and leaves nife;
- the files the dry run lists, among them `components/src/disk_partitioner.rs`,
  `components/src/disk_surveyor.rs`, the `crates/globally_unique_id_partition_table` sources,
  `helpers/interface_declarations_check.py`, `helpers/trust_boundary_crates.tsv`,
  `helpers/vendored_name_gates.py`, `kernel/src/storage_bench.rs`,
  `kernel/src/storage_bench_recovery_and_busy.rs`, `kernel/src/storage_bench_steps.rs`,
  `packages/contracts.package.toml`, `script/verify`, `xtask/src/disk_check.rs` and
  `.github/dependabot.yml`;
- nife's mutation ledgers: `notes/mutation-testing/README.md`,
  `notes/mutation-testing/survivor-classification.md`,
  `notes/project-metrics/mutation-triage.csv` and
  `notes/project-metrics/mutation-survivor-classes.csv`.

## Findings

This branch changes no crate file. Every finding, its evidence and its fix live in
[milestone 1326](../../design/roadmap/1326-master-boot-record-outside-review.md). At the
review, the new repository's `check` and `proofs` runs were red (P0-1, P0-2). The README did not yet carry a
stranger through build, proof and falsification (P1-3). The API mixed sector and block names
(P1-4). The equivalent mutation exemption was missing from the crate repository (P1-5). Shipped
text kept three references to nife's tree (P1-6). The fuzz caller did not opt into public crash
inputs (P1-7). `scratch_sector_range` treated a zero-length protective record as protective (P2-8).
Two `BUGS` entries in the milestone covered the move tool's misses.

## What still blocks

Nothing blocks the package. The fix pull request
[partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1)
landed on 2026-12-18 as `5b870d8834`, where `check` and `proofs` passed. Nothing needs hardware:
every function is pure computation over bytes.

## Open questions

None.

## Decisions for the architect

No decision is open. The ruling of 2026-12-18 (UTC) on
[nifeos/nife#5056](https://github.com/nifeos/nife/pull/5056#issuecomment-7826426917) ruled Decision 1
of [milestone 1326](../../design/roadmap/1326-master-boot-record-outside-review.md#decisions-for-the-architect),
and the Names section above records the rulings of 2026-12-26 (UTC) on `ValidateError` and
`DuplicateRecord`. Clearing
this package is [not the architect's decision](../crate-reviews.md#clearing-a-package).

## Recommendation

Clear the package. The ruling of 2026-12-18 (UTC) on
[nifeos/nife#5056](https://github.com/nifeos/nife/pull/5056#issuecomment-7826426917) settled
Decision 1, and the fix pull request
[partsfoundry/master_boot_record#1](https://github.com/partsfoundry/master_boot_record/pull/1)
merged on 2026-12-18 as `5b870d8834`, where `check` and `proofs` passed. The crate builds, proves
and applies its patches on its own, points nowhere into nife and needs no hardware check.

