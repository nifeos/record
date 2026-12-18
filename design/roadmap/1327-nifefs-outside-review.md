---
status: BUILT
raised: 2026-12-17
built: 2026-12-18
delivered_by: nifeos/nife#5051
promoted_from: nifefs-outside-review
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1327. `nifefs`: what an outside maintainer would fix before its move

A read-only outside review of `crates/nifefs` at nife `1dac7811c` raised this on 2026-12-17 (UTC).
It changes nothing. It lists what the move lane changes before the crate leaves for `nifeos/nifefs`
under [nifeos/nife#5033](https://github.com/nifeos/nife/issues/5033). The baseline that stays
closed is the ratified crate name `nifefs` (2026-08-01, `crickerfs` before the OS rename), the
ratified `MAXIMUM_FILES` (2026-10-27,
[nifeos/nife#2797](https://github.com/nifeos/nife/pull/2797)), and the 2026-12-17 rulings:
repository `nifeos/nifefs`, `publish = false`, no tag, no publish, `Name:` blocks kept.

Reuse: crate-workflows `v34` (`cc7b36fa1475`), `script/crate-review-packet`,
`script/crate-standalone`, `script/crate-move --dry-run`, the crate's 16 host tests, its one
doctest and its two Kani harnesses with their falsification patches. No new tool.

## Goal

A stranger reads the format, builds and tests the crate, and runs its two proofs from the
repository alone. The crate repository's template checks pass at ceiling 0. No nife path,
milestone, section or test string remains outside the kept `Name:` blocks.

## What was checked, and how

The review read the crate, its ten consumers and the tooling that names it at nife `1dac7811c`.
[The package](../../notes/crate-reviews/nifefs.md) holds the full account.

| check | result |
|---|---|
| `cargo test -p nifefs` | 16 host tests and one doctest, all green |
| `script/crate-standalone --no-kani nifefs` | 10 failures, all of them move work: inherited `license` and `lints`, no `rust-version`, no README, no `LICENSE-MIT`, no `LICENSE-APACHE`, 5 milestone citation lines, 2 architect's-name lines, 11 paths into the nife tree and 1 section citation. The host and the three bare-metal targets `aarch64-unknown-none-softfloat`, `riscv64imac-unknown-none-elf` and `x86_64-unknown-none` all build on stable |
| `script/crate-move --dry-run --no-build --into <scratch> nifefs` | the dry run stages at crate-workflows `v34` (`cc7b36fa1475`) and reports 20 findings for the move lane. They are: no README; inherited `license` and `lints`; no `rust-version`; `standalone` 11 lines (first: no `LICENSE-MIT`); prose caps 3 lines; passive voice 7 lines; acronyms 5 lines (first `NUL` in `src/lib.rs`); spelled-out words 2 lines (first `DIR_BLOCKS`, writes `directory`); register names 5 lines (first `HEADER_LEN`); question shape 2 lines (first `name_eq`); README badge row 9 lines (no `rust-version`); typos 15 lines (first `nife`, should be `knife`); citations 5 milestone, 2 architect's name, 11 tree-path, 1 section and 2 path-outside-crate lines; mentions nife 2 lines in `src/lib.rs`; one tree-path citation in the template scaffold's README; and `organization` rewrites `nifeos` to `partsfoundry`, which this nifeos move must not keep. The rewrite removes the two `Name:` blocks and rebuilds both patches for `-p1`, while the issue ruling keeps the blocks. The staged fuzz directory carries `nifefs_roundtrip` with `public-crash-inputs: true` |
| `script/crate-review-packet nifefs` | 4 tracked files, 638 lines, no `unsafe`, no dependencies, 2 harnesses paired with 2 patches, 10 dependent manifests, and 15 files outside `design/`, `notes/` and `briefs/` that name `crates/nifefs` |
| `python3 helpers/name_release.py --draft nifefs` | 21 rows, 2 ratified (`nifefs` and `MAXIMUM_FILES`), 19 without a `Name:` block |

`script/crate-move` and `script/crate-standalone` are the only heavy commands; Kani and the
falsification replays did not run.

## Prior art

The format stays internal to nifeos under the ownership rule of 2026-12-08, and it never publishes.
So the comparison is the record's own archive decision,
[decision 0146 (archive and compression: write or take)](../decisions/0146-archive-and-compression-write-or-take.md),
which kept `nifefs` over `tar-no-std`/ustar, and [notes/prior-art.md](../../notes/prior-art.md).
This review does not reopen that decision. The crate has no crates.io publication page, so no
crates.io prior-art table applies.

## Finding status

- P0-1, the manifest and files do not stand alone: Done, nifeos/nife#5051.
- P0-2, the README and the crate design note are not in the repository: Done, nifeos/nife#5051.
- P0-3, shipped text cites nife: Done, nifeos/nife#5051.
- P0-4, the template naming gates refuse six names: Done, nifeos/nife#5051.
- P0-5, the move tooling assumes partsfoundry and strips Name blocks: Done, nifeos/nife#5051.
- P0-6, other template gates fail at ceiling 0: Done, nifeos/nife#5051.
- P1-7, the error type lacks Display and core::error::Error: Done, nifeos/nife#5051.
- P1-8, write_image panics on a short output and leaves a partial image: Done, nifeos/nife#5051.
- P1-9, the fuzz target claims Kani proves parse totality: Done, nifeos/nife#5051.
- P2-10, the reader accepts data inside the directory and cannot address non-UTF-8 names: Done, nifeos/nife#5051.
- P2-11, consumer docs and the record fuzzing section still name the crate in nife: Done, nifeos/nife#5051.

## The items

Each item names its finding, its evidence, the change the move lane makes, the door and the effort
(XS, S, M or L).

### P0-1, the manifest and files do not stand alone

Finding. The manifest and files cannot stand alone.

Evidence. `Cargo.toml` inherits `license` and `[lints]`, and it has no `rust-version`, description,
repository, readme, keywords, categories or docs.rs targets. Its `publish` comment names
`crates/publish-allowlist.txt`.

Change. Write `license = "MIT OR Apache-2.0"` and `rust-version = "1.88"`. Write the literal lint
tables, including `unsafe_op_in_unsafe_fn`, `missing_docs` and the `cfg(kani)` check-cfg entry. Add
`description`, `repository = "https://github.com/nifeos/nifefs"`, `readme`, keywords, categories
and the three docs.rs targets. Copy `LICENSE-MIT` and `LICENSE-APACHE`. Replace the publish comment
with one sentence a stranger can act on.

Door. Two-way. Effort. S.

### P0-2, the README and the crate design note are not in the repository

Finding. The crate has no README. `notes/nifefs.md` is the crate's format design note, and
`packages/homes.toml` says it leaves with the crate.

Evidence. The dry run reports no README, and the note holds the only format description.

Change. Write a README in the template's sections (`## EXAMPLES`, `## What is proven`,
`## Building and testing`, `## BUGS`, `## Minimum Rust version`, `## License`, and the badge row
with `nifeos/nifefs`), under the template's prose caps and passive ceiling. Move the crate's format
description into the README or `docs/format.md`, with no nife-only prose. Delete `notes/nifefs.md`
and its `packages/homes.toml` entry from nife.

Door. Two-way. Effort. S.

### P0-3, shipped text cites nife

Finding. The crate's text cites nife in places a stranger cannot follow.

Evidence. `script/crate-standalone --no-kani` and the dry run list 5 milestone, 11 tree-path, 1
section and 2 architect's-name lines in the crate. They list 2 mentions of nife as the test string
`welcome to nife`, the fuzz target's `nifeos/record:notes/fuzzing/targets.md` citation, and patch
headers citing milestones and pull requests.

Change. Rewrite the crate docs, tests, fuzz target and patch headers into the crate's own words.
Regenerate both patches over the rewritten source. Keep both `Name:` blocks, since the 2026-12-17
ruling overrides the runbook's strip.

Door. Two-way. Effort. S.

### P0-4, the template naming gates refuse six names

Finding. Six names fail the template's gates at ceiling 0.

Evidence. The gates refuse six names. Five take a rename: `DIR_BLOCKS` under spelled-out words,
`HEADER_LEN`, `NAME_LEN` and `ENTRY_LEN` under register names, and `name_eq` under question shape.
`Entry.len` uses the kept form.

Change. Apply the recommendation in the package's Names section: `DIRECTORY_BLOCKS`,
`HEADER_BYTES`, `MAXIMUM_NAME_BYTES`, `ENTRY_BYTES` and `is_named`, and keep `Entry.len` with its
source-stated doc and alias. Apply them in the crate and its callers.

Door. Two-way. Effort. S.

### P0-5, the move tooling assumes partsfoundry and strips Name blocks

Finding. The move tooling would land the crate under the wrong organization and drop its
provenance.

Evidence. `script/crate-move --dry-run` writes `partsfoundry/nifefs` into the manifest and README
badges, rewrites `@nifeos/crate-maintainers` and `deny.toml`'s allowed source to partsfoundry, and
strips the two `Name:` blocks. The issue rules `nifeos/nifefs`, shared settings applied for
nifeos, `publish = false`, no tag and no publish, and `Name:` blocks kept.

Change. Use `nifeos/nifefs` in `repository`, README badges, CODEOWNERS and `deny.toml` allowed
sources (`github = ["nifeos", "partsfoundry"]` as on `nifeos/user_mode_runtime`), while workflow
callers still call `partsfoundry/crate-workflows`. Restore the two `Name:` blocks after staging.
Create the repository only after the architect clears the package.

Door. One-way (the issue rules the repository name). Effort. S.

### P0-6, other template gates fail at ceiling 0

Finding. The remaining template gates fail at ceiling 0.

Evidence. The dry run reports other failures at ceiling 0. Acronyms `NUL`, `EL0`, `DMA` and `TCB`
stand unexpanded. Fifteen typo lines come from `nife`. The staged README holds 3 prose-cap lines
and 7 passive-voice lines, and its badge row makes 9 lines from the missing `rust-version`. A
scaffold README path citation appears. The template report baseline rows `abbreviations 30`,
`prose_acronyms 4`, `readme_acronyms 2` and `register_names 4` leave nife, and the template starts
at zero.

Change. Expand acronyms at first use, add a crate `_typos.toml` with reasons for proper words the
move needs, write the README under the caps, and make every check pass at ceiling 0 in the new
repository.

Door. Two-way. Effort. S.

### P1-7, the error type lacks Display and core::error::Error

Finding. `Error` carries no readable form of its own.

Evidence. `Error` derives `Debug`, `Clone`, `Copy`, `PartialEq` and `Eq`, and it has no `Display`,
no `core::error::Error` and no `#[non_exhaustive]`. `sealed_pair` restates its phrases in
`archive_error_words` because `Error` has no `Display`.

Change. Follow decision 329's error convention: implement `Display`, implement
`core::error::Error`, mark `Error` and any named-field variant `#[non_exhaustive]`, and let callers
print it. Add `#![forbid(unsafe_code)]`.

Door. Two-way. Effort. S.

### P1-8, write_image panics on a short output and leaves a partial image

Finding. `write_image` touches the output before it knows the output fits.

Evidence. `write_image` clears `out` and writes the header before it checks that `out` is long
enough, so a short buffer panics at `out[0..8]`. A too-short data buffer returns `Error::OutOfBounds`
after a partial write. The doc promises only that a rejected name leaves no partial archive.

Change. Check `out.len() < image_size(files)` before writing any byte and return
`Error::OutOfBounds`. Document `# Errors` and `# Panics` (none when the guard holds). Add a host
test that an empty buffer comes back refused and unchanged. Keep `image_size` and `write_image`
accepting the same rejected names before any write.

Door. Two-way. Effort. XS.

### P1-9, the fuzz target claims Kani proves parse totality

Finding. The fuzz target overstates the proofs.

Evidence. `fuzz/fuzz_targets/nifefs_roundtrip.rs` opens with "Kani already proves `Fs::parse`
total", while the crate docs and `notes/nifefs.md` say whole-parse totality did not converge and
only two harnesses cover entry arithmetic and the length guard.

Change. State what the two harnesses prove in the fuzz target and the README, and keep whole-parse
totality recorded as unproved.

Door. Two-way. Effort. XS.

### P2-10, the reader accepts data inside the directory and cannot address non-UTF-8 names

Finding. The reader accepts two shapes a stricter format would refuse.

Evidence. `Fs::parse` bounds-checks every entry with `entry_bounds`, but it does not require
`start_block >= DIR_BLOCKS`, so an accepted image can make `read` return header bytes.
`Entry::name_str` and `read(&str)` cannot address a non-UTF-8 name.

Change. Record both limits in the crate's `BUGS` section and README, and keep the bounds proof as
the safety property.

Door. Two-way. Effort. XS.

### P2-11, consumer docs and the record fuzzing section still name the crate in nife

Finding. Text outside the crate still points into nife.

Evidence. `crates/package_archive`, `crates/measured_boot`, `crates/installed_programs`,
`crates/loaded_image_check` and `crates/program_table` mention `crates/nifefs` in docs. The
record's `notes/fuzzing/targets.md` keeps the `nifefs_roundtrip` section.

Change. Repoint or reword the consumer docs when the crate leaves, and remove the
`nifefs_roundtrip` section from `notes/fuzzing/targets.md` in the record's move follow-up.

Door. Two-way. Effort. XS.

## Decisions

The architect cleared [the package](../../notes/crate-reviews/nifefs.md) on 2026-12-18 (UTC) on
[nifeos/nife#5051](https://github.com/nifeos/nife/pull/5051). The clearance approves
`nifeos/nifefs` with `publish = false`, no tag and no publish.

### The names the template gates refuse

Ruled 2026-12-18 (UTC), option A: the crate carries `DIRECTORY_BLOCKS`, `HEADER_BYTES`,
`MAXIMUM_NAME_BYTES`, `ENTRY_BYTES` and `is_named`, with `Entry.len` kept under its stated source and
`#[doc(alias = "length")]`, applied with every caller. The ruling refuses option B, whose source
claim for the question shape would be false.

Door. Two-way (an unpublished nifeos crate with no tag and no publish).

## Done when

Every finding reads Done, At the move, At the release or Will not fix. The names ruling is
recorded. The architect clears the review package. The move repository's `check` and `proofs` run
green at the commit nife pins. `script/crate-standalone` reports no standalone blocker.

## BUGS

- The review did not run Kani or the falsification replays, the stranger test, mutation or the
  template workflows.
- The prior-art comparison is the record's own archive decision. The review made no crates.io
  comparison, because the crate never publishes.

## Follow-on

- **Done.** Every finding landed in [nifeos/nife#5051](https://github.com/nifeos/nife/pull/5051). The
  crate stands at `nifeos/nifefs@01062b2a6a`, with `check` and `proofs` green, and it never
  publishes.

## Index row

The review package and findings for `nifefs` before its move to `nifeos/nifefs` with
`publish = false`, no tag and no publish.
