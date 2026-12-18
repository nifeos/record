# Review package: `nifefs`

*Name: provisional, minted by lane lane/5033-nifefs-move. The `nifefs` package of [crate-reviews.md](../crate-reviews.md).*

The architect cleared this package on 2026-12-18 (UTC), and ruled the names with it (option A,
below). The clearance approves `nifeos/nifefs` for the crate's move from nife, under the rulings of
2026-12-17 in [nifeos/nife#5033](https://github.com/nifeos/nife/issues/5033): `publish = false`, no
tag, no publish, and the `Name:` blocks stay. The crate sits off journey 5 and never publishes. The
outside review is [the proposal](../../design/roadmap/proposals/nifefs-outside-review.md). The crate
stands at `nifeos/nifefs@01062b2a6a2a61a6c51d5c776370327ee22267c4`, with its `check` and `proofs`
runs green, and [nifeos/nife#5051](https://github.com/nifeos/nife/pull/5051) carries the move in
nife. The measurements below are the review's, at nife `main` `1dac7811c`.

## In one paragraph

`nifefs` is a read-only, flat, fixed-size boot archive format (`CRKR0002`) as pure computation. It
is `no_std` with no `unsafe` and no dependencies. Its one source file holds 638 lines, 16 host
tests, one doctest and two Kani harnesses. It writes images with `write_image` and reads them with
`Fs::parse`. calef ratified the crate name on 2026-08-01 as `crickerfs`, and it took `nifefs` with
the OS. The design note `notes/nifefs.md` belongs to the crate and leaves with it.

## Identity

| item | value |
|---|---|
| crate | `nifefs`, ratified 2026-08-01 as `crickerfs`, renamed `nifefs` with the OS |
| identity | `MAGIC` = `*b"CRKR0002"`, a wire literal, with the version in the last four bytes; decision 0307's `CRKR0003` variable-width format is a later ruled change, not this move |
| version | `0.1.0`, no tag |
| edition, `rust-version` | 2024, no `rust-version`; the crate builds on stable for the host and the three bare-metal targets, and the move writes `1.88` |
| license | `license.workspace = true` at the review (`MIT OR Apache-2.0`); the move copies both texts |
| `publish` | `false` |
| dependencies | none |
| lints | `[lints] workspace = true` at the review; the move writes the tables literally |
| size | 4 tracked files, `src/lib.rs` 638 lines, two falsification patches |
| suite | 16 host tests, one doctest, two Kani harnesses |

## Who in nife depends on it

Ten consumer manifests reach the crate by a path dependency with `version = "0.1.0"`:

| manifest | scope |
|---|---|
| `components` | path |
| `crates/initial_ramdisk_writer` | path |
| `crates/sealed_pair` | path |
| `crates/system_initializer` | path |
| `fixtures` | path |
| `fuzz` | path |
| `kernel` | path |
| `system_tests` | dev |
| `uefi_loader` | build |
| `xtask` | path |

The move pins the crate from nine of these manifests. `fuzz` drops its dependency and its
`nifefs_roundtrip` target with the crate. Each pin reads

```
nifefs = { version = "0.1.0", git = "https://github.com/nifeos/nifefs", rev = "01062b2a6a2a61a6c51d5c776370327ee22267c4" }
```

Tooling rows and lists name the crate:

| tooling | what it carries |
|---|---|
| `packages/contracts.package.toml` | lists the crate |
| `packages/homes.toml` | says `notes/nifefs.md` leaves with the crate |
| `helpers/trust_boundary_crates.tsv` | the row `nifefs shared components,fixtures,kernel` |
| `script/verify` | the row `nifefs 2` |
| `.github/workflows/kani-reach.yml` | the default package list |
| `.cargo/mutants-baseline.txt` | the row `nifefs 107 0 0 8`, from the census of 2026-10-19 |
| `helpers/template_report_baseline.txt` | the rows `abbreviations 30`, `prose_acronyms 4`, `readme_acronyms 2` and `register_names 4` |
| `helpers/kani-peaks.tsv` | the row for Kani 0.68.0 at 390 MiB |
| `notes/project-metrics/falsification-times.tsv` | the rows `32.3` s and `1.5` s |
| `script/fuzz` | the target in its targets list and its `--list` line |
| `fuzz/seeds/README.md` | a row |

Five crates mention `crates/nifefs` in docs without depending on it: `crates/package_archive/src/lib.rs`,
`crates/measured_boot/src/lib.rs`, `crates/installed_programs/src/approval.rs`,
`crates/loaded_image_check/src/lib.rs` and `crates/program_table/src/program/catalog.rs`.
`tools/ext4_oracle/qemu_round_trip.py` uses `target/nifefs-blank.img`, not the crate.

## What was run

Every result below comes from nife `1dac7811c`.

| command | result |
|---|---|
| `cargo test -p nifefs` | 16 host tests and 1 doctest pass |
| `script/crate-standalone --no-kani nifefs` | 10 failures, every one move work: inherited `license` and `lints`, no `rust-version`, no README, no `LICENSE-MIT`, no `LICENSE-APACHE`, 5 milestone citation lines, 2 architect's-name lines, 11 paths into the nife tree, 1 section citation. The build passes on stable for the host and `aarch64-unknown-none-softfloat`, `riscv64imac-unknown-none-elf` and `x86_64-unknown-none` |
| `script/crate-move --dry-run --no-build --into <scratch> nifefs` | stages at crate-workflows `v34` (`cc7b36fa1475`), with 20 findings for the move lane: no README; inherited `license` and `lints`; no `rust-version`; `standalone` 11 lines (first: no `LICENSE-MIT`); prose caps 3 lines; passive voice 7 lines; acronyms 5 lines (first `NUL` in `src/lib.rs`); spelled-out words 2 lines (first `DIR_BLOCKS`, writes `directory`); register names 5 lines (first `HEADER_LEN`); question shape 2 lines (first `name_eq`); README badge row 9 lines (no `rust-version`); typos 15 lines (first `nife`, should be `knife`); citations 5 milestone, 2 architect's name, 11 tree-path, 1 section and 2 path-outside-crate lines; mentions nife 2 lines in `src/lib.rs`; one tree-path citation in the template scaffold's README; and `organization` rewrites `nifeos` to `partsfoundry`, which this nifeos move must not keep. The rewrite strips the two `Name:` blocks and regenerates both patches for `-p1`; the issue ruling keeps the blocks. The staged fuzz directory carries `nifefs_roundtrip` with `public-crash-inputs: true` |
| `script/crate-review-packet nifefs` | 4 tracked files, 638 lines, no `unsafe`, no dependencies, 2 harnesses paired with 2 patches, 10 dependent manifests, 15 files outside `design/`, `notes/` and `briefs/` that name `crates/nifefs` |
| `python3 helpers/name_release.py --draft nifefs` | 21 rows, 2 ratified (`nifefs` and `MAXIMUM_FILES`), 19 without a `Name:` block |

`script/crate-move` and `script/crate-standalone` are the only heavy commands run; Kani and the
falsification replays did not run.

Not run, and so not claimed: the Kani proofs and falsification replays (heavy; the new
repository's CI runs them), the stranger test, mutation, `cargo-semver-checks` and the template
workflows.

## Public API

| group | items |
|---|---|
| constants | `BLOCK` 512, `MAGIC`, `DIRECTORY_BLOCKS` 14, `HEADER_BYTES` 12, `MAXIMUM_NAME_BYTES` 32, `ENTRY_BYTES` 40, `ENTRIES_IN_FIRST_BLOCK` 12, `MAXIMUM_FILES` 178 |
| `Error` | `BadMagic`, `TooManyFiles`, `NameTooLong`, `NameHasNul`, `OutOfBounds`, `Truncated` |
| `Entry` | public fields `name`, `start_block` and `len`; `name_str() -> Option<&str>`; `is_named(&self, name: &str) -> bool` |
| `Fs<'a>` | `parse(&'a [u8]) -> Result<Self, Error>`, `len`, `is_empty`, `entries`, `read(&self, name: &str) -> Option<&'a [u8]>` |
| writing | `write_image(files: &[(&str, &[u8])], out: &mut [u8]) -> Result<usize, Error>`, `image_size(files: &[(&str, &[u8])]) -> usize` |

No public signature names a type from another crate. No `unsafe` exists, and `Fs` holds a borrowed
slice and a count.

A stranger meets four surprises. The format has no directories, writes or permissions. The reader
takes a duplicate name from the first entry that carries it. A non-UTF-8 name reads back `None`
from `name_str`, and `read` cannot find it. The EL0 block driver sees only the first
`ENTRIES_IN_FIRST_BLOCK` entries.

## Proofs and falsification patches

The crate holds two harnesses, each with one patch.

| harness | patch | what it proves |
|---|---|---|
| `the_validation_implies_reads_slice_is_in_bounds` | `falsifications/verification.the_validation_implies_reads_slice_is_in_bounds.patch` | every accepted entry yields `start <= end <= image_len`, and the on-disk equality of block and length, by calling `Fs::entry_bounds` |
| `a_short_image_is_refused_not_indexed` | `falsifications/verification.a_short_image_is_refused_not_indexed.patch` | every image shorter than the directory span returns `Error::Truncated`, with `#[kani::unwind(9)]` |

The harness and patch pairing is one to one, and each patch lives in the crate repository. The
recorded falsification times are 32.3 s and 1.5 s. Whole-parse totality and `name_str` stay
deliberately unproved, and the crate's fuzz target says so.

## Names

`python3 helpers/name_release.py --draft nifefs` lists 21 names. calef ratified `nifefs` on
2026-08-01 under the name `crickerfs`, and it took `nifefs` with the OS. `MAXIMUM_FILES` carries
ratification on 2026-10-27 ([nifeos/nife#2797](https://github.com/nifeos/nife/pull/2797)). 19 public
names carry no block: `BLOCK`, `DIRECTORY_BLOCKS`, `ENTRIES_IN_FIRST_BLOCK`, `ENTRY_BYTES`, `Entry`,
`Error`, `Fs`, `HEADER_BYTES`, `MAGIC`, `MAXIMUM_NAME_BYTES`, `entries`, `image_size`, `is_empty`,
`is_named`, `len`, `name_str`, `parse`, `read` and `write_image`. Both `Name:` blocks stay, and the
crate repository carries them.

The template's naming gates at ceiling 0 refuse six names. Integer constants cannot use the kept
form, and a source claim for the question shape would be false. The architect ruled option A on
2026-12-18 (UTC): the five take these names, and the crate and every caller carry them.

| at the review | rule | name ruled |
|---|---|---|
| `DIR_BLOCKS` | spelled-out words | `DIRECTORY_BLOCKS` |
| `HEADER_LEN` | a quantity spells its unit | `HEADER_BYTES` |
| `NAME_LEN` | a maximum spells the bound | `MAXIMUM_NAME_BYTES` |
| `ENTRY_LEN` | a quantity spells its unit | `ENTRY_BYTES` |
| `name_eq` | question shape | `is_named` |

`Entry.len` keeps the kept form, with the first paragraph of its doc comment reading `(len, the
nifefs format specification)` and with `#[doc(alias = "length")]`.

The ruling reaches `components`, `crates/sealed_pair`, `crates/installed_programs`,
`crates/package_archive` and the crate's own fuzz target.

## License

`MIT OR Apache-2.0`. The crate adapts no source, and the move copies `LICENSE-MIT` and
`LICENSE-APACHE`.

## The move

Every item below is done. The crate repository at
`nifeos/nifefs@01062b2a6a2a61a6c51d5c776370327ee22267c4` carries the crate's own items, with its
`check` and `proofs` runs green. [nifeos/nife#5051](https://github.com/nifeos/nife/pull/5051)
carries the callers, the documentation and the tooling lists in nife.

| item | state |
|---|---|
| P0-1, the manifest and files do not stand alone | Done at the move |
| P0-2, the README and the crate design note are not in the repository | Done at the move |
| P0-3, shipped text cites nife | Done at the move |
| P0-4, the template naming gates refuse six names | Done, ruled 2026-12-18 (UTC) |
| P0-5, the move tooling assumes partsfoundry and strips `Name:` blocks | Done at the move |
| P0-6, other template gates fail at ceiling 0 | Done at the move |
| P1-7, the error type lacks `Display` and `core::error::Error` | Done at the move |
| P1-8, `write_image` panics on a short output and leaves a partial image | Done at the move |
| P1-9, the fuzz target claims Kani proves parse totality | Done at the move |
| P2-10, the reader accepts data inside the directory and cannot address non-UTF-8 names | Done at the move |
| P2-11, consumer docs and the record fuzzing section still name the crate in nife | Done at the move |
| the reading and clearance of this package, and approval of `nifeos/nifefs` | Done, 2026-12-18 (UTC) |

## Outstanding

The repository is approved and its `check` and `proofs` runs pass at `01062b2a6a`.
[nifeos/nife#5051](https://github.com/nifeos/nife/pull/5051) moves the crate and its nine consumer
manifests onto the pin. The crate never publishes, and it owes no first-publish appendix.

## Recommendation

The architect cleared this package on 2026-12-18 (UTC), with the names ruling A applied. The crate
moves to `nifeos/nifefs` at `01062b2a6a2a61a6c51d5c776370327ee22267c4`, with `publish = false`, no
tag and no publish, and [nifeos/nife#5051](https://github.com/nifeos/nife/pull/5051) pins that
commit from nife.
