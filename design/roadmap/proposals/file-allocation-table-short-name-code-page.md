---
status: PROPOSED
raised: 2026-11-29
milestone_dependencies: 813
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# `file_allocation_table`: short names read and match through a code page

Raised by a lane that compared `partsfoundry/file_allocation_table` at `7dd0ffb` with `fatfs`
0.3.6, read from its crates.io package. It is one of six proposals that close the gaps a `fatfs`
user meets on switching; [the `std::io` traits](file-allocation-table-std-io-traits.md) lists the
other five.

Reuse: `OpenOptions` and its `with_small_fat32` pattern, `fold_unit` in `src/lookup.rs`, and
`short_byte` and `is_short_byte` in `src/long_name.rs`. No new dependency.

## What and why

A short name is eleven bytes. Bytes from 0x20 to 0x7E are ASCII, and bytes above 0x7F mean whatever
the OEM code page of the machine that wrote them says. DOS and Windows in Western Europe wrote code
page 437 or 850. A volume from such a machine can hold short names such as `MÜLLER.TXT` with no long
name beside them.

This crate reads those names as raw bytes. `NamedEntry::short_name` returns the eleven bytes, a
short name matches a query by ASCII case folding alone, and a query with a character above ASCII
matches long names only. So `lookup("müller.txt")` cannot find that file. The crate's BUGS entry
says as much. A new alias maps every character above ASCII to `_`.

`fatfs` 0.3.6 has a hook for this: `FsOptions::oem_cp_converter` takes an
`&'static OemCpConverter`, a trait with `decode(u8) -> char` and `encode(char) -> Option<u8>`. It
uses `decode` to show a short name, to compare one, and to read the volume label. It never calls
`encode`, so a new alias stays ASCII there too. It ships no table: its default maps every byte
above 0x7F to U+FFFD, and a caller who wants 437 writes all 128 entries. A `fatfs` user with a
converter needs somewhere to plug it in after switching.

## Design sketch

Names are provisional; the architect names them.

```rust
pub struct CodePage { /* 128 chars for bytes 0x80 to 0xFF */ }

impl CodePage {
    pub const fn new(high: [char; 128]) -> Result<CodePage, CodePageError>;
    pub const fn decode(&self, byte: u8) -> char;
    pub fn encode(&self, character: char) -> Option<u8>;
}

pub static CODE_PAGE_437: CodePage = /* the IBM PC table */;

impl OpenOptions {
    pub const fn with_code_page(self, code_page: &'static CodePage) -> OpenOptions;
}
```

The caller supplies the code page as a `&'static CodePage`, so no allocator is needed. A table is
512 bytes of `char`, built in a `static` by a `const fn`, which refuses at compile time a table
that holds an ASCII character or the same character twice. A `CodePage` is a type, not a trait.
A table fits every single-byte OEM code page, and a type keeps `OpenOptions` `Copy`, `Eq` and
`Hash`, as it is now. A caller who needs code page 850 or 866 writes the table once, as with
`fatfs`. The crate ships 437 alone, the code page Linux's `vfat` uses unless told otherwise.

With no code page, nothing changes. With one, four things do:

- Display. A new `NamedEntry::decoded_short_name` returns the dotted name as a fixed array of
  up to twelve `char`s, with no allocator.
- Matching. A short name matches by decoding each byte and folding both sides with `fold_unit`,
  the same simple upper-casing that long names use.
- New aliases. `short_byte` encodes a character above ASCII through the code page and keeps it
  when the page holds its upper case; otherwise it stays `_`. A lead byte of 0xE5 is stored as
  0x05, as the specification requires.
- The label. `set_volume_label` accepts characters the page encodes.

### Prior art

`fatfs` decodes through a converter and compares with `char::to_uppercase`, which may expand one
character into several. Here both sides fold one unit to one unit, as long names already do, so a
short name and a long name fold alike. `fatfs` keeps new aliases ASCII; this proposal encodes
them, as Windows does with its OEM page. Linux's `vfat` takes a `codepage=` mount option and an
`iocharset=` for long names; this crate already reads long names as UTF-16, so it needs the first
alone.

## Acceptance

- Tests: a fixture image whose short names hold bytes above 0x7F, from a source the test names,
  lists and looks up those names through 437. Without a code page the same image behaves as
  today. A new file whose name fits 437 gets an alias with those bytes, and a lead 0xE5 reads back
  as σ, not as a free slot.
- `lamfat` with its `unicode` feature reads the aliases the test writes.
- Kani: for every byte from 0x80 to 0xFF, `encode(decode(byte))` returns the byte, for 437. The
  `const` constructor refuses an ASCII character and a repeat.
- Fuzzing: a new target matches arbitrary short-name bytes against arbitrary queries, with 437
  set and without, and checks that a name always matches its own decoded form.
- README: "How it compares" drops code-page conversion from what only `fatfs` has. "What this
  crate lacks" drops it. The BUGS entry on names says short names match through the code page when
  one is set.

## Not included

- Any table besides 437. Further tables, if users ask, come later, each a `static` behind no
  feature, since an unused `static` costs nothing in a binary.
- Double-byte code pages such as 932, which a 128-entry table cannot hold.
- The volume's upcase rules for long names. Long names keep `fold_unit`.

## Dependencies

It follows the first publish of milestone 813 (a proven FAT crate, released on its own) and blocks
none of it. `with_code_page` is new, and a volume opened without it behaves as 0.1.0 does. It needs
no decision beyond the names, and whether 437 ships, which this proposal recommends.

## Index row

`file_allocation_table` reads, matches and writes short names through a caller's code page, with
code page 437 supplied as a `static`, and no allocator.
