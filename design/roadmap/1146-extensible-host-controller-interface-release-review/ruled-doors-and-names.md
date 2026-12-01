# Ruled doors and names

An appendix to [the milestone](../1146-extensible-host-controller-interface-release-review.md).
Each entry below is the rule in force. Pull request numbers are in
`partsfoundry/extensible_host_controller_interface`.

## One-way doors

The architect ruled each door on 2026-12-01 (UTC), as built on `main` at `400da20`.

- D1, the exhaustive types (P0-1): ruled 2026-12-01 (UTC), as built. `Event`, each of its
  struct-like variants, `TransferRequestBlockPlacement` and `DebounceVerdict` are
  `#[non_exhaustive]`; a later release can drop the attribute without breaking a caller. Built in
  `partsfoundry/extensible_host_controller_interface#29`.
- D2, the completion code's type (P0-1): ruled 2026-12-01 (UTC), as built. `CompletionCode(u8)`,
  with the ratified names as associated constants and `name()` as a method, keeps every byte, the
  vendor ranges included. Built in #29.
- D3, `Capabilities` and `SupportedProtocol` (P0-2): ruled 2026-12-01 (UTC), as built. Both are
  `#[non_exhaustive]`, with private fields read through methods named after the old fields. Built
  in #29.
- D4, `direct_memory_access` (P0-3): ruled 2026-12-01 (UTC), as built. The crate fixes no memory
  layout; the boot-keyboard layout lives in `examples/boot_keyboard_layout.rs`. Built in #29.
- D5, the data direction (P0-4): ruled 2026-12-01 (UTC), as built. `Direction` (`In`, `Out`) on
  the data and status builders, as `TransferType` is on `setup`. Built in #29.
- D6, newtypes for slot, device context index, port and speed (P0-5): ruled 2026-12-01 (UTC), as
  built. `SlotId`, `DeviceContextIndex`, `PortNumber` and `PortSpeed`, each with a `new` that
  refuses reserved values and a `get`; `PortSpeed` stays open. Built in #29.
- D7, the doorbell bound (P0-6): ruled 2026-12-01 (UTC), as built. `doorbell` returns
  `Option<u64>`, `None` past the last slot, matching its siblings. Built in #29.
- D8, the TRB's field (P0-7): ruled 2026-12-01 (UTC), as built. The field is private, read and
  built through `from_double_words`, `double_words` and `interrupt_on_completion`. Built in #29,
  with the two word accessors renamed in #36.
- D9, the refusals (P0-8): ruled 2026-12-01 (UTC), as built, in the shape of
  [decision 0329](../../decisions/0329-one-error-convention-for-the-library-crates.md).
  `ProducerRing::complete` returns `Result<(), CompleteError>`, whose unit variants `Stale` and
  `Foreign` tell a reported, overwritten or unplaced entry from an address outside the ring.
  `registers::find_extended` returns `Result<Option<u64>, FindExtendedError>`: `Ok(None)` is an
  absent id or the list's end, and every refusal has a position, so `FindExtendedError` is rule 6's
  struct with a private `offset` and a `kind()` of `FindExtendedErrorKind` (`OutsideLimit`,
  `TooManyHops`). The two types stay apart under rule 8, since their causes do not overlap. Each
  is `#[non_exhaustive]` with `Display` and `core::error::Error`. Built in
  `partsfoundry/extensible_host_controller_interface#35`.
- D10, the TRB length (P2-1): ruled 2026-12-01 (UTC), as built, in place of the review's
  recommendation to keep `u16`, since `normal` is already the bulk builder. `data`, `normal` and
  `fits_one_transfer_request_block` take a `TransferByteCount` over `u32`, which holds 0 to 65,536
  bytes and refuses more, so the builders stay infallible. Built in #34 and named in #37.
- D11, the unchecked enqueue (P0-9): ruled 2026-12-01 (UTC), as built. Only `try_enqueue` is
  public for 0.1.0; a later release can publish `enqueue` without breaking a caller. Built in #29.

## Names

Ratified 2026-11-30 (UTC), as built, the names the review's changes brought:

- `Direction` (`In`, `Out`); `SlotId`, `DeviceContextIndex`, `PortNumber` and `PortSpeed`, each
  with `new` and `get`; `CompletionCode` with `name`; `TransferRequestBlock::interrupt_on_completion`;
  `Capabilities::has_64_bit_addressing` and `Capabilities::maximum_event_ring_segments`; and
  `Event::HostController`.
- `TransferRequestBlock::from_double_words` and `double_words`, with `#[doc(alias = "Dword")]`,
  in place of `from_dwords` and `dwords`.
- The event variants of `partsfoundry/extensible_host_controller_interface#33`, as built, with
  `Event::EventData`'s `transferred_bytes` and `Event::Transfer`'s `residual_bytes` in place of
  `transferred` and `residual`.
- `CompleteError` (`Stale`, `Foreign`), `NewRingError` (`EntriesOutOfRange`),
  `FindExtendedError` (`kind`, `offset`), `FindExtendedErrorKind` (`OutsideLimit`,
  `TooManyHops`), and `ProducerRing::try_new` and `EventRing::try_new`.
- `TransferByteCount`, with `new`, `get` and `#[doc(alias = "Transfer Length")]`, in place of
  `TransferLength`.
