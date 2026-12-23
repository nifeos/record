# 1333 appendix: the names

The names these changes add are provisional, for a names round. They are:

- `Divider`, `Divider::new` and `Divider::get`.
- The six new `ChainError` variants of P0-2: `ZeroBlockFrames`, `TooManyBlockFrames`,
  `DescriptorsNotAligned`, `RingNotAligned`, `DescriptorsOutsideRegion` and `RingOutsideRegion`.
- The six new `ChainError` variants of P0-9: `RegionBaseUnset`, `RegionSizeUnset`,
  `DescriptorsUnset`, `RingUnset`, `BlockFramesUnset` and `BlocksUnset`.
- `ChannelError` and `ChannelError::PastChannels`.
- `FrameRun`, `FrameRun::slot` and `FrameRun::frames`.
- `Position`, `Position::played_frames` and `Position::silence_frames`.
- `Request`, `Request::new`, `Request::with_rate_hertz`, `Request::with_frame_bytes`,
  `Request::with_ring_frames`, `Request::with_block_frames`, and the const accessors `rate_hertz`,
  `frame_bytes`, `ring_frames` and `block_frames`.
- `ChainLayout::new`, six `with_` methods and six const accessors for its fields.
- `EngineSlotError` and `EngineSlotError::PastRing`.
- For P2-1, `blocks()`, `block_frames()` and `Descriptors`.

D11 recommends these renames separately:

- `SAMPLE_PORT_REGISTER`, `CONTROL_REGISTER`, `CONFIGURATION_REGISTER`, `CHANNEL_ENABLE_REGISTER`,
  `RESET_REGISTER`, `PIN_OUTPUT_ENABLE_REGISTER`, `PIN_OUTPUT_SELECT_REGISTER` and
  `INTERRUPT_ERROR_MASK`.
- `channel_source_address_register`, `channel_configuration_register`,
  `channel_link_pointer_register`, `channel_interrupt_status_enable_register`,
  `channel_interrupt_status_register`, `channel_interrupt_signal_enable_register` and
  `channel_interrupt_clear_register`.
