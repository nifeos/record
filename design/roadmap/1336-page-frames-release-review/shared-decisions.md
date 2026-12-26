# Evidence for the shared decisions

An appendix to [the release review of `page_frames`](../1336-page-frames-release-review.md): what the crate shows for each shared decision of [milestone 1129 (the combine review: each crate's interface against the best in its space)](../1129-crate-interfaces-best-in-class.md).

## Errors

§329 (one error convention for the library crates) decides P0-2 and P0-3. The crate has no error type today. `alloc` returns `Option<PageFrame>` for the one-cause absence of a free frame, and `is_used` returns `Option<bool>` for a frame outside the span. `new`, `from_physical_address`, `free` and `free_contiguous` panic on preconditions that a caller can check and state under `# Panics`. `try_aligned` and the two contiguous allocations fold input decisions into `Option`; P0-2 and P0-3 give them `Result` and error types that follow rule 2, `#[non_exhaustive]`, and rules 4 to 10. Comparators return `Option`, `bool` or error types with at most `Display`; none implements `core::error::Error`.

## DMA regions, doorbells and tails

Not applicable: the crate touches no direct memory access path, ring, doorbell or tail.

## Register access

Not applicable: the crate reads no register and declares no register trait.

## Byte sinks and sources

Not applicable: the crate moves no bytes through a sink or source trait, and no `embedded-io` adapter applies.

## Feature names

None declared. The crate has no features today. A later `x86_64` adapter or other addition would need a feature name under the shared ruling of 2026-11-29 (UTC), which waits for a second adapter feature.

## Simulators

None. The crate exports no simulator.

## Contract layout

Not applicable: the crate exports no interface identity, magic or wire format.
