# P2: may follow

An appendix to [the milestone](../1210-static-elf-release-review.md).

## P2-1. `segments` returns a type no caller can name

Verified in source (C-ITER-TY).
`Elf::segments` returns `impl Iterator<Item = Segment<'a>> + '_`. A caller cannot store it in a
struct field, and it borrows the `Elf` although `Elf` is `Copy` and the segments borrow the file.
`NoteSegments` in the same crate is a named iterator. `elf` returns a `SegmentTable` with `iter`,
`len` and `get`. Change: a named `Segments<'a>` that implements `Iterator`, `Clone` and `Debug`
and borrows the file alone. Door: two-way, since no caller can name today's type. Effort: S.

## P2-2. The overlap check decodes each earlier header again

Verified in source; measured in [the appendix](what-was-checked.md#measured-performance).
`validate` in `src/parse.rs` calls `segment_at` for every earlier header of every header, and
`segment_at` reads and checks all six fields each time. `segments` then decodes each header once
more. At `22e5eb79`, the parse of 64 headers took 23,134 to 24,482 ns, against 152 to 156 ns for
`object`, which checks bounds alone. Change: decode each header once into an array of 64 page
ranges, or sort the ranges and compare neighbors. No signature changes. Door: two-way. Effort: S.

## P2-3. No attribute states that the crate has no `unsafe`

Verified in source.
`grep -rn unsafe src` finds no `unsafe` block, and `src/lib.rs` does not enforce that. `elf` 0.8.0
carries `#![forbid(unsafe_code)]`. Change: the attribute. Door: two-way. Effort: S.

## P2-4. No iterator over a file's notes

Verified in source and in the comparators' source.
`Elf::note` finds one note by owner and type. A caller that lists a file's notes, or reads two of
them, walks every segment once for each. `elf` has `NoteIterator`, and `object` has a
`NoteIterator` that yields each note's name, type and descriptor. Change: an iterator over the
notes of one segment, with the same refusals. Door: two-way (an addition). Effort: S.

## P2-5. The bound of 64 program headers has no public name

Verified in source.
`MAXIMUM_PHNUM` is private, and `Error::TooManyProgramHeaders` states 64 in prose. A caller that
links for this loader cannot name the bound in a test. OpenBSD names its own,
`ELF_MAX_VALID_PHDR`, which is 32. Change: a public constant with a provisional name, and the
limit as a field of the variant under P0-2. Door: two-way (an addition). Effort: S.
