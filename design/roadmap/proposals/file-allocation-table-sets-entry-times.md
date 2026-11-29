---
status: PROPOSED
raised: 2026-11-29
milestone_dependencies: 813
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# `file_allocation_table`: a writable volume sets an entry's times directly

Raised by a lane that compared `partsfoundry/file_allocation_table` at `7dd0ffb` with `fatfs`
0.3.6, read from its crates.io package. It is one of six proposals that close the gaps a `fatfs`
user meets on switching; [the `std::io` traits](file-allocation-table-std-io-traits.md) lists the
other five.

Reuse: the private `Stamp` and its `pack` in `src/time.rs`, the slot check behind
`WritableVolume::set_attributes`, and `CivilDateTime`. No new dependency.

## What and why

A tool that copies files onto a FAT image, or packs a directory tree into one, wants each copy to
carry its source's times. A reproducible image wants fixed times. Today the crate stamps every
time from the volume's `Clock`, and no call sets one directly. The README's BUGS entry on time
gives the workaround: set the clock to the source's times before `create_file` and again before
the last `write`. That works, but it couples the clock to the copy loop, and it cannot give a file
a creation time later than its write time.

`fatfs` 0.3.6 users who switch reach for `File::set_created`, `File::set_modified` and
`File::set_accessed`. Those exist in 0.3.6 but carry `#[deprecated]`, whose note says to write a
custom `TimeProvider` instead. They also lose their value: the next write stamps the modified
time from the provider, and with `update_accessed_date` on, the next read stamps the access date.
So a `fatfs` user today sets times either through a deprecated call or through a provider, as
here. This milestone gives a direct call that keeps what it sets until the next write.

## Design sketch

All names here are provisional; the architect names them. They follow `std::fs::FileTimes` and
`std::fs::File::set_times`, as the standard-library naming rule asks.

```rust
pub struct FileTimes { /* each field an Option<CivilDateTime> */ }

impl FileTimes {
    pub const fn new() -> Self;
    pub const fn set_created(self, time: CivilDateTime) -> Self;
    pub const fn set_modified(self, time: CivilDateTime) -> Self;
    pub const fn set_accessed(self, time: CivilDateTime) -> Self;
}

impl<D: WritableSectorDevice, C: Clock, const BUFFER_BYTES: usize>
    WritableVolume<D, C, BUFFER_BYTES>
{
    pub fn set_times(&mut self, entry: &NamedEntry, times: FileTimes)
        -> Result<NamedEntry, WriteError<D::Error>>;
    pub fn set_modified(&mut self, entry: &NamedEntry, time: CivilDateTime)
        -> Result<NamedEntry, WriteError<D::Error>>;
}
```

- `set_times` rewrites only the fields `times` holds and returns the entry as it now stands, as
  `set_attributes` does. It does not take the clock, and it leaves the attributes and the archive
  bit alone.
- It works on a file or a directory. It refuses `.`, `..` and the volume label with
  `WriteError::NotAFile`, a slot that no longer holds `entry` with `WriteError::EntryChanged`, and
  a year outside 1980 to 2107 with `WriteError::TimeOutOfRange`, before it writes anything.
- FAT stores less than a `CivilDateTime` holds, and the docs say exactly what each field keeps. A
  modified time keeps even seconds and rounds an odd one down. A creation time keeps the odd second
  in its hundredths byte. An access time keeps the date only.
- The next write or resize stamps the modified and access fields from the clock, as now. A copy
  sets times after its last write. A rename still keeps every time.

`set_accessed` takes a full `CivilDateTime`, not a date, to match `std`; the docs say the time of
day goes. One alternative takes a date type for it. The crate has no date type today, so this
keeps the surface smaller.

### Prior art

`std::fs::File::set_times` takes a `FileTimes` built the same way, and `File::set_modified` is its
shorthand. Its `set_created` lives behind a platform extension on Windows and Apple systems only.
Linux `utimensat` sets the access and modified times and cannot set a creation time. Windows
`SetFileTime` sets all three, which is what a FAT volume can store.

`fatfs` puts the setters on `File`, holds the change in memory until a flush, and lets the next
write or read overwrite it. Here the call goes through the volume, writes the slot at once, and
nothing but a later write changes it.

## Acceptance

- Tests: set each field alone and all three together, on a file and on a directory, and read them
  back through `created`, `modified` and `accessed`. Check the odd-second and date-only rounding,
  and each refusal. A write after `set_times` restamps the modified and access fields and leaves
  the creation time.
- `lamfat` reads the times `set_times` wrote, field for field, on an image the test writes.
- Kani: a harness over every legal `CivilDateTime` proves that packing and reading back yields the
  stored precision the docs promise, and that a refused year writes nothing.
- Fuzzing: none new. The call parses nothing a disk supplies beyond the slot the existing
  harnesses cover.
- `examples/` drops the clock-swapping copy in favor of `set_times`.
- README: "How it compares" drops the time setters from what only `fatfs` has. The BUGS entry on
  time no longer says that no call sets a time.

## Not included

- Times finer than a second. `CivilDateTime` holds whole seconds; FAT's hundredths byte gains
  nothing from a setter that cannot fill it.
- A time zone. Times stay UTC, as everywhere in the crate.
- An access date on read. [Its own proposal](file-allocation-table-access-date-on-read.md) covers
  that.

## Dependencies

It follows the first publish of milestone 813 (a proven FAT crate, released on its own) and blocks
none of it. The setters are new functions, so 0.1.0 ships without them and a later minor release
adds them. It needs no decision beyond the names.

## Index row

A writable `file_allocation_table` volume sets an entry's creation, modified and access times
directly, so a copy keeps its source's times without swapping the clock.
