# Evidence for the shared decisions

An appendix to [the release review of
`jh7110_audio_output`](../1333-jh7110-audio-output-release-review.md): what `jh7110_audio_output`
shows for each shared decision of [milestone 1129 (the combine review: each crate's interface against
the best in its space)](../1129-crate-interfaces-best-in-class.md).

## Errors

§329 (one error convention for the library crates) decides P0-2, P0-3, P0-4's error type, P0-12 and
P1-1. The crate has its own error enum for each area. The functions that return a `Result` return
the crate's own error, and each carries an `# Errors` section. `core_clock_hertz` answers `Option` for one refusal
and `Channel::new` for another, which P0-3 replaces with `DividerError::Zero` and
`ChannelError::PastChannels`. Linux returns an error number from
its two drivers.

## DMA regions, doorbells and tails

Not applicable: the crate declares no trait. The region is a value in P0-9, and the driver writes
the descriptors.

## Register access

The crate declares offsets and masks and no trait. `u32` offsets come from P0-1. The register-access
ruling of 2026-12-20 (UTC) keeps each driver's own trait and no shared register-access crate for
0.1.0.

## Byte sinks and sources

None.

## Feature names

None. P2-2 waits on the shared ruling.

## Simulators

None.

## Contract layout

Not applicable: the crate exports no interface identity or magic.
