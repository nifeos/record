# Review package: `measured_boot`

*Name: provisional, minted by lane lane/5032-measured-boot-move. The `measured_boot` package of
[crate-reviews.md](../crate-reviews.md), in its own file because the packages together outgrow the
page.*

The architect cleared this package on 2026-12-21 (UTC) ([nifeos/nife#5141](https://github.com/nifeos/nife/pull/5141),
the ruling "A") and approved the crate's own repository, `nifeos/measured_boot`, under
[nifeos/nife#5032](https://github.com/nifeos/nife/issues/5032): `publish = false`, no tag and no
publish. The 2026-12-17 (UTC) rulings on
[nifeos/nife#5031](https://github.com/nifeos/nife/issues/5031) split `measured_boot` where
crates.io candidacy begins. The hash and the digest-text codec became
`partsfoundry/sha256_digest` and left in nifeos/nife#5065. What remains is the measurement
manifest, the boot verdict and the loader digest words. That remainder is what this package reviews,
and the review comes after the split. The outside review is
[the proposal](../../design/roadmap/proposals/measured-boot-outside-review.md).
Every measurement below comes from the lane worktree at nife `2d1137bc76`, whose parent is
`origin/main` at `df5c5d371d`. The crate now stands at
[`nifeos/measured_boot@0cad67c1a097636919626195f9471c546a944f56`](https://github.com/nifeos/measured_boot/commit/0cad67c1a097636919626195f9471c546a944f56),
from the template at crate-workflows `v35`, with its `check` and `proofs` runs passing on `main`;
[nifeos/nife#5141](https://github.com/nifeos/nife/pull/5141) pins that commit in `nife`, and
[partsfoundry/crate-workflows#430](https://github.com/partsfoundry/crate-workflows/pull/430) adds
the settings row that classifies the repository.

## In one paragraph

The measurement manifest and the boot verdict. The crate holds the trust-root rows that say which
program must hash to which digest, and the functions that check bytes against them. It holds the
manifest form the progenitor reads at boot, the verdict on what a loader found, and the two digest
words a loader writes for the kernel to read. It is `no_std`, has no `unsafe`, no proof harness and
two dependencies. At nife
`2d1137bc76` the library holds 722 lines in one source file and `src/loader_digests.md` another 36.
Its tests are 11 host tests and 4 doctests. The hasher and the digest text come from
`partsfoundry/sha256_digest`, re-exported here so a caller keeps one import and the two sides of a
comparison cannot drift.

## Identity

| item | value |
|---|---|
| crate | `measured_boot`, ratified 2026-08-01 (UTC), replacing `measure` |
| identity values | none. No `INTERFACE_ID`, `VERSION` or `MAGIC` |
| version | `0.1.0`; no tag |
| edition, `rust-version` | 2024, and the manifest takes `rust-version = "1.88"` from `sha256_digest` at the move |
| license | `MIT OR Apache-2.0`, with both texts copied from nife's root at the move |
| `publish` | `false`, with no tag and no publish |
| `repository` | `https://github.com/nifeos/measured_boot`, by the 2026-12-17 (UTC) ruling |
| dependencies | `partsfoundry/sha256_digest` at `95efbda68290138951840835a3cc15c2398d3d4b`; `partsfoundry/static_elf` at `f71cf3405824b9a0a0942b8b34ca79a1c5f6a432` |
| size | 3 tracked files and 758 lines: 722 in `src/lib.rs`, 36 in `src/loader_digests.md` |
| `unsafe` | none; the crate has no `unsafe` site and no lint policy of its own |
| harnesses | none; no falsification patch and no fuzz target |
| tests | 11 host tests and 4 doctests at nife `2d1137bc76` |

## What moves and what stays

All of `crates/measured_boot` moves: `src/lib.rs`, `src/loader_digests.md` and the manifest. The
public names in the first section of Public API below travel unchanged, and so does the
`loader_digests` module. The hash and the digest text stay in `partsfoundry/sha256_digest`, and the
new repository pins that crate by `rev` and re-exports the same ten names, so a nife caller keeps
building against one dependency. `sealed_pair` stays in nife. No copy of this crate stays in nife:
the move deletes `crates/measured_boot` and pins the new repository by `rev` on a landed commit.

## Who in nife depends on it

Fourteen packages reach the crate, through sixteen manifest rows: `components`, `jig`, `kernel`
(runtime and build), `uefi_loader` (runtime and build), `system_tests` (development) and `xtask`,
plus `crates/initial_ramdisk_writer`, `crates/installed_programs`, `crates/package_archive`,
`crates/package_index`, `crates/sealed_pair`, `crates/stick_maker`, `crates/system_initializer`
and `crates/system_manifest`. Each manifest names it by path today, and the move rewrites all
sixteen lines to `git` with `rev` at the landed commit and `version = "0.1.0"` beside it.

The tooling rows and shared lists that name the crate:

| location | what it holds |
|---|---|
| `Cargo.toml` | the workspace member `crates/measured_boot`, and `[profile.dev.package.measured_boot]` with `opt-level = 2` |
| `packages/contracts.package.toml` | a `measured_boot` entry |
| `helpers/trust_boundary_crates.tsv` | the row `measured_boot shared`, naming seven consumers |
| `helpers/template_report_baseline.txt` | the rows `measured_boot abbreviations 10` and `measured_boot prose_acronyms 3` |
| `lint/module-block-baseline.txt` | 11 `crates/measured_boot/src/lib.rs::` rows |
| `lint/prose-caps-baseline.tsv` | 2 rows for `crates/measured_boot/src/loader_digests.md` |
| `.cargo/mutants-baseline.txt` | the row `measured_boot 148 5 4 10` |
| `notes/project-metrics/mutation-triage.csv` | 3 `measured_boot` rows |
| `notes/project-metrics/mutation-survivor-classes.csv` | 3 `measured_boot` rows |
| `SECURITY.md`, `clippy.toml`, `crates/package_archive/src/lib.rs` | the path `crates/measured_boot` |

Twelve other files outside `design/`, `notes/` and `briefs/` name `crates/measured_boot` in prose
or in a comment. The packet lists all twelve, and the move reads each one. `crates/externalization-list.txt`
carries no `measured_boot` row, so the move leaves it alone.

## Commands and their results

| check | result |
|---|---|
| `cargo test -p measured_boot` | 11 host tests and 4 doctests pass |
| `script/crate-review-packet measured_boot` | 3 tracked files, 722 source lines, 0 `unsafe` sites, 0 harnesses and 0 patches; two dependencies, `sha256_digest` at `95efbda68290138951840835a3cc15c2398d3d4b` and `static_elf` at `f71cf3405824b9a0a0942b8b34ca79a1c5f6a432`; 14 dependent packages and 16 manifest rows |
| `script/crate-standalone --no-kani measured_boot` | exits 1 with 9 failures: inherited `license`, no `rust-version`, inherited workspace lints, no README, no `LICENSE-MIT`, no `LICENSE-APACHE`, 9 milestone citation lines, 2 section citation lines and 7 paths into the nife tree. The host and the three bare-metal targets build on stable |
| `python3 helpers/name_release.py --draft measured_boot` | 24 names: the crate name ratified 2026-08-01 (UTC), 12 names with a provisional block and 11 with no block |
| `script/crate-move --dry-run --no-build measured_boot` with v35 staged | stages crate-workflows v35 (`17ebcb54a2e5`) and reports 17 findings: no README; inherited `license` and `lints`; no `rust-version`; standalone 10 lines; prose caps 3 lines; passive voice 7 lines; acronyms 4 lines; ordinal names 2 lines; README badge row 9 lines; typos 105 lines; citations 9 milestone, 2 section, 7 tree path, 4 path outside the crate and 1 template-scaffold path; mentions nife 18 lines; the naming gates pass; the rewrite strips `Name:` blocks and writes `partsfoundry`; no fuzz target |
| `crates/externalization-list.txt` | no `measured_boot` row, so the move changes nothing there |

Not run, and so not claimed: Kani (the crate has no harness), the stranger test (it has no README
yet), a local mutation run, coverage, `cargo-semver-checks` (a first release has no baseline) and
the publish rehearsal. No check needs real hardware.

## Prior art

The crate never publishes, so no crates.io comparison applies. The design record is
[notes/trusted-init/measured-boot.md](../trusted-init/measured-boot.md), and this review does not
reopen it. The [`sha256_digest` package](sha256-digest.md) carries the hasher's own review, and its
hash and text form arrive here as a pinned dependency rather than as code. `static_elf` supplies
the ELF parser the verdict uses, and its own package holds that review. Nothing in this crate duplicates a crates.io crate: it holds the trust
root format, the manifest format and the loader word grammar that nife programs agree on.

## Public API

| group | items |
|---|---|
| trust root | `Measurement { name, digest }`; `expected(&[Measurement], &str) -> Option<Digest>`; `verify_digest(&[Measurement], &str, &Digest) -> Result<(), VerifyError>`; `verify(&[Measurement], &str, &[u8]) -> Result<(), VerifyError>` |
| error | `VerifyError::Unmeasured`, `VerifyError::Mismatch`; both types derive `Clone`, `Copy`, `Debug`, `PartialEq` and `Eq` |
| entries | `PROGRAM_MEASUREMENTS: &str`; `PROGENITOR: &str` |
| manifest | `BadLine<'a> { line, why }`; `manifest_entries(&str) -> impl Iterator<Item = Result<(&str, Digest), BadLine<'_>>>`; `expected_in_manifest(&str, &str) -> Option<Digest>`; `verify_in_manifest(&str, &str, &[u8]) -> Result<(), VerifyError>` |
| verdict | `Verdict<'a> { elf: Option<static_elf::Elf<'a>>, unvouched: bool }`, with `Default` as the absent answer; `verdict(&str, &str, Option<&'a [u8]>) -> Verdict<'a>` |
| `loader_digests` | `PROGENITOR_KEY: &str`; `BASE_KEY: &str`; `MAXIMUM_BYTES: usize`; `LoaderDigests { progenitor, base }`; `Word::{Progenitor, Base}` and `Word::key`; `Refusal::{Missing, Repeated, Malformed}`; `encode(&LoaderDigests, &mut [u8]) -> usize`; `parse(&str) -> Result<LoaderDigests, Refusal>` |
| re-exports from `sha256_digest` | `DIGEST_BYTES`, `DIGEST_TEXT_BYTES`, `Digest`, `DigestTextError`, `SHA256_LABEL`, `Sha256`, `digest_text`, `hex`, `parse_digest`, `sha256` |

### Types from other crates in public signatures

| public item | type named |
|---|---|
| `Measurement.digest`, `expected`, `expected_in_manifest`, `manifest_entries`, `verify_digest`, `LoaderDigests.progenitor`, `LoaderDigests.base` | `sha256_digest::Digest` |
| `BadLine.why`, `Refusal::Malformed` | `sha256_digest::DigestTextError` |
| `Verdict.elf` | `static_elf::Elf` |

No nife capability type and no nife error enum appears in a signature, and no item holds a lock or
runs in interrupt context.

### What a stranger may find surprising

- `PROGRAM_MEASUREMENTS` is a provisional constant without a `Name:` block; `PROGENITOR` carries
  one: a string two programs agree on sits outside `script/names`' four surfaces, as the doc
  comment says.
- Absent and refused are different answers. `Verdict` has two fields instead of being an `Option`
  because a program the archive never carried is a build fact and a program whose bytes were
  substituted is a security event.
- Bytes the table vouches for that do not parse as an ELF report `unvouched: false` with no image.
  That is a packaging defect, and calling it a refusal would put a security word on a build bug.
- The two loader keys stay wire literals. A change to either reaches a board's boot script, so
  the bytes stay and every other line names them through `PROGENITOR_KEY` and `BASE_KEY`.

## Proofs and falsification patches

There are none. The two Kani harnesses and their falsification patches moved to
`partsfoundry/sha256_digest` in nifeos/nife#5065, together with the code they proved. The 11 host
tests and 4 doctests cover the accept and refuse paths of both trust roots, the manifest parser, the
loader words and the verdict. No fuzz target exists and none is applicable: the crate has no
`unsafe`, its two parsers are small and text-shaped, and the strict digest parser it calls arrives
from `sha256_digest` with its own harnesses. The README states this, and finding P2-8 and P2-9 keep
it in the crate's own words.

## Names

The crate name is the one ratified name. Twelve names carry a provisional `Name:` block and 11
carry none. The 2026-12-17 (UTC) ruling keeps every provisional name provisional through the move
and keeps every block, so the move proposes no rename and the template's naming gates pass on the
code as it stands. `Refusal` does not meet the error naming convention of decision 329 and stays
provisional; the move makes no rename here. Its tuple variants also depart from rule 5's named
fields; BUGS records that and the name for the names round.

| name | kind | status |
|---|---|---|
| `measured_boot` | crate | ratified 2026-08-01 (UTC), replacing `measure` |
| `Measurement` | struct | no block |
| `VerifyError` | enum | no block |
| `expected` | function | no block |
| `verify_digest` | function | no block |
| `verify` | function | no block |
| `PROGRAM_MEASUREMENTS` | constant | no block; provisional, recorded in its doc paragraph |
| `PROGENITOR` | constant | provisional, block kept |
| `BadLine` | struct | provisional, block kept |
| `manifest_entries` | function | no block |
| `expected_in_manifest` | function | no block |
| `verify_in_manifest` | function | no block |
| `Verdict` | struct | no block |
| `verdict` | function | no block |
| `loader_digests` | module | provisional, block kept |
| `PROGENITOR_KEY` | constant | provisional, block kept |
| `BASE_KEY` | constant | provisional, block kept |
| `MAXIMUM_BYTES` | constant | provisional, block kept |
| `LoaderDigests` | struct | provisional, block kept |
| `Word` | enum | provisional, block kept |
| `key` | method | provisional, block kept |
| `Refusal` | enum | provisional, block kept |
| `encode` | function | provisional, block kept |
| `parse` | function | provisional, block kept |

The crate-root block reaches today for a nife milestone number, which the template's standalone
check refuses. The move writes `block 63` there, as `nifeos/file_system_fixture` does, and leaves
the status, date, decider and refused name untouched.

## License

`MIT OR Apache-2.0`. The move copies both texts from nife's root, and the crate adapts no
source.

## Finding status

- P0-1, the manifest and files do not stand alone: Done, at the move (`nifeos/measured_boot`).
- P0-2, no README and no crate-owned design words: Done, at the move.
- P0-3, shipped text cites nife and other nife programs: Done, at the move.
- P0-4, the template's prose gates fail at ceiling 0: Done, at the move.
- P0-5, the move tooling assumes partsfoundry and strips `Name:` blocks: Done, at the move.
- P0-6, the template settings carry no row for `nifeos/measured_boot`: Done, in
  `partsfoundry/crate-workflows#430`.
- P1-7, the error types lack the library error convention: Done, at the move; the three types now
  carry `Display` and `core::error::Error`, and nifeos/nife#5141 adds the kernel's wildcard arms.
- P2-8, no fuzz target exists and none is applicable: Done, recorded in the crate's README.
- P2-9, no Kani harness remains: Done, recorded in the crate's README and in this package.

## The items

A door is two-way unless it says one-way. Effort: XS is under an hour, S half a day, M a day or two.

### P0: blocks the move

1. **The manifest and the files do not stand alone.** Finding: `script/crate-standalone --no-kani`
   reports 9 failures, and a stranger who copies the crate out finds an inherited `license`, no
   `rust-version`, workspace lints and no README or license texts. Evidence: the standalone row of
   the table above; the packet's References back into nife table. Change: write a literal manifest
   with `rust-version = "1.88"`, description, repository, readme, keywords, categories, docs.rs
   targets and `publish = false`, and give the publish line a one-sentence comment that names no
   nife file. Write the lint tables literally, copy `LICENSE-MIT` and `LICENSE-APACHE`, and add
   `#![forbid(unsafe_code)]`. Door: two-way. Effort: S.
2. **The crate has no README and no crate-owned words for its design.** Finding: the packet's README
   row reads none, so the stranger test cannot pass, and the only design prose lives in nife's
   record. Evidence: the packet; `src/loader_digests.md`. Change: write `README.md` in the
   template's section order, with the four badges and compiling examples. State what the tests
   prove, the commands for the build and the three targets, `BUGS` and the minimum Rust version.
   Rewrite `src/loader_digests.md` into the crate's own words, and keep `docs/stranger-test.md` at
   `Last run: none`. Door: two-way. Effort: M.
3. **Shipped text cites nife and other nife programs.** Finding: 18 lines mention nife, 9 cite a
   milestone and 2 cite a decision section. Seven name a tree path, 4 a path outside the crate and
   1 a scaffold path. Four acronyms go unexpanded and 2 test locals carry an ordinal. Evidence: the
   crate-move row of the table above. Change: rewrite the docs, doctests, tests and module note
   with no nife path, milestone, decision, record citation, architect name or other nife program.
   Keep all 13 `Name:` blocks, with `block 63` in the root one. Mark the two key lines
   `// wire literal`, use `PROGENITOR_KEY` and `BASE_KEY` everywhere else, and expand every acronym
   at first use. Door: two-way. Effort: S.
4. **The template's prose gates fail at ceiling 0.** Finding: prose caps 3 lines, passive voice 7,
   acronyms 4, ordinal names 2, the README badge row 9 and typos 105. Evidence: the crate-move row.
   Change: write the prose and the README so each gate reports no finding, and add
   `extend-ignore-re = ["(?m)^.*// wire literal$"]` to `_typos.toml` with the comment the other
   crates carry. Do not weaken a gate or add an accepted word without a reason. Door: two-way.
   Effort: S.
5. **The move tooling assumes partsfoundry and strips `Name:` blocks.** Finding: v35
   `script/crate-move` writes the organization as partsfoundry in the manifest, the badges,
   `CODEOWNERS` and `deny.toml`, and removes every `Name:` block. Evidence: the dry run's staged
   tree at `<scratch>`. Change: after staging, set the repository and badges to
   `github.com/nifeos/measured_boot`, `CODEOWNERS` to `@nifeos/crate-maintainers`, `deny.toml` to
   `github = ["nifeos", "partsfoundry"]`, restore the 13 blocks, and keep the workflow callers at
   `partsfoundry/crate-workflows` v35. Door: two-way. Effort: S.
6. **The template settings lack a row for `nifeos/measured_boot`.** Finding: v35
   `script/apply-settings` refuses a repository its `kinds` table does not classify, and
   `nifeos/measured_boot` is new. Evidence: `settings/repository-settings.json` at v35; the
   settings refusal. Change: add `"nifeos/measured_boot": "unpublished-crate",` to that table
   through a draft pull request in `partsfoundry/crate-workflows`, between
   `nifeos/inter_process_communication` and `nifeos/memory_region_heap`. Door: two-way. Effort: XS.

### P1: before the move

7. **The error types lack the library error convention.** Finding: `VerifyError`,
   `loader_digests::Refusal` and `BadLine` implement no `Display` and no `core::error::Error`;
   neither enum is `#[non_exhaustive]`, and `BadLine` is an error struct with public fields and no
   attribute. Evidence: the packet's impl rows; `src/lib.rs`. Change: give all three `Display`
   (lower-case, no closing period) and `core::error::Error`, with each wrapped error left out of
   `Display` and returned from `source`: `BadLine::source` returns `why`, and `Refusal::Malformed`
   returns its `DigestTextError` (decision 329, rule 3). Mark all three `#[non_exhaustive]` and add
   `# Errors` sections and host tests for the messages and the source. Update the kernel's three
   matches in `kernel/src/trust.rs` with a wildcard arm each: the two `VerifyError` arms refuse and
   report like `Mismatch`, and the `Refusal` arm prints through `Display` and halts. `BadLine`'s
   fields are only read outside the crate (`crates/sealed_pair/src/lib.rs`, `kernel/build.rs`), so
   its attribute and traits break no caller. `Refusal` keeps its tuple shape and provisional name,
   departing from decision 329's rules 5 and 10; BUGS records both. Door: two-way. Effort: S.

### P2: later

8. **No fuzz target exists and none is applicable.** Finding: the crate has no fuzz target, and its
   parsers are two small text readers with a strict digest parser behind them. Evidence: the
   packet's harnesses section; the crate's dependency on `sha256_digest`. Change: record in the
   README that there is no fuzz target and why. Door: two-way. Effort: XS.
9. **No Kani harness remains.** Finding: nifeos/nife#5065 moved the two harnesses and their patches
   to `sha256_digest` with the code they proved. Evidence: the crate's absence of harnesses in the
   packet. Change: say in the README, and here, that the crate carries no proof harness, and that
   the move adds none. Door: two-way. Effort: XS.

## BUGS

- P1-7 keeps `Refusal`'s tuple shape and provisional name, departing from decision 329's rules 5
  and 10. The names round takes both.
- P1-7 marks two enums `#[non_exhaustive]`, a break the wildcard arms absorb. `cargo-semver-checks`
  has no earlier release, so the template's break label does not fire.

## Recommendation

Cleared and moved. The architect cleared this package on 2026-12-21 (UTC) and approved the
repository, and the crate stands at `nifeos/measured_boot@0cad67c1a097636919626195f9471c546a944f56`
with `publish = false`, no tag and no publish, every provisional name provisional and every `Name:`
block kept. Every finding is done: the new repository carries P0-1 to P0-5 and P1-7, the settings
row carries P0-6, and this package and the crate's README record P2-8 and P2-9. Nothing tags or
publishes.
