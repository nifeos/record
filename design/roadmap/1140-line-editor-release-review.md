---
status: BUILT
raised: 2026-11-26
built: 2026-11-29
milestone_dependencies: 1129
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1140. `line_editor`: the release review's findings

The release review of `partsfoundry/line_editor` at commit `2c625ef6`, made under
milestone 1129 (the combine review), whose
[block](1129-crate-interfaces-best-in-class.md) sets its form. It compares the crate's public
interface with the no_std line editors a stranger would choose instead, and lists what changes
before the 0.1.0 interface. The baseline is milestone 1098 (what an outside maintainer would fix),
[its block](1098-line-editor-outside-review.md),
whose findings have all landed, and the cleared package
[`notes/crate-reviews/line-editor.md`](../../notes/crate-reviews/line-editor.md). Neither is
reopened here.

Reuse: the prior-art table weighs each line editor a caller could take instead.

## Finding status

The status words are those `script/review-status` reads. Each line reads against
`partsfoundry/line_editor` at `40d266f`, the head of its `main`.

- P0-1, `restore` answers `Option<()>` and `Refusal` is not an error: Done
  in partsfoundry/line_editor#5, with the error split of partsfoundry/line_editor#8.
- P0-2, `Event::None` shadows `Option::None`: Done in partsfoundry/line_editor#5.
- P0-3, `pop_up_to_eight` returns the host's reply shape: Done in partsfoundry/line_editor#5.
- P0-4, the handoff publishes its encoding: Done in partsfoundry/line_editor#5.
- P1-1, the host protocol's words in the crate's documentation: Done in partsfoundry/line_editor#5.
- P1-2, four public types have no `Debug`: Done in partsfoundry/line_editor#5.
- P1-3, a `dyn Sink` cannot reach the sink parameter: Done in partsfoundry/line_editor#5, with the
  blanket implementation of door D6 in partsfoundry/line_editor#8.
- P1-4, no failure sections and five items without an example: Done in partsfoundry/line_editor#5.
- P2-1, the manifest has no `documentation` key: Done in partsfoundry/line_editor#5.
- P2-2, an `embedded-io` adapter: Will not fix for 0.1: `line_editor` is `publish = false`, and an
  adapter waits until a second crate needs one, with `Sink` staying as it is (milestone 1129 (the combine review), ruled
  2026-12-20 UTC); partsfoundry/line_editor#32 holds the conditional adapter.
- P2-3, capacities the caller chooses: Will not fix for 0.1: it follows 0.1.0 if a caller asks; ruled
  provisionally by the maintainer 2026-11-29.
- P2-4, UTF-8 input: Done in partsfoundry/line_editor#5.

## Open decisions

None. The architect ruled the six doors and every public name on 2026-11-29 (UTC), under
*One-way doors* below.

## Goal

A stranger who needs a line editor on a target without an operating system meets an interface as
plain as the best no_std editor's, with errors that say why, and with no word of the host it was
written for.

## What the review read and ran

The sources read, the commands run and the 54 API Guidelines items are in
[the appendix](1140-line-editor-release-review/what-was-checked.md) and
[the guidelines table](1140-line-editor-release-review/api-guidelines.md).

## Prior art

Measured from the crates.io API on 2026-11-26 (UTC). The problem a stranger brings to this crate is
line editing with no allocator and no input or output of its own, so the ranked crates are the
no_std editors. The std editors own the terminal and need an operating system; they stand in the
table as neighbors.

| crate | role | version read | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `embedded-cli` | ranked 1 | 0.2.1 | 67,517 | 18,816 | 0 | 2024-03-02 |
| `noline` | ranked 2 | 0.5.1 | 37,732 | 2,218 | 1 | 2024-12-12 |
| `menu` | neighbor: a command menu over a line | 0.6.1 | 177,866 | 81,611 | 2 | 2024-11-29 |
| `rustyline` | neighbor: std, owns the terminal | 19.0.0 | 62,718,541 | 15,764,807 | 1290 | 2026-10-17 |
| `reedline` | neighbor: std, owns the terminal | 0.53.0 | 4,449,121 | 1,305,973 | 164 | 2026-11-09 |
| `linefeed` | neighbor: std, owns the terminal | 0.6.0 | 667,251 | 49,665 | 36 | 2019-04-26 |
| `vte` | neighbor: an escape-sequence parser | 0.15.0 | 101,230,691 | 30,436,222 | 203 | 2025-02-02 |
| `embedded-io` | integration: byte sink | 0.7.1 | 203,586,087 | 93,397,838 | 352 | 2025-10-01 |
| `core::fmt::Write` | integration: text sink | the standard library | | | | |

`embedded-cli` passes 10,000 downloads in 90 days, so the review reads no system outside Rust.

### What `line_editor` does better

- Than `embedded-cli`: it is sans-IO, since `feed(byte, sink)` returns an `Event` and the caller
  owns every read. `embedded-cli` couples editing to command dispatch and `ufmt`. `line_editor`
  carries its state across a program replacement (`handoff`) and proves its editing with Kani;
  neither comparator does either.
- Than `noline`: it needs no buffer from the caller and no feature to build. It parses the SS3
  cursor keys that application mode sends; a search of both no_std comparators' sources finds no
  SS3 handling. `noline` returns an iterator of output bytes from
  each step, which a caller must drain before the next byte; `line_editor` writes through the sink
  as it goes.
- Than `menu`: it hands Tab and `^Z` to the caller as events, so the caller decides what
  completion and job control mean.
- Than the std editors: it runs where they cannot, on no operating system, with no allocator
  and no terminal-size query that could block.

## The items

Effort is S (half a day), M (a day or two) or L (longer). A door is one-way when someone outside
the repository acts on it once 0.1.0 is out. A P0 finding is one-way, so it lands in the 0.1.0
interface or not at all; a P1 finding is two-way and lands before the release.

### P0: the 0.1.0 interface

#### P0-1. `restore` answers `Option<()>`, and `Refusal` is not an error

Verified in source
(`src/handoff.rs`).
`Reader::new` returns `Result<Reader, Refusal>`, but `LineEditor::restore` and `RawQueue::restore`
return `Option<()>`, so a caller learns that a blob failed and not why. `Refusal` implements
neither `Display` nor `core::error::Error` and is not `#[non_exhaustive]`. `noline` 0.5.1 returns
`NolineError` and `rustyline` 19 returns `ReadlineError`, both with `Display`.
On `None` the editor may hold half of the old state and half of the new; its own documentation
tells the caller to discard it.
Change: `restore` becomes a constructor, `LineEditor::restore(&mut Reader) -> Result<LineEditor,
RestoreError>`, and the same for `RawQueue`, so a half-written editor never reaches the caller.
`Refusal` splits into `SaveError` and `RestoreError`, each with `Display`, `core::error::Error`
and `#[non_exhaustive]`, and `RestoreError` has a variant for a field that does not fit. Decision
0329 (one error convention for the library crates) governs the shape. Door: one-way (D1).
Effort: S.

#### P0-2. `Event::None` shadows `Option::None`

Verified in source (`src/line_disc.rs`).
`feed` returns `Event`, whose first variant `None` means nothing to act on. A caller that writes
`use Event::*` shadows the prelude's `None`, and `Event::None` beside an `Option` reads as a second
kind of absence. No block ratifies the variant; the package lists it as part of the engine.
`noline` 0.5.1 returns `Option<Output>` from its `advance`.
`Event` is also not `#[non_exhaustive]`, so a sixth event, such as a key the editor learns to
report, breaks every caller's `match`.
Change: `feed` returns `Option<Event>` and the variant goes. The other five variants keep their
names, and `Event` becomes `#[non_exhaustive]`. Door: one-way (D2). Effort: S.

#### P0-3. `pop_up_to_eight` returns the host's reply shape

Verified in source
(`src/raw_queue.rs`).
It returns `Option<(usize, u64)>`, a count and up to eight bytes packed little-endian, because one
host replies in registers. A stranger reads a wire shape where it expects a byte queue.
`std::io::Read::read` and `heapless::Deque` hand bytes out into the caller's buffer, or one at a
time.
Change: replace it with `RawQueue::read`, which fills the caller's `&mut [u8]` and returns the
count; the host packs its own registers. Door: one-way (D3). Effort: S.

#### P0-4. The handoff publishes its encoding

Verified in source (`src/handoff.rs`).
`Writer` and `Reader` are public with their primitives (`bytes`, `u32`, `field`), and so are
`MAGIC` and `LAYOUT`. A caller can write or read a blob piece by piece, so the order of its words
becomes interface: any reordering breaks that caller even when `LAYOUT` moves with it. The only
use the crate documents is to save an editor and a raw queue and restore them later.
Change: the public surface is one save and one restore, over the caller's buffer, and the
primitives, `MAGIC` and `LAYOUT` become private. The blob stays a format this crate alone reads
and writes. Door: one-way (D5). Effort: S.

### P1: before the first release

#### P1-1. The host protocol's words in the crate's documentation

Verified in source.
`src/raw_queue.rs` names `OPERATION_READRAW` and "the register-only reply", `src/line_disc.rs`
names "a `READLINE` request", and the fuzz target `fuzz/fuzz_targets/line_editor_handoff.rs` names
"a granted frame". None names the host, but each assumes it.
Change: describe each in terms of the crate's own interface. Door: two-way. Effort: S.

#### P1-2. Four public types have no `Debug`

Verified in source.
`LineEditor`, `RawQueue`, `handoff::Writer` and `handoff::Reader` implement no `Debug`
(C-DEBUG), and `Event` has no `Hash`. Every comparator type a caller holds implements `Debug`.
Change: a `Debug` for each, printing lengths and positions rather than the line, and `Hash` on
`Event`. Door: two-way. Effort: S.

#### P1-3. A `dyn Sink` cannot reach the sink parameter

Verified in the signatures (`src/line_disc.rs`, `src/output.rs`).
Every method takes `out: &mut impl Sink`, whose implicit `Sized` bound refuses `&mut dyn Sink`
(C-OBJECT). The methods already borrow the sink, so C-RW-VALUE holds without more.
Change: the bound becomes `S: Sink + ?Sized`. Door: two-way, since a relaxed bound breaks no
caller. Effort: S.
A blanket `impl<S: Sink + ?Sized> Sink for &mut S` is a separate question and not two-way. A
downstream crate may implement `Sink` for `&mut TheirType`, since `&mut` is a fundamental type,
and a later blanket implementation would collide with it. It is door D6, which adds it in 0.1.0.

#### P1-4. No failure sections, and five items without an example

Verified in source.
`Reader::new`, `Writer::finish` and both `restore` methods describe their failures in prose
with no `# Errors` heading (C-FAILURE). `RawQueue`, `Sink`, `expand_output`, `Writer` and
`Reader` have no example (C-EXAMPLE). The crate page and `LineEditor` do.
Change: the headings and the examples. Door: two-way. Effort: S.

### P2: may follow

#### P2-1. The manifest has no `documentation` key

Verified in `Cargo.toml` (C-METADATA).
Change: `documentation = "https://docs.rs/line_editor"`. Door: two-way. Effort: S.

#### P2-2. An `embedded-io` adapter

Verified in the comparators' manifests.
All three no_std comparators write through `embedded_io::Write`, and `line_editor` has its own
`Sink`. An adapter type behind a feature lets a caller hand an `embedded-io` writer straight in.
Change: not in 0.1.0 (the maintainer's provisional ruling of 2026-11-29 UTC, a two-way door since it
is an addition). The byte sinks and sources ruling of milestone 1129 (the combine review), 2026-12-20 UTC, adds no
adapter to `line_editor` for 0.1.0, so `Sink` stays as it is (door D4) and
partsfoundry/line_editor#32 holds the adapter if the crate publishes. Door: two-way (an
addition). Effort: S.

#### P2-3. Capacities the caller chooses

Verified in source.
The line, history and prompt sizes are constants (256, 8 and 64 bytes); `noline` 0.5.1 takes the
caller's buffers. Defaulted const generic parameters would let a caller size the editor with the
defaults unchanged. The handoff layout then needs the sizes in its blob or its `LAYOUT`.
Change: not in 0.1.0 (the maintainer's provisional ruling of 2026-11-29 UTC, a two-way door since it
is an addition). After 0.1.0, if a caller asks, defaulted const generic parameters, while
`LineEditor::new` and the other constructors stay on the default sizes so existing calls still
infer. The handoff `LAYOUT` changes with it. Door: two-way. Effort: M.

#### P2-4. UTF-8 input

Verified in source and the README's BUGS section.
The editor drops a byte at or above 0x80, so typed UTF-8 vanishes; `noline` 0.5.1 edits UTF-8 by
character. Change: cursor movement by character, behind no feature. Door: two-way, as a behavior
change the CHANGELOG states. Effort: M.

### Measured performance

Not run. The interface takes one byte per call at the rate a person types or a serial line
delivers, and nothing in its shape (no allocation, no copy beyond the echo) is a cost a benchmark
would separate from the comparators'.

## One-way doors

The architect ruled each door on 2026-11-29 (UTC), and partsfoundry/line_editor#5 (D1 to D5) and
partsfoundry/line_editor#8 (D6 and the names) built them. Each states the rule in force first, then
the reason.

- D1, the handoff's error shape (P0-1). `LineEditor::restore` and `RawQueue::restore` take a
  `&mut Reader` and return the restored value or an error, as constructors:
  `LineEditor::restore(&mut Reader) -> Result<LineEditor, RestoreError>`, and its twin for
  `RawQueue`. There is no in-place form. A constructor leaves no half-written editor to discard,
  and a later minor release may add an in-place `restore(&mut self) -> Result<(), RestoreError>`.
- D2, the event that means nothing happened, and the event set (P0-2). `feed` returns
  `Option<Event>`, and `Event::None` is gone, as in `noline`. The five variants (`Line`, `Eof`,
  `Interrupt`, `Suspend`, `Tab`) keep their names, and `Event` is `#[non_exhaustive]`, so a later
  event lands as a minor release.
- D3, the raw queue's output (P0-3). `RawQueue::read(&mut self, buffer: &mut [u8]) -> usize`
  fills the caller's buffer and returns the count, and the register packing stays in the host. A
  later minor release may add a method that pops a single byte.
- D4, the sink trait. `Sink` stays the crate's own trait, with an infallible
  `put(&mut self, bytes: &[u8])`. Echo that fails has no one to report to between keystrokes, and a
  caller's sink can record the failure. An `embedded-io` adapter (P2-2) may follow as an addition,
  which leaves `Sink` as it is.
- D5, the handoff's public surface (P0-4). The public surface is `Writer::new` and
  `Writer::finish`, `Reader::new` and `Reader::finish`, `save` and `restore` on `LineEditor` and on
  `RawQueue`, and the error types. The field primitives (`bytes`, `u32`, `field`), `MAGIC` and
  `LAYOUT` are private. Opening the primitives later is an addition; closing them after 0.1.0
  would break whoever used them.
- D6, a blanket `Sink` implementation for `&mut S` (P1-3). `impl<S: Sink + ?Sized> Sink for &mut S`
  is in 0.1.0. `core::fmt::Write`, `std::io::Write` and `embedded_io::Write` each implement their
  trait for a mutable borrow, so a function that takes a sink by value accepts `&mut sink`, and
  only the first release can add it without colliding with a caller's own implementation.

Names ratified (2026-11-29 UTC). Every public name of `line_editor` stands ratified.

- `SaveError { BufferTooSmall }` and `RestoreError { NoBlob, UnsupportedLayout { layout },
  Truncated, FieldTooLong, Malformed }`, which replace `Refusal`. Decision 0329 splits it: rule 8,
  since saving and restoring share no variant; rule 10, for the `Error` ending in verb-object
  order; and rule 5, for one variant per cause with its data in named fields.
- `RawQueue::read`, `Reader::finish` and `Writer::finish`, as the standard library's spellings.

## Follow-on

- **Done.** Every P0 and P1 finding, in partsfoundry/line_editor#5 and
  partsfoundry/line_editor#8, and doors D1 to D6 with the names, ruled 2026-11-29 (UTC).
- **Recorded.** P2-2 and P2-3 do not hold the first release, ruled provisionally by the
  maintainer 2026-11-29 (UTC). P2-2 waits on the byte sinks and sources ruling of milestone 1129 (the combine review),
  2026-12-20 UTC, and partsfoundry/line_editor#32. P2-3 follows 0.1.0 if a caller asks.

## Done when

Every P0 and P1 finding reads Done, or Will not fix with its ruling, the architect has ruled D1
to D6, and `script/review-status` shows the block BUILT.

## BUGS

- The review read each comparator's behavior from its source at the version in the table, and ran
  none of them.

## Index row

The release review of `line_editor` against `embedded-cli`, `noline` and the std editors:
four one-way interface changes before 0.1.0, four two-way fixes before the release, six doors, ruled.
