---
status: PARTIAL
raised: 2026-11-26
milestone_dependencies: 1096, 1129
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1152. `interfaces_note`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `interfaces_note` at commit `088baba2`, version 0.1.0, under
milestone 1129 (the combine review), whose [block](1129-crate-interfaces-best-in-class.md) sets its
form. The baseline is milestone 1096 (what an outside maintainer would fix before it leaves),
[its block](1096-interfaces-note-outside-review.md) and the cleared package
[`notes/crate-reviews/interfaces-note.md`](../../notes/crate-reviews/interfaces-note.md). The
descriptor's layout, the equality check, the rule that an absent note or entry passes, the owner
string and the crate's name stay closed here. No naming rule is newer than the
ratification of the twenty public names, so the recheck reopens none. Two of those names meet
comparator evidence and stand as door D5, the one door still open.

Reuse: the crate's own tests and doctests, and two scratch crates. No new tool.

## Finding status

- P0-1, the decode refusal is exhaustive, with one positional variant for two causes: Done, interfaces_note@9d74f31 (interfaces_note#11).
- P0-2, `InterfacesNote` has a public field, and `of` takes a redundant length: Done, interfaces_note#10.
- P0-3, a program can carry two lists: Done, interfaces_note#10.
- P0-4, `Refusal` is exhaustive: Done, interfaces_note@9d74f31 (interfaces_note#11).
- P0-5, the version and note-type constants: Waiting on the contract-layout decision of milestone 1129.
- P1-1, neither error type implements `Display` or `core::error::Error`: Done, interfaces_note@9d74f31 (interfaces_note#11).
- P1-2, the owner string and the section name are private: Done, interfaces_note@9477312 (interfaces_note#15).
- P1-3, nothing shows a reader how to reach the descriptor: Waiting on a ruling of `object` as a development dependency. interfaces_note#15 adds the `readelf` sentence.
- P1-4, no example on the crate page and no failure sections: Done, interfaces_note@9d74f31 (interfaces_note#11) and @9477312 (interfaces_note#15).
- P1-5, missing common traits: Done, interfaces_note@9477312 (interfaces_note#15).
- P1-6, `iter` returns an unnameable type, and there is no `IntoIterator`: Done, interfaces_note@9477312 (interfaces_note#15).
- P2-1, an encoder that returns a refusal: Waiting on the byte sinks and sources decision of milestone 1129.
- P2-2, a bounded note walk in the crate: Open: two notes in one segment, the refusal for a malformed segment, and 4- or 8-byte alignment each need a choice.
- P2-3, a check of a whole served table in one walk: Done, interfaces_note@9477312 (interfaces_note#15).
- P2-4, a `const` decoder: Done, interfaces_note@9477312 (interfaces_note#15).
- P2-5, the macro compiles for a big-endian target: Done, interfaces_note@9477312 (interfaces_note#15).
- P2-6, the package carries the repository's tooling: Done, interfaces_note@9477312 (interfaces_note#15).

## Open decisions

- D5, the version constant and the note-type name: see P0-5.
- The exported symbol's name (D3), provisionally `carried_interfaces_note`, for a names round.
- Five provisional names from interfaces_note#15, for a names round: `OWNER`, `NOTE_SECTION`, `Iter`,
  `check_served_table` and `CheckServedError` (P0-4's `Refusal`, named under Decision 0329 rule 10).

## Goal

A stranger who wants a program to declare what it was built against, and a loader to check it,
picks this crate. The macro places exactly one note per program. The reader finds it with
the constants the crate exports, and both refusals print themselves and can take a new cause.

## What the review read and ran

[The appendix](1152-interfaces-note-release-review/what-was-checked.md) lists the files,
commands, scratch programs, comparators and the benchmark's method.
[The guidelines table](1152-interfaces-note-release-review/api-guidelines.md) marks the 54 API
Guidelines items: 24 met, 10 not met, 20 not applicable.

## Prior art

Measured from the crates.io API on 2026-11-26 at 22:26 (UTC). The problem: a binary records
what it was built against, and its loader checks the record. No Rust crate does that with an ELF
note, so the ranked crates solve it otherwise, and the C sources set the bar.

| crate or system | role | version read | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `auditable-serde` | ranked 1: the record `cargo auditable` embeds | 0.9.0 | 16,323,210 | 5,480,094 | 8 | 2025-07-04 |
| `auditable-extract` | ranked 1, same family: finds that record | 0.3.5 | 12,087,856 | 3,965,605 | 1 | 2024-10-14 |
| `stabby` | ranked 2: checks a library's layout report at load | 72.1.16 | 9,595,347 | 3,337,900 | 22 | 2026-07-20 |
| `abi_stable` | ranked 3: checks a library's version at load | 0.11.3 | 4,448,700 | 677,939 | 91 | 2023-10-12 |
| `solana-security-txt` | neighbor: a macro places a record, a parser finds it | 1.1.3 | 9,501,555 | 1,630,333 | 89 | 2026-05-15 |
| `object` | integration: walks ELF notes | 0.41.0 | 745,726,836 | 158,972,925 | 582 | 2026-11-10 |
| OpenBSD `lib/csu/os-note-elf.h` | outside Rust, read after the review | commit `67bfa48` | | | | |
| Linux `include/linux/elfnote.h` (read for behavior only) | outside Rust: the macro that places a note | v6.12 | | | | |
| Linux `include/xen/interface/elfnote.h` (read for behavior only) | outside Rust: a guest's notes for its hypervisor | v6.12 | | | | |
| glibc `csu/abi-note.c` | outside Rust: the oldest-kernel note | 2.40 | | | | |

The appendix measures `goblin` and `elf` as further note walkers, and compares the nearest five
[axis by axis](1152-interfaces-note-release-review/what-was-checked.md#the-comparison).

### What `interfaces_note` does better

- Than `auditable-serde` and `auditable-extract`: the loader checks the record before the program
  runs, where theirs waits for an audit tool. Decoding 64 records takes 29 ns here, against
  15.2 µs for 64 packages there.
- Than `stabby`: the check runs no code from the binary under test. `stabby` calls a function the
  library exports (`get_stabbied`) and returns a boxed `dyn Error`.
- Than `abi_stable`: the loader reads data, where `abi_stable` loads the library and reads a
  symbol. The crate needs neither `std` nor a dependency.
- Than `solana-security-txt`: a bounded layout and a decoder Kani proves panic-free, where that
  crate searches the whole binary for a marker string.
- Than the C sources: one crate holds the writer, the reader and the proof that they agree.
  `ELFNOTE` leaves each check to its reader, and glibc 2.40's `elf/dl-load.c` never reads the
  note its `csu/abi-note.c` places.

## The items

Effort is S (half a day), M (a day or two) or L (longer). A one-way item changes what callers
compile against, so it ships in 0.1.0 or never.

### P0: the 0.1.0 interface

#### P0-1. The decode refusal is exhaustive, with one positional variant for two causes

Verified in source (`Error`, `decode_interfaces`).
`Error` has four variants and no `#[non_exhaustive]`. `BadField(usize)` reports a count past
`MAXIMUM_INTERFACES` and also ids that do not ascend, and only the offset tells them apart. A
second descriptor version with a new refusal breaks every caller that matches all four.
`abi_stable` names each field of `LibraryError::IncompatibleVersionNumber`.
Change: `#[non_exhaustive]`, one variant per cause and named fields (names provisional), in the
shape [Decision 0329](../decisions/0329-one-error-convention-for-the-library-crates.md) fixes. Door: one-way (D1). Effort: S.

#### P0-2. `InterfacesNote` has a public field, and `of` takes a redundant length

Verified by building.
`InterfacesNote<const N: usize>(pub [u8; N])` lets a caller build a note from any bytes:
`InterfacesNote::<4>([0xff; 4])` compiles. `of` takes a second constant, `LEN`, by turbofish. It
must equal `descriptor_bytes(list.len())`, and a wrong one panics. `LEN` is `N` less the twenty
header bytes, so `of` can write the records straight into its output.
Rule in force (D2, 2026-11-30): `InterfacesNote` has a private field and
`pub const fn as_bytes(&self) -> &[u8; N]`. `of` takes `N` alone, and `carry_interfaces!` calls it
with no turbofish. Door: one-way. Effort: S.

#### P0-3. A program can carry two lists

Verified by building.
The macro's documentation says its fixed static name holds a program to one list. The name
collides only inside one module. Two calls in two modules compile into two notes, and a
dependency that calls the macro adds a note to every program that links it. Nothing says what a
reader does with two. `solana-security-txt` marks its static `#[no_mangle]`,
so a second record is a duplicate symbol. The same attribute on this macro's static refuses the
second call at compile time in a scratch crate.
Rule in force (D3, 2026-11-30): a program carries one interface list. The macro's static carries
an exported, unmangled symbol, provisionally `carried_interfaces_note`, so a second call anywhere
in a program is a duplicate symbol, and the build fails at compile or link time. The documentation says a
library never calls the macro. The symbol name is provisional. Door: one-way. Effort: S.

#### P0-4. `Refusal` is exhaustive

Verified in source.
`Refusal` has three public fields and no `#[non_exhaustive]`. A caller can build one the check
never returned, and a fourth field, such as the descriptor's version, breaks every caller that
builds or destructures one.
Rule in force (D4, 2026-11-30): `Refusal` is `#[non_exhaustive]` with its fields still readable,
settled by [Decision 0329](../decisions/0329-one-error-convention-for-the-library-crates.md). `DeclaredInterface` stays exhaustive with public `id` and `version`, built by a
literal. A wider record would be a new type under a new descriptor version. Door: one-way. Effort: S.

#### P0-5. The version and note-type constants

Verified in source and in the census of milestone 1129.
The crate exports `INTERFACES_VERSION` where the other eleven contract crates export `VERSION`.
It names the note type `INTERFACES`, which reads as a list. Xen's header names each type as one
(`XEN_ELFNOTE_XEN_VERSION`), and `object` has `NoteType`. Both names are ratified (1096, decision
2), so this is evidence for a door and not a rename.
Change: the version constant as the contract-layout decision of milestone 1129 rules, and a
note-type name that says what it is. Door: one-way (D5). Effort: S.

### P1: before the first release

#### P1-1. Neither error type implements `Display` or `core::error::Error`

Verified by building: an `Error` does not coerce to `&dyn core::error::Error`.
`Error` and `Refusal` derive `Debug` only, so a loader's log reads `BadField(4)`.
`auditable-extract`, `abi_stable` and `solana-security-txt` implement both traits.
Change: both traits on both types. Door: two-way (an addition). Effort: S.

#### P1-2. The owner string and the section name are private

Verified in source.
A reader matches a note by owner string and type. The type is public. The owner string is a
private constant, and the section name exists only inside the macro, so a reader copies both from
the source. `solana-security-txt` exports both of its markers.
Change: two public constants (names provisional), and a test that the macro's literal equals the
section constant. Door: two-way (an addition). Effort: S.

#### P1-3. Nothing shows a reader how to reach the descriptor

Verified by building.
`decode_interfaces` takes a descriptor, and no document shows the walk that finds one. A scratch
reader does it with `object` in about a dozen lines, on a program built with the macro for a
Linux x86_64 host. `readelf -n` labels this note a Go build identifier, since it reads type 4
without the owner.
Change: that reader under `examples/`, with `object` as a development dependency, and one
sentence on the `readelf` label. Door: two-way. Effort: S.

#### P1-4. No example on the crate page and no failure sections

Verified in source and by `cargo test`, which runs five doctests (C-CRATE-DOC, C-EXAMPLE,
C-QUESTION-MARK, C-FAILURE).
The crate page carries no code, and the README's example compiles in no test. `iter`, `len`,
`is_empty`, `descriptor_bytes`, `note_bytes` and `InterfacesNote::of` have no example. No function
has a `# Panics` or `# Errors` heading, and the examples call `unwrap` where `?` would do.
Change: the README as the crate page or as a doctest, the six examples and the headings. Door:
two-way. Effort: S.

#### P1-5. Missing common traits

Verified in source (C-COMMON-TRAITS, C-DEBUG).
`DeclaredInterface`, `Error`, `Refusal` and `Interfaces` have no `Hash`. `DeclaredInterface` has
no `Ord`, although the format orders records by id. `InterfacesNote` derives nothing.
Change: `Hash` on the four, `PartialOrd` and `Ord` on `DeclaredInterface`, and `Debug`, `Clone`,
`PartialEq` and `Eq` on `InterfacesNote`. Door: two-way (additions). Effort: S.

#### P1-6. `iter` returns an unnameable type, and there is no `IntoIterator`

Verified by building (C-ITER, C-ITER-TY).
`Interfaces::iter` returns `impl Iterator<Item = DeclaredInterface> + use<'a>`. A caller cannot
hold it in a field, and it promises no `ExactSizeIterator`, though the length is known.
`for entry in list` does not compile. `object` and `elf` export a named `NoteIterator`.
Change: a named `Iter<'a>` with `ExactSizeIterator`, `DoubleEndedIterator` and `Clone`, and
`IntoIterator` for `Interfaces<'a>`. No caller can name the opaque type, so the swap breaks none.
Door: two-way. Effort: S.

### P2: may follow

#### P2-1. An encoder that returns a refusal

Verified by building.
`encode_interfaces` panics on a list out of order, a list past 64 and a wrong `LEN`: a compile
error in a constant, and a panic in a tool that builds the list at run time. The crate's BUGS
entry plans such a tool.
Change: a second encoder that writes into a caller's buffer and returns the length or a refusal,
in the shape the byte sinks and sources decision of milestone 1129 picks. Door: two-way (an
addition). Effort: S.

#### P2-2. A bounded note walk in the crate

Verified in the comparators' source.
`auditable-extract` (`raw_auditable_data`) and `solana-security-txt` (`find_and_parse`) take a
whole binary and return the record. `goblin` keeps its `NoteIterator` behind `alloc`, out of reach
of a loader with no allocator.
Change: a function from one note segment's bytes to this note's descriptor, or none, with a Kani
harness. What it does with two notes follows D3. Door: two-way (an addition). Effort: M.

#### P2-3. A check of a whole served table in one walk

Verified by measuring.
`check_served` walks the list from its start on each call. Checking 64 served interfaces against
64 records takes 2.1 µs in 64 calls, and 191 ns in one merge over `iter()`.
Change: a method that takes the served pairs in ascending order, or a binary search inside
`version_of`. Door: two-way (an addition). Effort: S.

#### P2-4. A `const` decoder

Verified in source.
The encoders are `const fn`. `decode_interfaces`, `len`, `version_of` and `check_served` are not,
so a program cannot assert at compile time what its note declares. Change: `const fn` on the
four. Door: two-way to add. Effort: S.

#### P2-5. The macro compiles for a big-endian target

Inferred from source; no big-endian target was installed.
The encoder writes the note's header little-endian on every target. The macro still compiles for
a big-endian file, where no reader of that byte order can walk the note.
Change: a `compile_error!` in the macro under `cfg(target_endian = "big")`. Door: two-way.
Effort: S.

#### P2-6. The package carries the repository's tooling

Verified by `cargo package --list --allow-dirty`, which lists 39 files.
Twenty are under `.github/` and `.githooks/`. Change: an `include` list of `src/`, the README,
the changelog and the licenses. Door: two-way. Effort: S.

### Measured performance

Measured in a release build with rustc 1.100.0 on a Linux x86_64 host, lowest of seven passes.
The comparator parses uncompressed JSON naming the same count of packages. The other rows and the
method are in [the appendix](1152-interfaces-note-release-review/what-was-checked.md#the-benchmark).

| operation | 4 records | 64 records |
|---|---|---|
| `decode_interfaces` | 4.8 ns | 29.1 ns |
| `check_served` once for each record | 25.8 ns | 2,105 ns |
| one merge walk over `iter()`, the same answer | 13.0 ns | 190.9 ns |
| `auditable-serde` 0.9.0: `VersionInfo::from_str` | 970 ns | 15,199 ns |

## One-way doors

- D1, the decode refusal's shape (P0-1): settled by [Decision 0329](../decisions/0329-one-error-convention-for-the-library-crates.md). Ruled 2026-11-30. Built in interfaces_note#11.
- D2, `InterfacesNote` (P0-2): ruled A on 2026-11-30. A private field and `of` with `N` alone. Built in
  interfaces_note@fb3d4773 (interfaces_note#10).
- D3, how many lists a program carries (P0-3): ruled A on 2026-11-30. Built in interfaces_note#10.
- D4, the exhaustive structs (P0-4): ruled A on 2026-11-30. Built in interfaces_note#11.
- D5, two ratified names (P0-5): open, waiting on the contract-layout decision.
- D6, the fixed owner string, which 1096's decision 1 keeps: ruled A on 2026-11-30. The owner
  string stays fixed. An owner argument may come later as an added macro arm.

## Evidence for the shared decisions

- **Errors.** interfaces_note#11 builds the shape Decision 0329 settles. `auditable-extract` and `abi_stable` use
  one enum per crate with both traits and no `#[non_exhaustive]`. The evidence points to both
  traits always, named fields, and `#[non_exhaustive]` wherever a new wire version can widen the
  type.
- **Direct memory access regions, doorbells and tails, register access, simulators.** Not
  applicable: the crate holds no address, no ring and no hardware.
- **Byte sinks and sources.** The decoder borrows `&[u8]` with no copy, and the encoder returns
  `[u8; LEN]` by value, which a constant needs. `auditable-extract` and `object`'s `Note::desc`
  also return a sub-slice. The evidence points to plain slices for a fixed-layout contract.
- **Feature names.** The manifest declares none.
- **Contract layout.** The crate exports `INTERFACE_ID` (a `u64`, 21) and `INTERFACES_VERSION` (a
  `u32`, 1) and no magic, since the owner string and the note type identify the note. Its entry
  points are `encode_interfaces`, `decode_interfaces` and `check_served`. A program lists every
  contract crate's pair as a `DeclaredInterface` of a `u64` id and a `u32` version. The layout
  decision therefore cannot widen either constant without a second descriptor version here.
  Xen's header keeps one owner's note types in one file, the registry this crate leaves out.

## Follow-on

- **Outstanding.** Next: the names rounds, a ruling on P1-3, P2-2's choices, D5 after milestone
  1129's contract-layout decision, then the stranger test and the tag.
- **Done.** The crate [folds into `moho_abi`](1152-interfaces-note-release-review/fold.md), ruled 2026-12-01 under 1129.
- **Outstanding.** The descriptor's format word leaves `VERSION` (ruled 2026-12-01).
- **Outstanding.** Milestone 1129 owes the byte sinks decision (P2-1).

## Done when

The block reads BUILT in `script/review-status`: each P0 and P1 line above says Done or Will not
fix, and D1 to D6 each carry a ruling (D5 does not yet).

## BUGS

- The benchmark's comparator parses another format, so its row shows each format's cost to a reader,
  not two decoders of one format.
- The scratch reader ran on one host and linker, with no bare-target program.

## Index row

The release review of `interfaces_note` against `auditable-serde`, `stabby`, `abi_stable` and
Linux's note macro. Five one-way changes come before 0.1.0, among them a macro that places one
note per program. Six fixes land before the release and six may follow. The architect ruled five
doors, and one waits.
