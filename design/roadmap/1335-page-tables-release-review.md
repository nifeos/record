---
status: PARTIAL
raised: 2026-12-26
milestone_dependencies: 1129, 1104
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1335. `page_tables`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/page_tables` at commit
`9c733951b5dc18e9ad0a7b04d9ad69d299ea7f53`, version `0.1.0-pre.1`, untagged, under milestone 1129
(the combine review: each crate's interface against the best in its space), whose
[block](1129-crate-interfaces-best-in-class.md) sets its form. The baseline is milestone 1104
(`paging`: what an outside maintainer would fix before the move),
[its block](1104-paging-outside-review.md) and the cleared package
[`notes/crate-reviews/page-tables.md`](../../notes/crate-reviews/page-tables.md). The crate moved
to partsfoundry on 2026-12-19 (UTC). The package, the six formats, the 40 Kani harnesses, the 40
falsification patches, the five host-test patches and the names ratified as built on 2026-11-20 (UTC)
stay closed. The review
adds no P0 change to the format encodings and reopens one ratified name, `MapError`, under rule 10
of §329 (one error convention for the library crates).

Reuse: the prior-art table and milestone 1104's reading of Linux v6.12 and BSD `pmap(9)`
interfaces.

## The combine question

The combine question's verdict is that the crate stays standalone. A stranger building page
tables for a kernel, hypervisor or bootloader takes one crate for six formats: aarch64, Sv39, the
T-Head Sv39 variant, IA-32e, VT-d and AMD-Vi. The crate carries the shared walk, the TLB obligation
and the IOMMU device-table entries. `memory_address_kinds` stays a crate of its own under decision 1
of milestone 200 (a virtual address and a physical address stop being the same type), because more
than one repository uses its three address types. No other partsfoundry crate provides this walk or
these formats, so no fold has a subject.

## Finding status

- P0-1, `MapError` is exhaustive: Open.
- P0-2, `MapError` does not follow rule 10 of §329: Open.
- P0-3, seven compile-time check constants are public: Open.
- P0-4, `DirectMemoryAccessRegion`, `WalkStep` and `PageTable` expose public fields: Open.
- P0-5, `MapError::WrongHalf` folds three causes and caps the IOMMU range: Open.
- P0-6, the encoders silently mask a physical address outside the format's field: Open.
- P0-7, the AMD-Vi device-table constructors answer `Option` for a refusal: Open.
- P1-1, common traits are missing: Open.
- P1-2, the crate page and most public items have no example: Open.
- P1-3, no fallible function has an `# Errors` section: Open.
- P1-4, the package ships the repository's own files: Open.
- P2-1, types from `memory_address_kinds` 0.1.0-pre.1 appear in signatures: Open.
- P2-2, no Kani harness names `Sv39Mae` or the AMD-Vi leaf and directory entries: Open.

## Open decisions

§329 settles D1, D2 and D7, and the refusals in D5 and D6. The rest of D3 to D6 and D8 is open, each
with its recommendation in [the door list](#one-way-doors). A names round follows their rulings.

## Goal

A stranger who writes a kernel, hypervisor or bootloader picks this crate over one per architecture
or one with no TLB obligation. Its one interface builds and walks tables for six hardware formats,
with typed addresses, a flush token a caller cannot drop
quietly, and proofs for the address arithmetic and encodings. Its one error has the name `Error`, can grow without a break, and names each cause. Its values can grow, and its documentation starts from an example and lists each refusal.

## What the review read and ran

[The appendix](1335-page-tables-release-review/what-was-checked.md) names each file read, each
command and its result, and each comparator claim.
[The guidelines table](1335-page-tables-release-review/api-guidelines.md) gives a verdict on each
of the 54 items.

## Prior art

Measured from the crates.io API on 2026-12-26 (UTC). A stranger builds and walks page tables for
CPU or IOMMU formats in a `no_std` program. Two Rust crates draw over 10,000
downloads in 90 days. The review ranks three by 90-day downloads and adds the fourth matching crate
as a neighbor. `x86_64`
released a 0.16.0 release candidate on 2026-09-24; the review reads its newest stable version,
0.15.5.

| crate or system | role | version read | total | 90 days | reverse dependencies | version read released |
|---|---|---|---|---|---|---|
| `x86_64` | ranked 1: IA-32e paging, addresses and registers | 0.15.5 | 6,634,763 | 1,269,472 | 86 | 2026-07-11 |
| `aarch64-paging` | ranked 2: the AArch64 VMSA, stage 1 and stage 2 | 0.12.3 | 253,943 | 18,772 | 3 | 2026-10-22 |
| `page_table_entry` | ranked 3: entry encodings and a generic entry trait for five architectures | 0.6.2 | 144,800 | 8,695 | 13 | 2026-10-19 |
| `page_table_multiarch` | neighbor: the generic walk over those entry types, with a cursor | 0.6.2 | 121,673 | 6,955 | 3 | 2026-10-19 |
| `memory_address_kinds` | integration: the three address types every signature names, not on crates.io | 0.1.0-pre.1 | | | | 2026-12-09 |
| `moho_abi` | integration: the cross-check development dependency, not on crates.io | 0.1.0-pre.4 | | | | 2026-12-26 |
| `embedded-hal` | integration: measured, no page-table trait | 1.0.0 | 45,181,922 | 12,180,886 | 1,939 | 2024-01-09 |
| Linux `arch/*/include/asm/pgtable*.h`, `mm/memory.c` | outside Rust: read in milestone 1104 | v6.12 | | | | |
| OpenBSD and FreeBSD `pmap(9)` | outside Rust: read in milestone 1104 | as 1104 names | | | | |

### What `page_tables` does better

- Than `x86_64`: one walk serves six formats, two of them IOMMU formats. `x86_64` covers IA-32e
  alone. Its mapping call is `unsafe`, its flags are arbitrary bitflags, and its `MapperFlush` has
  a safe `ignore()`. This crate's `map` is safe, its constructors cannot form a writable and
  executable mapping, and its flush token panics if dropped.
- Than `aarch64-paging`: it covers six formats and two IOMMU formats with no `alloc` feature and no
  dependency beyond `memory_address_kinds`. Kani proves the aarch64, Sv39, IA-32e and VT-d leaf
  encodings; P2-2 names the encodings without a harness. A removed mapping returns a token the caller
  must discharge.
- Than `page_table_entry`: it includes the walk, the allocator seam and the TLB obligation, not the
  entry words alone. It types addresses, refuses writable and executable constructors, and encodes
  the two IOMMU formats.
- Than `page_table_multiarch`: it encodes VT-d and AMD-Vi as well as four CPU formats, types the
  three address kinds, and proves the address arithmetic and the encodings P2-2 does not list.
  `page_table_multiarch`'s cursor flushes the TLB on drop, so a caller cannot forget the flush
  either, and this crate's token panics on drop. The comparator has a frame callback and range
  remapping; this crate's `BUGS` records no range walk or iterator.
- Than Linux v6.12 and the BSD `pmap(9)`: it is a reusable `no_std` library with one interface for
  six formats and machine-checked proofs. Those kernels implement one interface per architecture
  inside the kernel itself.

## The items

Effort is XS (under an hour), S (half a day), M (a day or two) or L (longer). Each P0 changes what
0.1.0 publishes as a name, a shape or a behavior a caller matches and blocks the first publish.
P1 items come before the first release. P2 items may follow.

### P0: the 0.1.0 interface

#### P0-1. `MapError` is exhaustive

Verified in source (C-GOOD-ERR).
`MapError` has ten variants and no `#[non_exhaustive]`, so a new variant breaks every match. Rule 4
of §329 (one error convention for the library crates) marks every public error enum and each
variant with named fields. The crate's other public enums are value sets or result kinds;
`MapError` is its one error enum. `WalkEnd` and `NextMapped` can grow, so D8 asks whether they
take `#[non_exhaustive]`. Change: add `#[non_exhaustive]` to `MapError`. Door:
settled by §329 rule 4 (recorded as D1). Effort: S.

#### P0-2. `MapError` does not follow rule 10 of §329

Verified in source and against decision 0329.
The crate has one error family, `MapError`. Rule 10 of §329, ruled 2026-12-25 (UTC), names a crate's
or module's one error family `Error`, and a type for a bad value after the value. The architect ratified `MapError` as built on 2026-11-20 (UTC), before that rule, so the release
review lists it under the recheck rule of milestone 1129. `aarch64-paging` names its one error enum
`MapError`, while `x86_64` uses value names such as `VirtAddrNotValid`. The crate has no module
that makes `Map` plain. Change: rename `MapError` to `Error` in the crate root, `src/mapper.rs`,
the documentation, examples, tests and `README.md`, with no alias for the old name. Door: settled
by §329 rule 10 (recorded as D2). The rename needs one line from the architect to confirm it.
Effort: S.

#### P0-3. Seven compile-time check constants are public

Verified in source (C-HIDDEN).
`aarch64::THE_DESCRIPTOR_FIELDS_SHARE_NO_BIT`,
`sv39::THE_PAGE_TABLE_ENTRY_FIELDS_SHARE_NO_BIT`,
`sv39::THE_MEMORY_TYPE_BITS_SHARE_NO_BIT`, `x86_64::THE_ENTRY_FIELDS_SHARE_NO_BIT`,
`x86_64::THE_VTD_ENTRY_FIELDS_SHARE_NO_BIT`,
`x86_64::THE_AMD_VI_ENTRY_FIELDS_SHARE_NO_BIT` and
`x86_64::THE_DEVICE_TABLE_ENTRY_FIELDS_SHARE_NO_BIT` are `pub const ...: ()` values with provisional
names. Each exists only so a compile-time `assert_share_no_bit!` runs, and no other item returns or
accepts it. `flags.rs` keeps its twin `THE_ACCESS_BITS_SHARE_NO_BIT` as `pub(crate)`. These seven
are public and documented. Change: make all seven `pub(crate)`,
as the `flags.rs` constant is. Either way `design/naming.md` ends each name `_DO_NOT_OVERLAP` with
no leading `THE_`. A private one needs `#[allow(dead_code)]`. Door: one-way at publish (D3). Recommend making them crate-private;
alternative: keep them public under a names-round ruling. Effort: XS.

#### P0-4. `DirectMemoryAccessRegion`, `WalkStep` and `PageTable` expose public fields

Verified in source (C-STRUCT-PRIVATE, C-CTOR).
`DirectMemoryAccessRegion` has public `base`, `size` and `writable` fields and no constructor.
`WalkStep` has public `table`, `index` and `entry` fields. `PageTable` has a public `entries` field,
which the README's `BUGS` says lets a caller bypass the format. None carries `#[non_exhaustive]`, so
a later field breaks every literal, pattern and function naming them all. `WalkStep` holds an
entry decoded from a table, so the documentation standard's rule for decoded input applies, as
[1210 D3](1210-static-elf-release-review.md#one-way-doors) and
[1211 D5](1211-pci-configuration-space-release-review.md#one-way-doors) record. For the other two the
reason is C-STRUCT-PRIVATE and the stricter choice.
Change: private fields with const accessors for `DirectMemoryAccessRegion` (`base`, `size`,
`writable`) and a constructor `DirectMemoryAccessRegion::new(base, size, writable)`; private fields
with const accessors on `WalkStep` (`table`, `index`, `entry`); private `PageTable::entries` with
`entries(&self) -> &[u64; ENTRIES]`. Door: one-way (D4). Recommend private fields with accessors;
alternative: add `#[non_exhaustive]` and keep the fields public; alternative: keep them. Effort: S.

#### P0-5. `MapError::WrongHalf` folds three causes and caps the IOMMU range

Verified in source and in the README's `BUGS` (C-GOOD-ERR).
`PageFormat::is_in_half` is false for an address in the other half and for a non-canonical address,
and both return `MapError::WrongHalf`. `Vtd::SPLIT_SHIFT` and `AmdVi::SPLIT_SHIFT` are 47, a CPU
half split the IOMMU formats do not have, so a four-level I/O virtual address above 128 TiB gets
`WrongHalf`. The README's `BUGS` says that error names a concept I/O virtual addresses lack. Rule 5
of §329 gives each cause its own variant. Change: keep `WrongHalf` for an address in the other
half, add `NotCanonical` for an address outside the format's virtual range, and set `SPLIT_SHIFT`
to 48 and `LOW_HALF_MAPPING_END` to `1 << 48` for `Vtd` and `AmdVi` to admit the four-level range.
For a CPU format `NotCanonical` covers an address between the halves; for `Vtd` and `AmdVi` it
covers an address at or above `LOW_HALF_MAPPING_END`. One variant covers both: each is an address
outside the format's range. Add `NotCanonical` to `WalkEnd` too, which answers
`OtherHalf` for both today. Door: §329 rule 5 settles the split (recorded as D5); the IOMMU
ceiling stays open. Recommend setting `SPLIT_SHIFT` to 48 for `Vtd` and `AmdVi`; alternative:
keep 47 and document the limit. Effort: S.

#### P0-6. The encoders silently mask a physical address outside the format's field

Verified in source (C-VALIDATE, §329 rule 1).
Each format masks a physical address to its descriptor field in `table_entry`, `leaf_entry` and
`block_entry`. `Mapper::map`, `map_block`, `map_range` and `map_span` check alignment and virtual range, and check
no physical width. A frame or physical address with a bit above the field returns `Ok` and maps a
different low frame. `build_identity_domain` refuses such a region with `WrongHalf`, because it
maps each page at its own address, but has the same gap for a table frame. `fresh_table` checks
only alignment on an allocated table frame. The `x86_64` crate's `PhysAddr::new` panics and
`try_new` returns `PhysAddrNotValid` for a bit in 63 to 52, and this crate's own IOMMU
device-table constructors answer `None` for a root outside their mask (P0-7). Change: expose the
field as a `PageFormat` item, for example `PHYSICAL_ADDRESS_MASK`, and add a `MapError` variant
such as `PhysicalAddressOutOfRange`. Check each physical address and each allocator frame before
encoding it. Door: §329 rule 1 settles that a too-wide address is refused (recorded as D6);
whether `PageFormat` exposes the mask stays open. Recommend exposing the mask; alternative: keep it
private. Effort: M.

#### P0-7. The AMD-Vi device-table constructors answer `Option` for a refusal

Verified in source.
`AmdVi::device_table_entry` and `AmdVi::blocked_device_table_entry` return `Option<[u64; 4]>` and
give `None` for a root that is unaligned or has a bit above the field. Rule 1 of §329 reserves
`Option` for an absence with one cause, and here the input decides a refusal with two causes.
Change: return a `Result` with the crate's error, `Misaligned` for an unaligned root and the
variant of P0-6 for one that is too wide, and add an `# Errors` section to each.
`Mapper::unlink_table` keeps its `Option`: the walk never passes through `table`. Door: settled by
§329 rule 1 (recorded as D7). Effort: S.

### P1 and P2

The P1 and P2 items are in [the appendix](1335-page-tables-release-review/later-items.md). Each P1
is a fix before the first release, and each P2 is an addition or a later change.

### Measured performance

Not run. [Axis 9](1335-page-tables-release-review/what-was-checked.md#the-comparison-on-the-axes) says why.

## One-way doors

- D1, the error enum's growth (P0-1). Ruled by §329 rule 4: every public error enum is
  `#[non_exhaustive]`.
- D2, the error type's name (P0-2). Ruled by §329 rule 10 (2026-12-25 UTC): a crate's one error
  family is `Error`. The rename needs one line from the architect to confirm it.
- D3, the compile-time check constants (P0-3). Open. Recommend A, make the seven constants
  `pub(crate)`, as `THE_ACCESS_BITS_SHARE_NO_BIT` already is. B keeps them public and sends their
  names to the names round. Removing a public item after publish breaks; before publish it is
  free.
- D4, the public fields (P0-4). Open. Recommend A, private fields with accessors and a constructor
  for `DirectMemoryAccessRegion`. B adds `#[non_exhaustive]` to the three structs and keeps the
  fields public. C keeps them. A follows the stricter choice. A and B both stop literal
  construction and change current call sites; before 0.1.0 the change is cheapest.
- D5, the `WrongHalf` causes and the IOMMU ceiling (P0-5). §329 rule 5 decides the split of
  `NotCanonical` from `WrongHalf`. Open: the IOMMU ceiling. Recommend A, set `SPLIT_SHIFT` to 48
  for `Vtd` and `AmdVi`, and let `NotCanonical` cover an address at or above
  `LOW_HALF_MAPPING_END`. B keeps 47 and documents the limit.
- D6, the physical address width (P0-6). §329 rule 1 decides that a too-wide address is refused.
  Open: whether `PageFormat` exposes the mask. Recommend A, expose it, so a caller can check an
  address first. B keeps it private and compares the decoded address with the one given.
- D7, the device-table constructors (P0-7). Ruled by §329 rule 1.
- D8, the exhaustive result enums (P0-1, P0-5). Open. `WalkEnd` and `NextMapped` are public result
  kinds with no `#[non_exhaustive]`, and P0-5 adds a variant to `WalkEnd`. Recommend A, mark both
  `#[non_exhaustive]`. B keeps them exhaustive and accepts a break on a new variant. `Half` and
  `PageSize` stay exhaustive: closed sets of the two halves and the page sizes hardware defines.

## Names

The names ratified as built on 2026-11-20 (UTC) stand, except `MapError`, which rule 10 of §329
reopens (D2). The seven compile-time check constants were never ratified, and P0-3 recommends
making them crate-private. The public names added after the ratification are provisional and wait for a names
round: `MapError::ReservedPage`, `PageFormat::LOW_HALF_MAPPING_END`, `PageSize::size_bytes`,
`NextMapped`, `Mapper::next_mapped` and `VirtualAddressKind` with its methods `new` and `get`.
[The appendix](1335-page-tables-release-review/provisional-names.md) lists them and the names the
recommended changes add.

## Evidence for the shared decisions

[The appendix](1335-page-tables-release-review/shared-decisions.md) gives this crate's evidence for
each shared decision of milestone 1129.

## Follow-on

- **Outstanding.** The seven P0 and four P1 findings, and rulings for D3 to D6 and D8, before the
  first publish.
- **Outstanding.** The names round that ratifies the provisional public names and the names D3 to
  D6 add.
- **Recorded.** The limits the crate's README `BUGS` names: no permission change on a live mapping,
  no `unmap_block`, no range walk and no reclamation of an emptied table. It also names the public
  raw table words, the Sv39 and IOMMU limits, and the five host-test patches replayed by hand.
- **Recorded.** P2-1, the dependency on `memory_address_kinds` 0.1.0-pre.1, which waits on that
  crate's first release; and P2-2, the missing Kani harnesses for `Sv39Mae` and the AMD-Vi leaf and
  directory entries.
- **Recorded.** The first release of `page_tables` 0.1.0, which
  [partsfoundry/page_tables#38](https://github.com/partsfoundry/page_tables/issues/38) and
  [partsfoundry/page_tables#39](https://github.com/partsfoundry/page_tables/issues/39) hold.

## Done when

The review is done once its P0, P1 and P2 items read Done or Will not fix, D1 to D8 have rulings,
the names round has ratified its new names, and `script/review-status` lists BUILT.

## BUGS

- The review ran no Kani, mutation, fuzz or bare-metal build and no benchmark. It read commit
  `9c73395`, not a published archive, and the crate has no tag.
- The Linux and BSD comparison reuses milestone 1104's reading and was not re-read.
- The `TranslationLookasideBufferFlush` destructor panics to enforce its obligation, a deliberate
  departure from C-DTOR-FAIL. Its documentation explains it, and no finding asks to remove it.
- The crates.io figures are a point reading and will drift.

## Index row

The release review of `page_tables` against `x86_64` 0.15.5, `aarch64-paging` 0.12.3,
`page_table_entry` 0.6.2 and `page_table_multiarch` 0.6.2, with `memory_address_kinds`, `moho_abi`
and `embedded-hal` in the table and Linux v6.12 and BSD `pmap(9)` reused from 1104. It finds that
the crate stays standalone. Seven P0 findings block 0.1.0. `MapError` is exhaustive and named
against rule 10, `WrongHalf` folds three causes and caps the IOMMU range, and two device-table
constructors answer `Option` for a refusal. Seven compile-time check constants are public, three
public structs expose fields, and the encoders silently mask a too-wide address. Four P1 and two P2
items follow. §329 settles D1, D2 and D7; D3 to D6 and D8 wait for the architect, and the block reads
PARTIAL.
