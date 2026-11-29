---
status: PROPOSED
raised: 2026-11-29
milestone_dependencies: 813
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# `file_allocation_table`: a writable volume may stamp the access date on read

Raised by a lane that compared `partsfoundry/file_allocation_table` at `7dd0ffb` with `fatfs`
0.3.6, read from its crates.io package. It is one of six proposals that close the gaps a `fatfs`
user meets on switching; [the `std::io` traits](file-allocation-table-std-io-traits.md) lists the
other five.

Reuse: `Volume::open_file_reader` and its `OpenError::check`, the private `tick` on
`WritableVolume`, and the slot rewrite that `set_attributes` already performs. No new dependency.

## What and why

FAT keeps a last-access date in each entry. Some tools read it, such as a cache that evicts the
files least recently read. `fatfs` 0.3.6 offers `FsOptions::update_accessed_date(bool)`, off by
default. Its doc says the date changes "when reading or writing a file". The code changes it in
`Read::read` alone, and writes the date only, since FAT keeps no access time of day. A `fatfs` user
who turned the option on expects the date to move when a file is read.

This crate never writes on a read. A read takes no clock, and a read works on a device that cannot
write, a rule tested by `tests/a_read_never_writes.rs`. That rule stays. The option lives on
`WritableVolume` alone, so a read-only `Volume` still has no path to a write.

## Design sketch

Names are provisional; the architect names them. They follow the crate's `OpenOptions`, whose
`with_small_fat32` takes `self` and a `bool`.

```rust
impl<D: WritableSectorDevice, C: Clock, const BUFFER_BYTES: usize>
    WritableVolume<D, C, BUFFER_BYTES>
{
    pub fn with_access_date_on_read(self, on: bool) -> Self;
    pub fn open_file_reader(&mut self, entry: &NamedEntry)
        -> Result<FileReader<'_, D, BUFFER_BYTES>, OpenForReadError<D::Error>>;
}
```

- The option is off by default, so a volume that does not ask behaves as it does today.
- With it on, `open_file_reader` takes the clock once. If the entry's stored access date differs
  from the clock's date, it rewrites that one field in the slot, then returns the ordinary
  `FileReader` over the inner volume. A second open on the same day writes nothing. A file read a
  thousand times in a day costs one write.
- With it off, the call does what `Volume::open_file_reader` does, through `get_mut`.
- The stamp touches the access date and nothing else: not the write time, the archive bit, or the
  creation time.
- A clock that returns no time leaves the date as it stands, rather than zeroing it.
- A clock past 2107 fails before the reader opens and writes nothing.

The error joins the refusals of opening a reader with those of a write. One choice widens
`OpenError` with the write variants. The other, sketched above, adds an enum of its own. The lane
that builds it brings the choice with the names.

### Prior art

`fatfs` stamps inside `Read::read`, on every call, and flushes the entry later. Here the stamp
happens once, at open, and goes to the device at once. A reader opened and never read still
stamps. That is the price of keeping `FileReader` free of a clock, and the docs say so.

Linux mounts with `relatime` by default, which writes an access time only when it is older than
the modified time or a day old. Its `noatime` turns access times off. The once-a-day rule here
falls out of FAT itself: with a date and no time, a second stamp on the same day changes nothing.

## Acceptance

- Tests: with the option on, an open on a new date rewrites the access date and nothing else, and
  a second open the same day sends no write to the device. With it off, an open sends no write.
  A clock with no time and a clock past 2107 each behave as above.
- `tests/a_read_never_writes.rs` still passes unchanged, and gains a case showing `Volume` has no
  option of the kind.
- `lamfat` reads the stamped date on an image the test writes.
- Kani and fuzzing: none new. The stamp writes two bytes of a slot the existing harnesses read.
- README: "How it compares" no longer lists an access date on read as only `fatfs`'s. The BUGS
  entry on time says a read changes the access date only through this option, on a writable
  volume. The module doc's sentence that "no access date changes on a read" gains that exception.

## Not included

- A stamp on `Volume`, read-only by design.
- A stamp for each `read` call, which would need a clock and a device writer inside `FileReader`.
- An access date on a directory listing. `fatfs` does not do that either.

## Dependencies

It follows the first publish of milestone 813 (a proven FAT crate, released on its own) and blocks
none of it: the option is new, and off by default. It needs no decision beyond the names and the
error's shape.

## Index row

A writable `file_allocation_table` volume may stamp a file's access date when it opens a reader,
once a day at most, while a read-only volume still never writes.
