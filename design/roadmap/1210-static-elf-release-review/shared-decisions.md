# Evidence for the shared decisions

An appendix to [the release review of `static_elf`](../1210-static-elf-release-review.md): what
`static_elf` shows for each shared decision of [milestone
1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against
the best in its space).

## Errors

§329 (one error convention for the library crates) decides errors, and P0-1 to P0-3 and P1-2 follow
it. Both enums already implement `Display` and `core::error::Error`, with lower-case messages. The
readers split three ways: one opaque string (`object`), strings in an enum (`goblin`), and data in
tuple variants (`elf`).

## DMA regions, doorbells and tails, register access

Not applicable: the crate reads bytes.

## Byte sinks and sources

The crate declares no byte trait. Its streaming shape is `NoteSegments::from_head` over the first
bytes and `NoteSearch::segment` over one segment at a time. `object` reads through its own `ReadRef`
trait, and `elf` has a stream reader over `std::io::Read` and `Seek` under its `std` feature. No
reader takes `embedded-io`. Points toward no byte trait here.

## Feature names

The crate declares none. `elf` has `std`, `alloc` and `to_str`, all on by default, and `object`
selects formats by feature.

## Simulators

The crate has a private test builder, `src/forge.rs`, and its doc examples repeat a 20-line hidden
forgery. `object` ships a writer. Points toward a public example, not a feature.

## Contract layout

Not applicable: the crate exports no interface identity or magic.
