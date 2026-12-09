---
status: PARTIAL
raised: 2026-12-01
milestone_dependencies: 1088, 1129
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1210. `static_elf`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/static_elf` at commit `22e5eb79`, untagged version 0.1.0,
under milestone 1129 (the combine review), whose [block](1129-crate-interfaces-best-in-class.md)
sets its form. The baseline is milestone 1088 (what an outside maintainer would fix),
[its block](1088-elf-outside-review.md) and the cleared package
[`notes/crate-reviews/static-elf.md`](../../notes/crate-reviews/static-elf.md). The crate name, the
ruling that the crate stays this project's own code, and the public names ratified on 2026-11-21
(UTC) stay closed. Two of 1088's provisional decisions meet comparator evidence and stand below
as doors: the machine `Elf::parse` accepts (D5) and the loader's policy (D6). D3 keeps the
ratified names of `Segment`'s fields and changes their form.

Reuse: the prior-art table weighs each ELF reader a loader's author could take.

## Finding status

- P0-1, `Error` and `NoteError` are exhaustive: Done, partsfoundry/static_elf#7.
- P0-2, a variant stands for several causes and carries no data: Done, partsfoundry/static_elf#7.
- P0-3, the two error enums overlap: Done, partsfoundry/static_elf#7.
- P0-4, `Segment` cannot grow and lacks two header fields: Done, partsfoundry/static_elf#7.
- P0-5, `page_range` returns a bare pair: Done, partsfoundry/static_elf#8.
- P0-6, on a fourth architecture `Elf::parse` accepts aarch64: Done, partsfoundry/static_elf#7.
- P0-7, a dynamically linked `ET_EXEC` passes, and no item shows its `PT_INTERP`: Done, partsfoundry/static_elf#9.
- P0-8, a segment whose page-rounded end overflows passes: Done, partsfoundry/static_elf#7.
- P0-9, a `PT_LOAD` with zero `p_memsz` passes: Done, partsfoundry/static_elf#9.
- P1-1, `Debug` prints every byte of the file: Done, partsfoundry/static_elf#11.
- P1-2, no fallible function has an `# Errors` section: Done, partsfoundry/static_elf#11.
- P1-3, no function is `#[must_use]`: Done, partsfoundry/static_elf#11.
- P1-4, `NoteSegments` and `NoteSearch` implement no `Debug`: Done, partsfoundry/static_elf#11.
- P1-5, the package ships the repository's own files: Done, partsfoundry/static_elf#11.
- P1-6, the crate page has no example, and five public items have none: Done, partsfoundry/static_elf#11.
- P1-7, no item yields a program header that is not `PT_LOAD`: Done, partsfoundry/static_elf#11.
- P2-1, `segments` returns a type no caller can name: Done, partsfoundry/static_elf#11.
- P2-2, the overlap check decodes each earlier header again: Open.
- P2-3, no attribute states that the crate has no `unsafe`: Done, partsfoundry/static_elf#11.
- P2-4, no iterator over a file's notes: Open.
- P2-5, the bound of 64 program headers has no public name: Open.

## Open decisions

None; D1 to D6 below have rulings. [The door list](#one-way-doors) gives each door's status.

## Goal

A stranger who writes a loader picks this crate over a general reader, because it has checked
everything before it hands back a segment. Its errors say which header failed and how. Its types
can grow without a breaking release, and its name holds: a file that needs a dynamic linker does
not pass.

## What the review read and ran

[The appendix](1210-static-elf-release-review/what-was-checked.md) names each file read, each
command and its result, and what each comparator's source says.
[The guidelines table](1210-static-elf-release-review/api-guidelines.md) gives a verdict on each of
the 54 items.

## Prior art

Measured from the crates.io API on 2026-12-01 (UTC). A stranger wants the program headers of a
static executable, with no allocator, checked before a page is mapped. The three general readers
rank by 90-day downloads. The loaders below them solve a neighboring problem: they also place or
relocate what they read.

| crate or system | role | version read | total | 90 days | reverse dependencies | version read released |
|---|---|---|---|---|---|---|
| `object` | ranked 1: a general reader | 0.41.0 | 755,932,451 | 162,654,270 | 594 | 2026-11-10 |
| `goblin` | ranked 2: a general reader | 0.10.7 | 94,441,929 | 25,421,078 | 411 | 2026-05-28 |
| `elf` | ranked 3: a general reader | 0.8.0 | 15,090,113 | 4,020,279 | 95 | 2025-05-14 |
| `xmas-elf` | measured and read, not ranked: a general reader | 0.10.0 | 3,584,975 | 753,240 | 122 | 2025-03-26 |
| `linux-loader` | neighbor: places a kernel image in guest memory | 0.14.0 | 5,163,704 | 1,363,763 | 9 | 2026-06-26 |
| `elfloader` | neighbor: loads through a trait the caller writes | 0.16.0 | 56,098 | 1,383 | 2 | 2022-08-24 |
| `elf_loader` | neighbor: loads and relocates; measured, not read | 0.19.1 | 37,419 | 9,936 | 3 | 2026-11-07 |
| OpenBSD `sys/kern/exec_elf.c` | outside Rust | revision 1.208 | | | | |
| Linux `fs/binfmt_elf.c` (read for behavior only) | outside Rust | v6.12 | | | | |

### What `static_elf` does better

- Than all three ranked readers: it validates before it hands back a segment. None of them
  refuses a writable and executable segment, two segments on one page, or an entry outside the
  file bytes of an executable segment.
- Than `object`: a caller can match the cause. `object`'s `read::Error` wraps one private
  `&'static str`.
- Than `goblin`: no allocator. `goblin`'s `Error::Malformed` holds a `String`, and its `Elf::parse`
  takes 236 to 312 ns on a one-segment file where this crate takes 22 to 27 ns.
- Than `elf`: no features. `elf`'s `ParseError` gains the variant `IOError` under its `std` feature,
  so a feature changes a public enum.
- Than `xmas-elf`: an error enum. `xmas-elf` returns `&'static str` from every fallible call.
- Than Linux v6.12 and OpenBSD: nine model-checked proofs. Linux checks the machine and
  `p_filesz > p_memsz`, maps a writable and executable segment as the file asks, and checks the
  entry against the address limit alone.

## The items

Effort is S (half a day), M (a day or two) or L (longer). Each P0 below changes a signature, a
variant or a refusal that a caller of 0.1.0 would compile against.

### P0: the 0.1.0 interface

#### P0-1. `Error` and `NoteError` are exhaustive

Verified in source.
Neither enum in `src/error.rs` and `src/note.rs` carries `#[non_exhaustive]`, so a new refusal
breaks every `match`. `Error` has 17 variants, and P0-7 adds two more. `goblin`'s `Error` is `#[non_exhaustive]`; `elf`'s `ParseError` is not.
Change: `#[non_exhaustive]` on both, by rule 4 of §329 (one error convention for the library
crates). Door: settled by §329. Effort: S.

#### P0-2. A variant stands for several causes and carries no data

Verified in source.
`Error::ProgramHeadersOutOfBounds` answers for three causes: a table past the end of the file, an
offset that does not fit a `usize`, and an `e_phentsize` under 56. `Error::SegmentOutOfBounds`
answers for two. `NoteError::NotReadable` answers for nine checks, among them a head the caller cut
too short, so a streaming caller of `NoteSegments::from_head` cannot tell "read more bytes" from "this
is no ELF file". No variant says which program header failed, `WrongMachine` drops the machine it
found, and `NoteError::Truncated` gives no offset. `elf`'s `ParseError` carries the data:
`BadMagic([u8; 4])`, `UnsupportedElfClass(u8)`, `BadOffset(u64)` and `SliceReadError((usize,
usize))`. `goblin` has `BufferTooShort(usize, &'static str)`.
Change: one variant per cause, with named fields by rules 5 and 6 of §329: the header's index, the
machine found, the byte offset of a note, and the length a short head needs. Each such variant is
`#[non_exhaustive]`. Door: one-way (D1). Effort: M.

#### P0-3. The two error enums overlap

Verified in source.
`NoteSegments::from_head` refuses a short file, a bad magic, a 32-bit class, a big-endian file, a
table out of bounds and more than 64 headers. Each is a variant of `Error`, and `NoteError` folds
them into `NotReadable`. Both enums have `SegmentOutOfBounds`. Rule 8 of §329 says entry points
share an enum when their sets of variants overlap. `elf`, `goblin` and `object` each have one
error type for headers, segments and notes.
Change: one `Error` for the crate, which gains the three causes only a note lookup has. Door:
one-way (D2). Effort: M.

#### P0-4. `Segment` cannot grow and lacks two header fields

Verified in source.
`Segment` is an exhaustive struct of five public fields, and `NoteSegment` one of three. A new
field breaks every pattern that names them all. `Segment` leaves out `p_offset` and `p_align`. The
README tells a loader that maps file pages to check `p_vaddr mod p_align == p_offset mod p_align`
itself, and no public item gives it either number. `elf`'s and `goblin`'s `ProgramHeader` carry
all eight fields. `page_range` saturates, and its comment says a `Segment` no parse made is the
reason. A parsed segment that ends in the last page saturates too (P0-8).
Change: private fields behind accessors of the ratified names, with the file offset and the
alignment added under provisional names. Door: one-way (D3). Effort: M.

#### P0-5. `page_range` returns a bare pair

Verified in source.
`Segment::page_range` returns `(u64, u64)`, and its doc says which is the start. In the same
crate `NoteSegment::range` returns `core::ops::Range<usize>`. `goblin`'s `ProgramHeader` has
`vm_range()` and `file_range()`, both `Range<usize>`.
Change: `core::ops::Range<u64>`. Door: one-way (D4). Effort: S.

#### P0-6. On a fourth architecture `Elf::parse` accepts aarch64

Verified in source.
`src/machine.rs` picks `EXPECTED_MACHINE` by `cfg(target_arch)`: riscv64, x86_64, and aarch64 for
everything else. The crate builds for `i686-unknown-linux-gnu`. There `NATIVE_MACHINE` is
`MACHINE_AARCH64` and `Elf::parse` accepts an aarch64 file. The constant's own doc says each
architecture has its own arm because a default arm would catch the next one added, and the third
arm is that default. The three ranked readers hand the caller `e_machine`. Linux checks it with
`elf_check_arch`, which each architecture defines and none inherits.
Change: `Elf::parse` and `NATIVE_MACHINE` exist only on the three architectures. Another target
calls `parse_for_machine`, and a caller of `parse` there gets a compile error. Door: one-way (D5).
Effort: S.

#### P0-7. A dynamically linked `ET_EXEC` passes, and no item shows its `PT_INTERP`

Verified in source.
The parse reads `PT_LOAD` headers only. An `ET_EXEC` that names an interpreter passes, as the
README says, and the README tells a loader that must refuse it to look for `PT_INTERP` itself.
`Elf::segments` yields `PT_LOAD` alone and no other item yields a header, so that loader parses
the table again by hand. Linux and OpenBSD both read `PT_INTERP` before they map anything, and
`elfloader`'s `ElfBinary` has `interpreter()`. Adding a refusal after a release breaks a file that
passed, so this one comes now or never.
Change: the parse refuses `PT_INTERP` and `PT_DYNAMIC`, each with its own variant. Door: one-way
(D6). Effort: S.

#### P0-8. A segment whose page-rounded end overflows passes

Verified in source.
The parse refuses `p_vaddr + p_memsz` past `u64::MAX` as `VirtualAddressOverflow`, but it does
not round that end up to the page first. A segment that ends in the last page passes, and
`page_range` saturates its end to `0xffff_ffff_ffff_ffff`, which is not page-aligned. The overlap
check then compares that range. Change: the parse refuses a segment whose page-rounded end
overflows. Door: a refusal, so it comes now or never. Effort: S.

#### P0-9. A `PT_LOAD` with zero `p_memsz` passes

Verified in source.
The parse refuses `p_memsz` below `p_filesz` and nothing else about its size, so a `PT_LOAD` with
both at 0 passes and `segments` yields it. Change: settled with D6, since it is a policy refusal of
the same kind. Door: one-way (D6). Effort: S.

### P1: before the first release

#### P1-1. `Debug` prints every byte of the file

Verified by a run.
`Elf` derives `Debug` over its `bytes` field and `Segment` over `data`. `{elf:?}` on the 120-byte
fixture prints 462 characters, and on a real program it prints the whole file. Change: a
hand-written `Debug` for both that prints lengths. Door: two-way. Effort: S.

#### P1-2. No fallible function has an `# Errors` section

Verified in source (C-FAILURE).
`grep '# Errors' src` finds nothing. Rule 8 of §329 asks each fallible function to list the
variants it returns. Seven functions return a `Result`: the three `parse` functions, `Elf::note`,
`NoteSegment::range`, `NoteSegments::from_head` and `NoteSearch::segment`. Change: the section on
each. Door: two-way. Effort: S.

#### P1-3. No function is `#[must_use]`

Verified in source.
`grep must_use src` finds nothing. `segments`, `entry`, `page_range`, the three `is_` predicates,
`PageBytes::new`, `PageBytes::get` and `NoteSearch::new` return an answer a caller may drop.
Change: the attribute on each, and on `NoteSegments` and `NoteSearch`. Door: two-way. Effort: S.

#### P1-4. `NoteSegments` and `NoteSearch` implement no `Debug`

Verified in source (C-DEBUG, C-COMMON-TRAITS).
Neither type derives anything. `NoteSegments` is an iterator a caller may want to copy, and it is
not `Clone`. Change: `Debug` on both and `Clone` on `NoteSegments`. Door: two-way. Effort: S.

#### P1-5. The package ships the repository's own files

Verified by a run.
The manifest has no `include` list. `cargo package --list` names 38 files, among them
`CODEOWNERS`, `CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `rustfmt.toml` and two
files of `docs/`. The manifest has no `documentation` key. Change: an `include` list and the key.
Door: two-way. Effort: S.

#### P1-6. The crate page has no example, and five public items have none

Verified in source (C-CRATE-DOC, C-EXAMPLE, C-QUESTION-MARK).
The crate-level page is eight lines that point at the README, which docs.rs does not show.
`parse_for_machine`, `parse_with`, `Elf::note`, `NoteSearch` and `NoteSegments` have no example.
The two examples that parse call `unwrap`. Change: the README's loop on the crate page, an example
on each of the five, and `?` in place of `unwrap`. Door: two-way. Effort: S.

#### P1-7. No item yields a program header that is not `PT_LOAD`

Verified in source.
After P0-7 a caller still cannot see `PT_TLS`, whose template a static program with thread-local
storage needs, or `PT_GNU_STACK`. Every reader in the table yields every header. Change: an
iterator over all program headers, with a provisional name, yielding the type and the fields of
P0-4. Door: two-way (an addition). Effort: S.

### P2: may follow

The five P2 items are in [the appendix](1210-static-elf-release-review/may-follow.md). Each is an
addition or a two-way fix.

### Measured performance

Each reader parses one forged x86_64 file and visits every `PT_LOAD`'s address and bytes, on a
Linux x86_64 host. Each range covers the runs of the program, six for the first two rows and
three for the last. The appendix gives the loop.

| file | `static_elf` | `object` | `elf` | `goblin` |
|---|---|---|---|---|
| 1 `PT_LOAD` | 22 to 27 ns | 27 to 32 ns | 34 to 41 ns | 236 to 312 ns |
| 8 `PT_LOAD` | 409 to 458 ns | 41 to 46 ns | 87 to 117 ns | 423 to 504 ns |
| 64 `PT_LOAD` | 23,134 to 24,482 ns | 152 to 156 ns | 525 to 573 ns | 1,938 to 1,978 ns |

The `static_elf` column includes every check, and the other three check bounds alone. Its growth
is the overlap check, which is quadratic and decodes each earlier header again (P2-2).

Inferred: the interface does not bound the speed. `Elf` stays `Copy` and borrows its input, and a
check that sorts or decodes once keeps every signature.

## One-way doors

- D1, what each error variant carries (P0-2). Ruled by §329, rules 5 and 6. A variant carries named
  fields: `offset` for the byte offset of the refusal, the program header's index beside it, and
  the machine found. A short head gets a variant that carries the length needed.
- D2, one error enum or two (P0-3). Ruled by rule 8 of §329: one `Error`.
- D3, `Segment` and `NoteSegment` (P0-4). Ruled 2026-12-07 (UTC): private fields with accessor
  methods, the stricter choice next to `#[non_exhaustive]` and public fields, which confirms the
  provisional choice of 2026-12-02 (UTC). A field can become public later, and a public one cannot go private. This reopens the
  field form that 1088's D3 ratified, and keeps each name as a method.
- D4, the page range (P0-5). Ruled 2026-12-02 (UTC): option A, `core::ops::Range<u64>`, the
  standard library's type.
- D5, `Elf::parse` on another architecture (P0-6). Provisional, by the maintainer on 2026-12-02
  (UTC): option A, `parse` and `NATIVE_MACHINE` exist on the three architectures only. 1088's D1
  kept `parse` for the build's machine, and the architect ratified `NATIVE_MACHINE` as public. B
  was as built, and C made `parse` always take the machine. Widening later is compatible.
- D6, the policy refusals (P0-7, P0-9). Ruled 2026-12-02 (UTC): option A. 1088's D2 kept five policy
  refusals and no settings. Option A: refuse `PT_INTERP`, `PT_DYNAMIC` and a `PT_LOAD` with zero
  `p_memsz`. Option B: accept them, and P1-7 lets a caller see the first two. Recommended: A, the
  stricter choice. After a release neither direction is free: a new refusal breaks a file that
  passed, and by 1088's D2 a dropped one breaks a caller who relied on it.

The names round of 2026-12-09 (UTC) ruled on the names these changes added. The variant field
`index` (D1), the accessors for the file offset and the alignment (P0-4), the variants
`NeedsInterpreter`, `NeedsDynamicLinking` and `PageRoundedEndOverflow` (P0-7, P0-8, P0-9), and the
iterator and header types are ratified as built. The rest of the round:

- `Error::VirtualAddressOverflow` replaces `AddressOverflow`.
- A count of bytes from `p_filesz` or `p_memsz` is `file_size_bytes()` or `memory_size_bytes()` on
  `Segment`, `ProgramHeader` and `NoteSegment` (`NoteSegment::bytes` becomes `file_size_bytes`).
  The variant field `entry_bytes` becomes `entry_size_bytes`. `PageBytes` and `page_bytes` stay, and
  so does `Segment::data`.
- `Truncated` becomes `NoteOutOfBounds`, `Duplicate` becomes `DuplicateNote` and `BadAlignment`
  becomes `BadNoteSegmentAlignment`.
- `EmptySegment` becomes `MemorySizeZero`.
- `ProgramHeader::TLS` becomes `THREAD_LOCAL_STORAGE`; `LOAD`, `NOTE` and `GNU_STACK` stay. The four
  carry the aliases `PT_LOAD`, `PT_NOTE`, `PT_TLS` and `PT_GNU_STACK`, and `ProgramHeader` carries
  `Elf64_Phdr`.
- `SegmentsOverlap::other_index` becomes `earlier_index`.
- The public constant `MAXIMUM_PROGRAM_HEADERS` (64, alias `e_phnum`) replaces the private
  `MAXIMUM_PHNUM`, and `TooManyProgramHeaders` carries no `maximum` field.
- Provisional, by the maintainer: the parameter of `NoteSegment::range` is `file_size_bytes` and the
  parameter of `NoteSearch::segment` is `segment`.

[The crate review](../../notes/crate-reviews/static-elf.md#names) lists every name with its ruling.

## Evidence for the shared decisions

[The appendix](1210-static-elf-release-review/shared-decisions.md) gives this crate's evidence for each
shared decision.

## Follow-on

- **Outstanding.** The P0 and P1 items above that read Open.

## Done when

The `static_elf` review is done once its P0 and P1 items read Done or Will not fix, D1 to D6 have
rulings, and `script/review-status` lists
BUILT.

## BUGS

- The benchmark forges its input, since no linked program on the host meets the crate's policy.
  The comparators do less work in each row.
- The review read `xmas-elf`, `elfloader` and `linux-loader` for their signatures alone, and did
  not read `elf_loader`.
- The review did not read the two files of `docs/`, by the lane's rule.

## Index row

The release review of `static_elf` against seven crates, Linux and OpenBSD. Seven one-way
interface changes and two missing refusals come before the first published version: the error
enums follow §329, `Segment` gains private fields, and the parse refuses a file that names an
interpreter. It parses a one-segment file in 22 to 27 ns, and two doors wait for the architect.
