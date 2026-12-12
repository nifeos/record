# The names round

An appendix to [the milestone](../1145-e1000e-release-review.md), listing the four groups of the
names round of `e1000e_ethernet`'s public names. Option A carried each group. partsfoundry/e1000e_ethernet#61 builds the renames,
as partsfoundry/e1000e_ethernet@825c8230.

- Group 1, the data plane and its errors, ruled 2026-11-30 (UTC). Ratified as built: `try_new`,
  `region`, `stop`, `dropped_for_lack_of_room`, `StartError::DeviceRunning`,
  `StartError::BusMasteringDisabled` and `TransmitError::NotStarted`. Renamed: `device` and
  `device_mut` to `registers` and `registers_mut`, `DeviceDidNotStop` to `StopError` (with
  `Display` and `core::error::Error`), and `into_device` to `into_inner`.
  `designware_ethernet_quality_of_service` matches: its `channel` is `registers`, and it takes
  `StopError`.
- Group 2, the region and the flush, ruled 2026-12-01 (UTC).
  `DirectMemoryAccessRegion::bus_address() -> u64` is `direct_memory_access_bus_address()`,
  returning `VirtualDeviceAddress`, with the aliases "bus address" and `dma_addr_t`, here and in
  `designware_ethernet_quality_of_service`. Ratified as built: `FlushSupport::barrier` and
  `EmptiedRings::ForeignReceiveRing { base }`.
- Group 3, the link and the sequence, ruled 2026-12-01 (UTC). Ratified as built: the `link`
  module, the `LinkSpeed` variants and `megabits_per_second`, `LinkReport`,
  `check_for_copper_link`, `is_link_up`, `PlatformLatencyTolerance`,
  `SUNRISE_POINT_SETTLE_MILLISECONDS`, `LinkWatch::new`, `LinkWatch::is_check_due`, the
  `AdvertisedSpeeds` variants that end in `Only`, `EnergyEfficientEthernetNotDisabled`,
  `LatencyToleranceReported` and `sequence::Error::LatencyToleranceOutOfRange`. Renamed:
  `LinkReport::Up`'s `is_full_duplex` to `full_duplex`, `link_status_changed` to
  `note_link_status_change`, `AdvertisedSpeeds::Every` to `All`, `PointerGapRaised { from }` to
  `{ previous }`, and `LinkPhysicalLayerDeviceAccessFailed { error }` to `{ source }`.
  The root `MAXIMUM_FRAME_BYTES` replaces `link::MAXIMUM_FRAME_SIZE_BYTES`.
  `designware_ethernet_quality_of_service`'s `Speed` variants take the `LinkSpeed` names.
- Group 4, the interrupt and register constants, ruled 2026-12-01 (UTC). Ratified as built: the
  interrupt constants, the four `*_REGISTER` names, the three `*_REGISTER_VALUE` names and
  `enable_receive_interrupts`. Renamed: `acknowledge_interrupt` to
  `read_and_clear_interrupt_causes`, with the alias `ICR`.
