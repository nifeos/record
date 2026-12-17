# Review package: `nifefs`

*Name: provisional, minted by lane lane/5033-nifefs-move. The `nifefs` package of [crate-reviews.md](../crate-reviews.md).*

The architect reads this package to clear `nifefs` for its move from nife to `nifeos/nifefs`,
under the rulings of 2026-12-17 in [nifeos/nife#5033](https://github.com/nifeos/nife/issues/5033):
`publish = false`, no tag, no publish, and the `Name:` blocks stay. The crate sits off journey 5
and never publishes. The outside review is
[the proposal](../../design/roadmap/proposals/nifefs-outside-review.md). This package describes the
crate as nife `main` at `1dac7811c` leaves it.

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
| license | `license.workspace = true` today (`MIT OR Apache-2.0`, and the move copies both texts) |
| `publish` | `false` |
| dependencies | none |
| lints | `[lints] workspace = true` today |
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

`fuzz/fuzz_targets/nifefs_roundtrip.rs` is the one fuzz target.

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
| `notes/fuzzing/targets.md` (this record) | the section `nifefs_roundtrip and package_archive_roundtrip` |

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
| constants | `BLOCK` 512, `MAGIC`, `DIR_BLOCKS` 14, `HEADER_LEN` 12, `NAME_LEN` 32, `ENTRY_LEN` 40, `ENTRIES_IN_FIRST_BLOCK` 12, `MAXIMUM_FILES` 178 |
| `Error` | `BadMagic`, `TooManyFiles`, `NameTooLong`, `NameHasNul`, `OutOfBounds`, `Truncated` |
| `Entry` | public fields `name`, `start_block` and `len`; `name_str() -> Option<&str>`; `name_eq(&self, name: &str) -> bool` |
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
| `the_validation_implies_reads_slice_is_in_bounds` | `crates/nifefs/falsifications/verification.the_validation_implies_reads_slice_is_in_bounds.patch` | every accepted entry yields `start <= end <= image_len`, and the on-disk equality of block and length, by calling `Fs::entry_bounds` |
| `a_short_image_is_refused_not_indexed` | `crates/nifefs/falsifications/verification.a_short_image_is_refused_not_indexed.patch` | every image shorter than the directory span returns `Error::Truncated`, with `#[kani::unwind(9)]` |

The harness and patch pairing is one to one. The recorded falsification times are 32.3 s and
1.5 s. Whole-parse totality and `name_str` stay deliberately unproved. The fuzz target calls the
two harnesses a proof of `Fs::parse` totality, and they are no such proof.

## Names

`python3 helpers/name_release.py --draft nifefs` lists 21 names. calef ratified `nifefs` on
2026-08-01 under the name `crickerfs`, and it took `nifefs` with the OS. `MAXIMUM_FILES` carries
ratification on 2026-10-27 ([nifeos/nife#2797](https://github.com/nifeos/nife/pull/2797)). 19 public names carry no
block: `BLOCK`, `DIR_BLOCKS`, `ENTRIES_IN_FIRST_BLOCK`, `ENTRY_LEN`, `Entry`, `Error`, `Fs`,
`HEADER_LEN`, `MAGIC`, `NAME_LEN`, `entries`, `image_size`, `is_empty`, `len`, `name_eq`,
`name_str`, `parse`, `read` and `write_image`. Both `Name:` blocks stay when the crate moves.

The template's naming gates at ceiling 0 refuse six names. Integer constants cannot use the kept
form, and a source claim for `name_eq` would be false, so this package recommends these provisional
renames:

| now | rule | provisional rename |
|---|---|---|
| `DIR_BLOCKS` | spelled-out words | `DIRECTORY_BLOCKS` |
| `HEADER_LEN` | a quantity spells its unit | `HEADER_BYTES` |
| `NAME_LEN` | a maximum spells the bound | `MAXIMUM_NAME_BYTES` |
| `ENTRY_LEN` | a quantity spells its unit | `ENTRY_BYTES` |
| `name_eq` | question shape | `is_named` |

`Entry.len` keeps the kept form, with the doc comment `(len, the nifefs format specification)` and
`#[doc(alias = "length")]`.

The move lane applies the renamed names with their callers in `components`, `crates/sealed_pair`,
`crates/installed_programs`, `crates/package_archive` and `fuzz/fuzz_targets/nifefs_roundtrip.rs`.
The architect rules on them with the clearance.

## License

`MIT OR Apache-2.0`. The crate adapts no source, and the move copies `LICENSE-MIT` and
`LICENSE-APACHE`.

## What still blocks the move

| item | owner |
|---|---|
| P0-1, the manifest and files do not stand alone | move lane |
| P0-2, the README and the crate design note are not in the repository | move lane |
| P0-3, shipped text cites nife | move lane |
| P0-4, the template naming gates refuse six names | the architect, ruling with the clearance |
| P0-5, the move tooling assumes partsfoundry and strips `Name:` blocks | move lane |
| P0-6, other template gates fail at ceiling 0 | move lane |
| P1-7, the error type lacks `Display` and `core::error::Error` | move lane |
| P1-8, `write_image` panics on a short output and leaves a partial image | move lane |
| P1-9, the fuzz target claims Kani proves parse totality | move lane |
| P2-10, the reader accepts data inside the directory and cannot address non-UTF-8 names | move lane |
| P2-11, consumer docs and the record fuzzing section still name the crate in nife | move lane |
| the reading and clearance of this package, and approval of `nifeos/nifefs` | the architect |

## Outstanding

The architect reads and clears this package, and approves `nifeos/nifefs` with `publish = false`,
no tag and no publish. The move lane completes its items. The new repository's `check` and
`proofs` runs come green at the commit nife pins. The crate never publishes, and it owes no
first-publish appendix.

## Recommendation

This package is ready for the architect's clearance to move the crate to `nifeos/nifefs`
(`publish = false`, no tag, no publish), with the move lane's items and the names ruling applied
before or at the move.
