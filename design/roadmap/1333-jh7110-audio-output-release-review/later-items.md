# P1 and P2: before the first release, and what may follow

An appendix to [the milestone](../1333-jh7110-audio-output-release-review.md).

## P1: before the first release

### P1-1. The value types derive no `Hash`

Verified in source (C-COMMON-TRAITS).
`DutyCycle`, `Pad`, `StereoPads`, `FieldStore`, `Geometry`, `Limits`, `Placement`, `Finished` and
`Channel` derive `Debug`, `Clone`, `Copy`, `PartialEq` and `Eq` and no `Hash`. `Descriptor` and
`LoopingChain` do too.
Change: derive `Hash` on all eleven, and `PartialOrd` and `Ord` on `Pad`, `DutyCycle`, `Channel` and
the new `Divider`. Leave `Ring` out, because it is mutable playback state, not a key. Keep
`PartialOrd` and `Ord` off `FrameRun` and `Position`. Door: two-way. Effort: XS.

### P1-2. No public item carries a documentation example

Verified in source (C-CRATE-DOC, C-EXAMPLE, C-QUESTION-MARK).
No public item carries an example, and the crate page carries none. The README's one example runs
only as a doctest and uses `unwrap`, never `?`.
Change: add a crate-page example and one on each public entry point a caller starts from: `adjust`,
the `Ring` methods, the `LoopingChain` methods, `FieldStore::apply`, `stereo_word`, the channel
value and offset functions, and the `Geometry` accessors. Use `?` in an example that returns
`Result`. Door: two-way. Effort: S.

### P1-3. The package names the repository's own files

Verified by a run (C-METADATA).
`cargo package --list` names `.github/`, `.githooks/`, `CODEOWNERS`, `CONTRIBUTING.md`,
`SECURITY.md`, `_typos.toml`, `deny.toml`, `rustfmt.toml` and `docs/stranger-test-runs/`. The
manifest has no `include` list and no `documentation` key.
Change: add an `include` list with `src/`, `Cargo.toml`, `README.md`, `CHANGELOG.md`, `LICENSE-MIT`,
`LICENSE-APACHE` and `falsifications/`, and add
`documentation = "https://docs.rs/jh7110_audio_output"`. Door: two-way. Effort: S.

### P1-4. `Ring::write` lacks `#[must_use]`

Verified in source.
`Ring::write` returns `Placement` and lacks `#[must_use]`. `Ring::engine_at` returns `Finished` and
lacks it too today; under D12's recommended A it returns `Result<Finished, EngineSlotError>`,
which is already `#[must_use]`.
Change: add `#[must_use]` to `Ring::write`, and to `Ring::engine_at` if the architect rules D12 so
it still returns `Finished`. Door: two-way. Effort: XS.

## P2: may follow

### P2-1. `LoopingChain` has no descriptor iterator and no size accessors

Verified in source.
`LoopingChain` has no iterator over its descriptors and no `blocks()` or `block_frames()` accessor.
Change: add both and a `Descriptors` iterator yielding each block's descriptor in index order. Door:
two-way (an addition). Effort: S.

### P2-2. Rates are bare `u64` hertz and there is no `fugit` adapter

Verified in source.
The converter's rate functions take and return hertz as `u64`, and each name carries the unit. No
`fugit` adapter exists.
Change: after 0.1.0, an optional adapter. It waits on the shared feature-name ruling. Door: two-way
(an addition). Effort: S.
