# 1335 appendix: the names

An appendix to [the milestone](../1335-page-tables-release-review.md). It lists the names this
review finds provisional and the names its changes add. All are provisional until a
names round rules them.

The public names added after the ratification of 2026-11-20 (UTC) and not yet ruled:

- `MapError::ReservedPage` (minted 2026-12-08).
- `PageFormat::LOW_HALF_MAPPING_END` (minted 2026-12-08).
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
with no leading `THE_`.

The names the changes add:

- `Error` (D2, P0-2), in place of `MapError` under rule 10, confirmed 2026-12-27 (UTC).
- `DirectMemoryAccessRegion::new`, `base`, `size` and `writable` (P0-4), under D4 option A.
- `WalkStep::table`, `index` and `entry` (P0-4), under D4 option A.
- `PageTable::entries` (P0-4), as a method over the private field, under D4 option A.
- `MapError::NotCanonical` and `WalkEnd::NotCanonical` (D5, P0-5).
- `MapError::VirtualAddressMisaligned`, `MapError::PhysicalAddressMisaligned`,
  `MapError::SpanLengthMisaligned` and `MapError::FrameMisaligned` (P0-5), in place of
  `MapError::Misaligned` for its four causes; D5 confirmed the end of `Misaligned` on
  2026-12-27 (UTC). `PhysicalAddressMisaligned` also answers an unaligned region base in
  `grant_pages` and an unaligned device-table root (P0-7).
- One variant for a physical run that overflows and one for a table in a block's slot (P0-5),
  confirmed by D5. `BadRegion` and `AlreadyMapped` answer them today and keep their names for the
  other cause.
- `MapError::MapperHalfNotLow` (P0-5), for the `next_mapped` refusal of a high-half mapper.
- `PageFormat::PHYSICAL_ADDRESS_MASK` (D6, P0-6), ruled on 2026-12-27 (UTC), and
  `MapError::PhysicalAddressOutOfRange` (P0-6), the provisional name of the refusal that
  decision 0329 rule 1 settles.

The review adds no other public type, function or constant.
