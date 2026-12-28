# 1333 appendix: the names

An appendix to [the milestone](../1333-jh7110-audio-output-release-review.md). It lists the names
this review adds or changes. The ruling of 2026-12-25 (UTC) on
[partsfoundry/jh7110_audio_output#24](https://github.com/partsfoundry/jh7110_audio_output/issues/24#issuecomment-8056098303)
ratifies each public one, with the six missing-field variants named `Missing*` as below. They are:

- `Divider`, `Divider::new` and `Divider::get`.
- The six new `ChainError` variants of P0-2: `ZeroBlockFrames`, `TooManyBlockFrames`,
  `DescriptorsNotAligned`, `RingNotAligned`, `DescriptorsOutsideRegion` and `RingOutsideRegion`.
- The six new `ChainError` variants of P0-9: `MissingRegionBase`, `MissingRegionSize`,
  `MissingDescriptors`, `MissingRing`, `MissingBlockFrames` and `MissingBlocks`.
- `ChannelError` and `ChannelError::PastChannels`.
- `FieldStore::offset`, `FieldStore::mask` and `FieldStore::value` (the const accessors of P0-7,
  under D7's recommended B).
- `FrameRun`, `FrameRun::slot` and `FrameRun::frames`.
- `Position`, `Position::played_frames` and `Position::silence_frames`.
- `Request`, `Request::new`, `Request::with_rate_hertz`, `Request::with_frame_bytes`,
  `Request::with_ring_frames`, `Request::with_block_frames`, and the const accessors `rate_hertz`,
  `frame_bytes`, `ring_frames` and `block_frames`.
- `ChainLayout`, `ChainLayout::new`, `ChainLayout::with_region_base_physical_address`,
  `ChainLayout::with_region_size_bytes`, `ChainLayout::with_descriptors_physical_address`,
  `ChainLayout::with_ring_physical_address`, `ChainLayout::with_block_frames`,
  `ChainLayout::with_blocks`, and the const accessors `region_base_physical_address`,
  `region_size_bytes`, `descriptors_physical_address`, `ring_physical_address`, `block_frames` and
  `blocks`.
- `EngineSlotError` and `EngineSlotError::PastRing`.
- For P2-1, `blocks()`, `block_frames()` and `Descriptors`.

The ruling ratifies these renames of D11 as well:

- `SAMPLE_PORT_REGISTER`, `CONTROL_REGISTER`, `CONFIGURATION_REGISTER`, `CHANNEL_ENABLE_REGISTER`,
  `RESET_REGISTER`, `PIN_OUTPUT_ENABLE_REGISTER`, `PIN_OUTPUT_SELECT_REGISTER` and
  `INTERRUPT_ERROR_MASK`.
- `channel_source_address_register`, `channel_configuration_register`,
  `channel_link_pointer_register`, `channel_interrupt_status_enable_register`,
  `channel_interrupt_status_register`, `channel_interrupt_signal_enable_register` and
  `channel_interrupt_clear_register`.
