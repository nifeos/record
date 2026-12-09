# 1212 appendix: the names

The names these changes add were ratified on 2026-12-09 (UTC), as [the milestone's names section](../1212-jh7110-clock-and-reset-release-review.md#names) records. Three come from D2 to D4: the plan
type with the two identifier newtypes, the property struct, and the iterator with its item. The
rest are the error enum and its variants (D5), the clock word (D7), the `Domain` constructor (D9),
the names of D10 and the window struct (D11). partsfoundry/jh7110_clock_and_reset#17 adds
`clock_physical_address`, `reset_bit_physical_addresses`, `ResetBitPhysicalAddresses`, `is_from_tree`,
`locate`, `fallback`, `SpellingOfAnotherWindow` and `with_transmit_parent`.

P1-5 adds `TransmitParent`, its two variants and `TransmitParent::step`.

D3, ruled 2026-12-08 (UTC), option D, adds `DeviceProperties::new`, `with_clocks`, `with_resets`, `clocks` and `resets`.

`base_physical_address` here (D11) and `start` in `device_tree_blob`'s `Region` name the same value; both stand.

Ruled 2026-12-09 (UTC): `ResetBitPhysicalAddresses` and `reset_bit_physical_addresses` (the fields
stay), `Error::RegisterEntriesAbsent`, the field `pointer_handle` with `#[doc(alias = "phandle")]` on
every public field that held a `phandle`, and the field `clock` of `Error::TransmitParentNotAnInput`.
The constant `GMAC0_TRANSMIT_PARENT_REDUCED_MEDIA_INDEPENDENT_INTERFACE_RTX` is withdrawn, and
`TransmitParent::ReducedMediaIndependentInterfaceRtx` is the one name for that input.
