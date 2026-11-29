---
status: PROPOSED
raised: 2026-11-29
milestone_dependencies: 813
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# `file_allocation_table`: open and create directories by path

Raised by a lane that compared `partsfoundry/file_allocation_table` at `7dd0ffb` with `fatfs`
0.3.6, read from its crates.io package. It is one of six proposals that close the gaps a `fatfs`
user meets on switching; [the `std::io` traits](file-allocation-table-std-io-traits.md) lists the
other five.

Reuse: `Volume::lookup` and its path splitting in `src/lookup.rs`, `LookupError`,
`NamedEntry::directory_cluster`, `DirectoryCluster::ROOT` and `WritableVolume::create_directory`.
No new dependency.

## What and why

A tool that lays out a boot partition writes `EFI/BOOT/BOOTX64.EFI`. With `fatfs` 0.3.6 that is
`root.create_dir("EFI")?`, then `root.create_dir("EFI/BOOT")?`, then
`root.create_file("EFI/BOOT/BOOTX64.EFI")?`. Every method on its `Dir` takes a path:
`open_dir`, `open_file`, `create_dir`, `create_file`, `remove` and `rename`.

This crate looks entries up by path already: `Volume::lookup` takes `/` or `\`, skips empty
components, and refuses a file in the middle of a path. Everything that changes a directory takes a
`DirectoryCluster` and one name. So the same layout today takes a lookup, a match on
`RootHasNoEntry` for the root, a `directory_cluster` call, and then the create. Each step is
small. Together they are the code every `fatfs` user writes again on switching.

## Design sketch

Names are provisional; the architect names them. They follow `std::fs::create_dir` and
`std::fs::create_dir_all`, with the word spelled out as the crate's other names spell it.

```rust
impl<D: SectorDevice, const BUFFER_BYTES: usize> Volume<D, BUFFER_BYTES> {
    pub fn open_directory(&mut self, path: &str)
        -> Result<DirectoryCluster, LookupError<D::Error>>;
}

impl<D: WritableSectorDevice, C: Clock, const BUFFER_BYTES: usize>
    WritableVolume<D, C, BUFFER_BYTES>
{
    pub fn create_directory_at(&mut self, path: &str)
        -> Result<NamedEntry, PathWriteError<D::Error>>;
    pub fn create_directory_all(&mut self, path: &str)
        -> Result<DirectoryCluster, PathWriteError<D::Error>>;
}
```

- `open_directory` returns `DirectoryCluster::ROOT` for a path with no component, and refuses a
  path whose last component is a file with `LookupError::NotADirectory`. It splits paths exactly
  as `lookup` does.
- `create_directory_at` creates the last component in the directory the rest names. The parent
  must exist, and an existing entry of that name fails with `AlreadyExists`, as
  `create_directory` and `std::fs::create_dir` both do.
- `create_directory_all` creates each missing component in turn, and succeeds when the whole path
  already names a directory, as `std::fs::create_dir_all` does. A file anywhere on the path fails
  with `NotADirectory`. A failure part way leaves the directories it made, as `std` does; the docs
  say so.
- `PathWriteError` joins `LookupError`'s refusals with `WriteError`'s. A lane may instead widen
  `WriteError`; it brings that choice with the names.

The crate still takes no path for a file create, a removal or a rename. A caller passes
`open_directory(parent)` and the name, which reads as plainly and keeps one way to do each thing.

### Prior art

`fatfs` splits on `/` alone, trims slashes at each end, and creates the last component only: a
missing parent fails with `NotFound`. Unlike `std`, its `create_dir` opens a directory that exists
and returns it, and its `create_file` opens an existing file. Here an existing name is an error, as
in `std`, because a create that silently opens hides a typo in a layout. A `fatfs` caller who
relied on that gets `create_directory_all`, which is the idempotent form `std` offers.

## Acceptance

- Tests: `open_directory` on the root, on a nested directory through each separator, on a file,
  and on a missing name. `create_directory_at` with a present and a missing parent and an existing
  name. `create_directory_all` on a fresh path, on a path that exists, on one with a file in the
  middle, and on one that fills the volume part way.
- `lamfat` lists the tree an `EFI/BOOT` layout writes.
- Fuzzing: a new target opens arbitrary image bytes and runs `lookup` and `open_directory` on an
  arbitrary path. No target walks a path today, and a path walk reads directory bytes from the
  disk. Kani: none new, since the path splitting is `lookup`'s.
- `examples/image.rs` lays out `EFI/BOOT` with `create_directory_all`.
- README: "How it compares" says directories open and create by path.

## Not included

- Paths for `create_file`, `remove_file`, `remove_directory` and `rename`.
- A current directory, or any reading of `.` and `..` in a path beyond what `lookup` does today.
- A recursive removal.

## Dependencies

It follows the first publish of milestone 813 (a proven FAT crate, released on its own) and blocks
none of it: every call here is new. It needs no decision beyond the names and the error's shape.

## Index row

`file_allocation_table` opens a directory by path and creates one, or a whole path of them, the
way `std::fs::create_dir` and `create_dir_all` do.
