# 1335 appendix: the names

An appendix to [the milestone](../1335-page-tables-release-review.md). It lists the names this
review finds provisional and the names its changes add. The names round of 2026-12-30 (UTC) at
[comment 8236952008](https://github.com/nifeos/record/pull/1090#issuecomment-8236952008) ratified
every public name below, with two changes: `DirectMemoryAccessRegion::size` becomes `size_bytes`
and `PageFormat::LOW_HALF_MAPPING_END` becomes `LOW_HALF_MAPPING_END_VIRTUAL_ADDRESS`. The rulings
of 2026-12-27 (UTC) named the ones the door list records, and
[partsfoundry/page_tables#62](https://github.com/partsfoundry/page_tables/issues/62) makes the two
changes in the crate.

The public names added after the ratification of 2026-11-20 (UTC), ratified at the names round:

- `Error::ReservedPage` (minted 2026-12-08).
- `PageFormat::LOW_HALF_MAPPING_END_VIRTUAL_ADDRESS` (minted 2026-12-08 as `LOW_HALF_MAPPING_END`,
  renamed by the names round), named by D5's ruling of 2026-12-27 (UTC).
- `PageSize::size_bytes` (minted 2026-12-09).
- `NextMapped` and its variants `Page`, `Gap` and `End`, with fields `virtual_address`, `flags` and
  `resume` (minted 2026-12-10).
- `Mapper::next_mapped` (minted 2026-12-10).
- `VirtualAddressKind` and its methods `new` and `get` (minted 2026-12-24).

Seven constants minted 2026-10-31 (UTC) stayed provisional through that round:
`THE_DESCRIPTOR_FIELDS_SHARE_NO_BIT`, `THE_PAGE_TABLE_ENTRY_FIELDS_SHARE_NO_BIT`,
`THE_MEMORY_TYPE_BITS_SHARE_NO_BIT`, `THE_ENTRY_FIELDS_SHARE_NO_BIT`,
`THE_VTD_ENTRY_FIELDS_SHARE_NO_BIT`, `THE_AMD_VI_ENTRY_FIELDS_SHARE_NO_BIT` and
`THE_DEVICE_TABLE_ENTRY_FIELDS_SHARE_NO_BIT`. D3, ruled on 2026-12-27 (UTC), makes them
`pub(crate)`, named as `design/naming.md` settles: an assertion constant ends `_DO_NOT_OVERLAP`
with no leading `THE_`. The crate carries the seven names `DESCRIPTOR_FIELDS_DO_NOT_OVERLAP`,
`PAGE_TABLE_ENTRY_FIELDS_DO_NOT_OVERLAP`, `MEMORY_TYPE_BITS_DO_NOT_OVERLAP`,
`ENTRY_FIELDS_DO_NOT_OVERLAP`, `VTD_ENTRY_FIELDS_DO_NOT_OVERLAP`,
`AMD_VI_ENTRY_FIELDS_DO_NOT_OVERLAP` and `DEVICE_TABLE_ENTRY_FIELDS_DO_NOT_OVERLAP`.

The names the changes add, ratified by the rulings of 2026-12-27 (UTC) and the names round:

- `Error` (D2, P0-2), in place of `MapError` under rule 10, confirmed 2026-12-27 (UTC).
- `DirectMemoryAccessRegion::new`, `base`, `size_bytes` and `is_writable` (P0-4), under D4 option A.
  D4's ruling spells the accessor `writable` and the size `size`; the crate keeps `is_writable`,
  which `design/naming.md` gives and the crate's `question_shape.py` check enforces, and the names
  round ratifies it and renames the size to `size_bytes`.
- `WalkStep::table`, `index` and `entry` (P0-4), under D4 option A.
- `PageTable::entries` (P0-4), as a method over the private field, under D4 option A.
- `Error::NotCanonical` and `WalkEnd::NotCanonical` (D5, P0-5); the ruling of 2026-12-30 (UTC) at
  [partsfoundry/page_tables#60](https://github.com/partsfoundry/page_tables/pull/60#issuecomment-8211044099)
  approved `WalkEnd::NotCanonical`.
- `Error::VirtualAddressMisaligned`, `Error::PhysicalAddressMisaligned`,
  `Error::SpanLengthMisaligned` and `Error::FrameMisaligned` (P0-5), in place of
  `Error::Misaligned` for its four causes; D5 confirmed the end of `Misaligned` on
  2026-12-27 (UTC). `PhysicalAddressMisaligned` also answers an unaligned region base in
  `grant_pages` and an unaligned device-table root (P0-7).
- `Error::PhysicalRegionOverflow` and `Error::TableInBlockSlot` (P0-5), the second causes of
  `BadRegion` and `AlreadyMapped`, confirmed by D5. `BadRegion` and `AlreadyMapped` keep their
  names for the other cause.
- `Error::MapperHalfNotLow` (P0-5), for the `next_mapped` refusal of a high-half mapper.
- `PageFormat::PHYSICAL_ADDRESS_MASK` (D6, P0-6), ruled on 2026-12-27 (UTC), and
  `Error::PhysicalAddressOutOfRange` (P0-6), the refusal that decision 0329 rule 1 settles.

The review adds no other public type, function or constant.
