# 813, appendix: the release assessment

`file_allocation_table` is ruled standalone (2026-11-07 UTC), so its combine question is settled under [the publishing rule](../../../notes/first-publish.md). Its one barrier to a first publish is this
assessment: is it feature complete, and does it offer what no FAT crate on crates.io offers? A
lane fills each gap or files it as a `BUGS` entry.

Read against `partsfoundry/file_allocation_table` at `6b2824d`, its `main`, version
0.1.0-pre.4.

## Verdict

Feature complete for its scope, and unique on four counts that no other crate on crates.io meets
together. It does every operation, long names, write and format included, with no allocator and
no std on stable Rust. It forbids `unsafe` code. Kani proofs cover its parsers and the chain walk.
Every error it returns is a typed value. It is behind on reach (it has no release yet), on setting a time
directly, and on async. The one gap in scope, setting a time, is a `BUGS` entry
([partsfoundry/file_allocation_table#68](https://github.com/partsfoundry/file_allocation_table/pull/68)),
since a setter is an addition a later release can make without breaking a caller.

## Demand

The crates.io API, read on 2026-11-29 (UTC). "90 days" is the API's `recent_downloads`;
"released" is the date of the version read, the newest stable one unless the row says otherwise.
`file_allocation_table` answered 404 on that date; 0.1.0 was published on 2026-12-01.

| crate | what it is | version read | total | 90 days | reverse dependencies | released |
|---|---|---|---|---|---|---|
| `fatfs` | read and write over `std::io` or `core_io` | 0.3.6 | 1,997,540 | 553,149 | 59 | 2023-01-17 |
| `embedded-sdmmc` | an SD card driver over SPI with a FAT volume manager | 0.10.0 | 415,352 | 64,016 | 40 | 2026-08-10 |
| `axfatfs` | a `fatfs` fork | 0.1.0-pre.0 | 52,164 | 1,733 | 3 | 2026-01-27 |
| `starry-fatfs` | a `fatfs` fork for `no_std` | 0.4.1-preview.2 | 48,600 | 12,776 | 3 | 2026-02-06 |
| `lamfat` | a republish of `fatfs`'s unreleased main line | 0.4.3 | 36,576 | 27,341 | 0 | 2026-10-15 |
| `fat32` | a FAT32 library | 0.2.0 | 14,150 | 348 | 1 | 2020-10-16 |
| `hadris-fat` | read, write and format, with an exFAT preview | 2.5.0 | 12,499 | 5,662 | 8 | 2026-10-03 |
| `fat-core` | a forensic reader | 0.2.0 | 8,757 | 6,090 | 2 | 2026-11-12 |
| `ape-fatfs` | a `fatfs` fork | 0.3.0 | 3,847 | 50 | 0 | 2026-08-04 |
| `fatfs-embedded` | bindings to the C FatFs library | 0.1.0 | 1,919 | 34 | 0 | 2024-01-27 |

`hadris-fat`'s newest version is 3.0.0-rc.4. `fatfs` has made no release in 34 months, and a
release request has been open since 2023 ([rafalh/rust-fatfs#81](https://github.com/rafalh/rust-fatfs/issues/81)),
so three of the rows are forks that republish its main line.

## Features

Read from each crate's published source and README. "No allocator" means the feature works with
the crate's `alloc` feature off.

| | `file_allocation_table` | `fatfs` 0.3.6 | `embedded-sdmmc` 0.10.0 | `lamfat` 0.4.3 | `hadris-fat` 2.5.0 |
|---|---|---|---|---|---|
| FAT12, FAT16, FAT32 | all three | all three | FAT16 and FAT32; FAT12 refused | all three | all three |
| long names, read | yes | yes, with `alloc` | yes | yes, with `alloc` | yes |
| long names, write | yes | yes, with `alloc` | no; creates 8.3 names only | yes, with `alloc` | yes, with `alloc` |
| write, rename, directories | yes, rename moves between directories | yes | write and make a directory; no rename | yes | yes, with `alloc` |
| format | yes, a plan of sectors | yes | no | yes, with `alloc` | yes, with `alloc` |
| set a time directly | no (`BUGS`) | yes | no | yes | yes |
| `no_std` on stable Rust | yes | no; needs `core_io` | yes | yes | yes |
| no allocator, every feature | yes | no | yes | no | no |
| sector sizes | 512 to 4,096 | 512 to 4,096 | 512 | 512 to 4,096 | not read |
| partition table | MBR | no | MBR | no | in `hadris-part` |
| `unsafe` | forbidden | used | used | none, not forbidden | used |
| proofs | 35 Kani harnesses, each with a falsification patch | none | none | none | none |
| fuzz targets and a mutation gate | two targets and the gate | none in the package | none in the package | none in the package | none in the package |
| errors | typed, `#[non_exhaustive]`, no strings | `io::Error` from strings | exhaustive, `&'static str` payloads | `#[non_exhaustive]` enum | typed |
| async | no | no | no | no | yes, a feature |

## Where it is ahead

- It is the only crate that writes long names and formats with no allocator, so firmware with no
  heap gets the whole file system. `embedded-sdmmc`, the leading allocator-free crate, writes 8.3
  names only, refuses FAT12 and cannot format.
- It is the only one with proofs: 35 Kani harnesses cover every parse step, the chain walk's
  bound, table writes, allocation and the long-name writer, and each harness has a patch that makes
  it fail.
- It forbids `unsafe` code; `fatfs`, `embedded-sdmmc` and `hadris-fat` use it.
- It builds on stable Rust 1.88 with no std, where `fatfs` 0.3.6 does not build without std at
  all on stable.
- It lists a 128-file directory about 3.5 times faster than `fatfs`, as milestone 1143 (the
  release review's findings) measured it.

## Where it is behind

- Reach: its first release, 0.1.0, is new, against `fatfs`'s 553,149 downloads in 90 days and 59 dependents.
- No call sets an entry's times directly, as `fatfs` and `lamfat` do. A copy keeps its source's
  times through the clock; changing a time without writing a byte is not possible (`BUGS`).
- No async interface, which `hadris-fat` has. Milestone 1129 (the combine review)
  owns it in its byte sinks and sources decision (1143's P2-3).
- No adapter to `embedded-sdmmc-types`' `BlockDevice` or `embedded-storage`, so an SD card driver
  written to one needs a few lines of glue. Milestone 1129's feature-name decision takes this
  (1143's P2-2).
- No GUID partition table, no exFAT, which milestone 923 (exFAT waits for its patents) holds back, and creating
  many entries in one directory is quadratic, as in `fatfs` (1143's P2-7, will not fix).

## The soak's five end conditions

Read on 2026-11-29 (UTC) against [the runbook](../../../notes/crate-move.md#the-soaks-five-end-conditions).

- 1, nife builds against the pinned commit: holds. Its two manifests pin the v0.1.0-pre.3 commit
  with no path dependency, and nife's `main` CI is green.
- 2, the weekly run is green: the run of 2026-11-23 failed on two causes that `main` has since
  fixed (the template pin, moved past release v10 by partsfoundry/file_allocation_table#64, and
  the ruleset's `proofs / loom` check, now required). A lane dispatched a run of `main` to confirm.
- 3, a release dry run is green: waits on the v0.1.0-pre.4 tag, which waits on the red full
  mutation run (partsfoundry/file_allocation_table#66).
- 4, the stranger test: holds; `docs/stranger-test.md` records a run on 2026-11-14.
- 5a, every consumer builds against the tagged release: holds at v0.1.0-pre.3, and moves to
  each new tag by a nife pin pull request.
- 5b, no break from the tag to `main`: a pre-release skips every check, so it holds only in form
  until 0.1.0.
- 5c, no open proposal of a break: holds for the issues and the `BUGS`. For the milestones, the
  architect ruled 1143's doors D1 to D6 on 2026-11-29 (UTC): D1, D2, D4 and D6 keep the built
  option, and D5 defers the organization's feature-name convention until a second adapter feature
  exists. D3 widened every public sector count to `u64`, landed as
  partsfoundry/file_allocation_table@7dd0ffbc41829571fdd45bb0230041c5dcc52893. Milestone 1129's shared decisions on byte sinks
  and sources and on feature names remain.
