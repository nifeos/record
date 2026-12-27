# Review package: `sha256_digest`

*Name: provisional, minted by lane lane/5031-sha256-digest-split. The `sha256_digest` package of
[crate-reviews.md](../crate-reviews.md), in its own file because the packages together outgrow the
page.*

The architect's ruling of 2026-12-18 (UTC) cleared this package and ruled the names with it (option
A, below). The clearance approved `partsfoundry/sha256_digest` for the crate's creation and move from
`measured_boot`, with `publish = false`, no tag and no publish. The rulings of 2026-12-17 (UTC) in
[nifeos/nife#5031](https://github.com/nifeos/nife/issues/5031) divided `measured_boot` along the
crates.io candidacy line. The generic hashing and digest-text half became the new crate. The
measurement manifest and boot-verdict format stay in `nifeos/measured_boot` under
[nifeos/nife#5032](https://github.com/nifeos/nife/issues/5032). The outside review is
[the milestone](../../design/roadmap/1328-sha256-digest-outside-review.md). The crate stands at
`partsfoundry/sha256_digest@95efbda68290138951840835a3cc15c2398d3d4b`, its merged fix commit, and
[nifeos/nife#5065](https://github.com/nifeos/nife/pull/5065) merged at `2444d7f2` on 2026-12-19
(UTC) and pins it in `crates/measured_boot`. Measurements below are the review's, at nife
`d008b806b8`.

## In one paragraph

A dependency-free SHA-256 implementation and the digest text form `sha256:<64 hex>`. The hasher is
streaming, because the kernel hashes a mapped region it must not copy, and it holds its state in
fixed arrays with no allocation and no `unsafe`. The text form is one formatter and one strict
parser, so a manifest line, a catalog line and a recipe cannot drift apart. The parser refuses bare
hex and an unknown label by name, and accepts either case of hex. Two Kani harnesses prove the round
trip for every digest and the parser's strictness and totality up to one byte past the text form,
each with a falsification patch. The tests pin the hash against the FIPS 180-4 and NIST CAVS
vectors. This is the hash and digest-text half of `crates/measured_boot`; the measurement manifest,
the boot verdict and `loader_digests` stay in `measured_boot`.

## Identity

| item | value |
|---|---|
| crate | `sha256_digest`, ratified 2026-12-18 (UTC) for `partsfoundry/sha256_digest`; crates.io returned 404 on 2026-12-18 (UTC) |
| identity values | none: the FIPS 180-4 standard owns the hash bytes, and the text label is `SHA256_LABEL` |
| version | `0.1.0`; no tag |
| edition, `rust-version` | 2024, 1.88 |
| license | `MIT OR Apache-2.0`, with both texts at the crate root |
| `publish` | `false`, cleared 2026-12-18 (UTC) with no tag and no publish; the first publication waits for a separate release ruling |
| dependencies | none |
| size | about 292 shipping lines, about 122 lines of host tests and 39 lines of Kani harnesses, from the 1,184-line `crates/measured_boot/src/lib.rs` |
| unsafe | none |

## What moves and what stays

The new crate receives `DIGEST_BYTES`, `Digest`, `Sha256` with `new`,
`update` and `finalize`, `sha256`, `hex`, `SHA256_LABEL`, `DIGEST_TEXT_BYTES`,
`digest_text`, `parse_digest`, `DigestTextError` and the private
`parse_digest_bytes` and `parse_hex`. The two Kani harnesses, their falsification patches, the FIPS
vector tests, the streaming and bit-flip tests, the digest-text tests and the three doctests move
beside them.

`measured_boot` keeps `Measurement`, `VerifyError`, `expected`, `verify_digest`, `verify`,
`PROGRAM_MEASUREMENTS`, `PROGENITOR`, `BadLine`, `manifest_entries`, `expected_in_manifest`,
`verify_in_manifest`, `Verdict`, `verdict`, `loader_digests` and `src/loader_digests.md`. Its
manifest gains a `git` dependency on the new crate pinned by `rev`, imports the moved items, and
re-exports them so existing call sites keep building.

## Who in nife depends on it

Fourteen packages reach `measured_boot`, sixteen manifest rows in all: `components`, `jig`,
`kernel` (runtime and build), `uefi_loader` (runtime and build), `system_tests` (development) and
`xtask`, plus the crates `initial_ramdisk_writer`, `installed_programs`, `package_archive`,
`package_index`, `sealed_pair`, `stick_maker`, `system_initializer` and `system_manifest`. Each
reaches `measured_boot` by a `git` dependency on `nifeos/measured_boot`, and that crate pins
`sha256_digest` by `rev`. Every consumer that names a moved item builds against the re-export from
the pinned crate.

Tooling and records in nife that named the moved code or `measured_boot` at the review:

| location | what it held |
|---|---|
| `Cargo.toml` | `[profile.dev.package.measured_boot]` compiles the hash optimized even in debug builds |
| `script/verify` | the row `measured_boot 52` for the two digest-text harnesses |
| `helpers/trust_boundary_crates.tsv` | the row `measured_boot shared ...` |
| `packages/contracts.package.toml` | lists `measured_boot` |
| `helpers/kani-peaks.tsv` | measured_boot's 0.68.0 row at 1,853 MiB |
| `notes/project-metrics/falsification-times.tsv` | 22.9 s and 56.6 s for the two harnesses |
| `helpers/template_report_baseline.txt` | the measured_boot rows for abbreviations, prose acronyms, README acronyms and register names |
| `.cargo/mutants-baseline.txt` | the 2026-10-19 census row `measured_boot 148 5 4 10` |

## What was run

Commands ran in the lane worktree at nife `d008b806b8` on 2026-12-18 (UTC).

| check | result |
|---|---|
| `cargo test -p measured_boot` | 17 host tests and 7 doctests pass |
| `script/crate-review-packet measured_boot` | 5 tracked files, 1,184 source lines in one file, no `unsafe`, 2 harnesses paired with 2 patches, one dependency (`static_elf`, which stays in `measured_boot`), 14 dependent packages and 14 files outside `design/`, `notes/` and `briefs/` that name `crates/measured_boot` |
| `script/crate-standalone --no-kani measured_boot` | 10 failures: inherited `license` and `lints`, no `rust-version`, no README, no `LICENSE-MIT`, no `LICENSE-APACHE`, 11 milestone citation lines, 10 section citation lines, 8 paths into the nife tree and 1 architect's-name line. The build passes for the host and the three bare-metal targets on stable |
| `script/crate-move --dry-run --no-build --into <scratch> measured_boot` | stages at crate-workflows `v34` (`cc7b36fa1475`); the naming gates refuse `DIGEST_LEN`, the private `Sha256::len` and `DIGEST_TEXT_LEN` under `register_names`, and six prose acronyms need expansion. It ran on the whole crate because the split crate has no repository yet |
| `python3 helpers/name_release.py --draft measured_boot` | lists 36 rows; the moved names and their status are in Names below |
| crates.io API on 2026-12-18 (UTC) | `sha256` and `sha256sum` exist; `sha256_digest`, `sha256_hash`, `sha256_text`, `digest_text` and `sha256_hex` return 404 |

Not run, and so not claimed: Kani, the falsification replays, mutation, the stranger test, the
template workflows, `cargo-semver-checks` (a first release has no baseline) and `cargo package`.
The new repository's CI runs the proofs and the template checks.

## Public API

This section and the proofs section below show the crate as the 2026-12-18 (UTC) ruling cleared it. [1339](../../design/roadmap/1339-sha256-digest-release-review.md) records the changes of 2026-12-27 (UTC).

| kind | items |
|---|---|
| lengths | `DIGEST_BYTES` 32, `DIGEST_TEXT_BYTES` 71, `SHA256_LABEL` `"sha256"` |
| digest | `Digest = [u8; DIGEST_BYTES]` |
| hasher | `Sha256::{new, update, finalize}`, `sha256(&[u8]) -> Digest`; `Sha256` derives `Clone` and `Default` |
| text form | `hex(&Digest) -> [u8; 64]`, `digest_text(&Digest) -> [u8; DIGEST_TEXT_BYTES]`, `parse_digest(&str) -> Result<Digest, DigestTextError>` |
| error | `DigestTextError::{Missing, Unlabeled, UnknownLabel, NotHex}`, deriving `Clone`, `Copy`, `Debug`, `PartialEq` and `Eq` |

No nife type, capability or handoff appears in a public signature, and no foreign type appears at
all. `Sha256` keeps its fields private, and `parse_digest_bytes` and `parse_hex` stay private.

What a stranger may find surprising:

- `Digest` is a plain 32-byte array, with no algorithm in the type. The text form carries the
  algorithm label, as ruled on 2026-10-07 (UTC).
- The parser accepts uppercase hex and refuses bare hex and any label except `sha256:`.
- `hex` produces the 64-character bare form for a human to compare with `sha256sum`; it is not the
  form the parser accepts.
- The crate has no hardware acceleration. It is a scalar implementation chosen for a small trusted
  computing base.

## Proofs and falsification patches

Two Kani harnesses, each with one falsification patch in `falsifications/`.

| harness | patch | what it proves |
|---|---|---|
| `every_digest_reads_back_as_itself` | `falsifications/verification.every_digest_reads_back_as_itself.patch` | `parse_digest_bytes(&digest_text(digest)) == Ok(digest)` for every digest, with `#[kani::unwind(72)]` |
| `only_a_labeled_sha256_parses` | `falsifications/verification.only_a_labeled_sha256_parses.patch` | any byte string up to `DIGEST_TEXT_BYTES + 1` bytes that parses is exactly `sha256:` plus 64 hex characters, with `#[kani::unwind(73)]` |

The harness and patch pairing is one to one. The falsification times recorded at the review were
22.9 s and 56.6 s. The tests pin the hash to the published FIPS 180-4 and NIST CAVS vectors, check
streaming against one-shot for eight chunk sizes, and check a single flipped bit.

No fuzz target exists in the crate and this review finds none is applicable. The crate has no
`unsafe`, its only parser has the two harnesses above, and `parse_hex` refuses any length other
than 64 first. The README says this.

## Names

The issue keeps each `Name:` block when the code moves, which overrides the runbook's removal. Five
moved names carry blocks: `SHA256_LABEL`, `DIGEST_TEXT_BYTES`, `digest_text`, `parse_digest` and
`DigestTextError`. The others carry no block: `Digest`, `Sha256`, `sha256`, `hex`, `DIGEST_BYTES`,
and the methods `new`, `update` and `finalize`.

The template's naming gates at ceiling 0 refuse three names in the moved code: `DIGEST_LEN` and
`DIGEST_TEXT_LEN` fail the unit rule, which ends a length in `_BYTES`; the private field
`Sha256::len` fails the same rule. The architect ruled option A on 2026-12-18 (UTC): the crate
carries `DIGEST_BYTES`, `DIGEST_TEXT_BYTES` and the private `length_bytes`, with every caller
updated. An exemption in the new repository's `.github/register-name-exemptions` would keep the old
spellings and leave a rule exception a stranger meets; the ruling takes no exemption.

| item | kind | status |
|---|---|---|
| crate `sha256_digest` | crate | ratified 2026-12-18 (UTC) for `partsfoundry/sha256_digest`, `publish = false`, no tag, no publish; crates.io held no crate of this name |
| `Digest` | struct | ratified |
| `DIGEST_BYTES` | constant | ratified, replacing `DIGEST_LEN` |
| `Sha256` | struct | ratified, the standard algorithm name |
| `Sha256::{new, update, finalize}` | methods | ratified, std's spelling |
| `sha256` | function | ratified |
| `hex` | function | ratified |
| `SHA256_LABEL` | constant | ratified as built, block kept |
| `DIGEST_TEXT_BYTES` | constant | ratified, replacing `DIGEST_TEXT_LEN`, block kept |
| `digest_text` | function | ratified as built, block kept |
| `parse_digest` | function | ratified as built, block kept |
| `DigestTextError` | enum | ratified with the five variants, `Display`, `core::error::Error` and `#[non_exhaustive]`; block kept |
| `DigestTextError::WrongLength` | variant | ratified 2026-12-27 (UTC), split out of `NotHex` by [1339](../../design/roadmap/1339-sha256-digest-release-review.md) under decision 0329 rule 5 |
| `parse_digest_bytes` | function | ratified 2026-12-27 (UTC), the public byte parser P2-1 adds after 0.1.0 |
| `Sha256::length_bytes` | private field | ratified rename from `len` |

`Sha256`, `sha256` and `SHA256_LABEL` appear in the template's report-only abbreviations list under
the component `sha`. SHA-256 is the standard algorithm name, so the crate keeps it.

### Crate name

`sha256_digest` is the ratified name. It is two words, names the algorithm, and names the value the
crate produces; `Digest` is its central type. It is available on crates.io, and no crate holds the
name.

| name | crates.io | why not |
|---|---|---|
| `sha256` | taken by `sha256` 1.6.0 | the issue names it as taken |
| `sha2` | taken by RustCrypto's `sha2` 0.11.3 | a different, wider family crate |
| `sha256sum` | taken | names a command |
| `sha_256` | taken | the spelling is nonstandard |
| `sha256_hash` | available | hash and digest name the same thing here, and the public type is `Digest` |
| `sha256_text` | available | names only the text form and leaves the hasher unnamed |
| `digest_text` | available | names only the half of the crate that prints a digest |

## Prior art

The crates.io space holds RustCrypto's `sha2` 0.11.3 with 1.46 billion downloads and hardware
dispatch for SHA-NI, ARM SHA-2 and other targets. The `sha256` crate is an older hashing interface.
Neither offers the paired `sha256:<hex>` formatter and strict parser, nor the Kani proofs over the
round trip and parser. A stranger choosing a fast SHA-256 should take `sha2`; this crate earns its
place on the labeled text codec, the small dependency-free scalar hasher and the proofs.

The strongest BSD model for a standalone SHA-256 is OpenBSD's `lib/libc/hash/sha256.c` (ISC,
2026-08-31). It holds SHA-256 in one file behind a `SHA2_CTX` with streaming `Init`, `Update` and
`Final`, and dispatches the block function to hardware on aarch64 and amd64. NetBSD's
`common/lib/libc/hash/sha2/sha2.c` (BSD-3-Clause) keeps the SHA-2 family in one file that builds for
libc, the kernel and standalone code, and exposes the same streaming trio. FreeBSD's `lib/libmd`
documents the same `SHA256_{Init, Update, Final, End, Data}` interface in its 2022 `sha256.3`; its
current `main` keeps no in-tree SHA-256 implementation in `lib/libmd`. Linux's
`lib/crypto/sha256.c` (GPL-2.0-or-later) is a cross-check only; its context is a block-state struct
with an explicit byte count. The Rust API here follows the same streaming shape with `new`, `update`
and `finalize`, and adds the digest text pair.

## The split

| item | status |
|---|---|
| Create `partsfoundry/sha256_digest` from crate-workflows v34 after the architect clears this package and rules the names. | done: the crate repository exists |
| Write the manifest with literal `license`, `rust-version = "1.88"`, lint tables, description, repository, readme, keywords, categories and docs.rs targets; copy `LICENSE-MIT` and `LICENSE-APACHE`. | done: the manifest keys are literals, with `rust-version = "1.88"` and `publish = false` |
| Write the README in the template's sections and a crate design note for the digest text format; expand FIPS, NIST and CAVS at first use; rewrite every doc comment and doctest that points at nife or `measured_boot`. | done: the README, `docs/digest-text.md` and the rewritten docs are in the crate |
| Move the listed items, tests and two harnesses; regenerate the two falsification patches for `-p1` against the new source; keep the `Name:` blocks. Add `#![forbid(unsafe_code)]` and the error convention of item P1-6. | done: the items, tests, two harnesses and two regenerated patches are in the crate, and the blocks stay |
| Run the new repository's `check` and `proofs` runs and wait for them to pass at the pinned commit. | done: the crate's `check`, `proofs` and `mutation` runs pass at `95efbda68290138951840835a3cc15c2398d3d4b` |
| In nife: pin the new crate by `rev` in `crates/measured_boot/Cargo.toml`, re-export the moved names, update callers for the renamed lengths, update `[profile.dev.package.sha256_digest]`, `script/verify`, `.github/workflows/kani-reach.yml` and the lockfile. | done: `crates/measured_boot/Cargo.toml` pins `sha256_digest` by `rev` at `95efbda68290138951840835a3cc15c2398d3d4b`, and `nifeos/nife#5065` merged at `2444d7f27cea702ff38e2aff89e6c136804286da` |
| In nife: remove the `measured_boot` row from `helpers/kani-peaks.tsv` and delete or re-key its two `notes/project-metrics/falsification-times.tsv` rows; in record, update the new crate's row in `notes/crate-reviews.md` and this package after the move. | done: the rows are gone from nife's tables, and the record row and this package say what landed |

## Recommendation

The architect cleared this package on 2026-12-18 (UTC), with the names ruling A applied: crate
`sha256_digest` in `partsfoundry`, `DIGEST_BYTES` and `DIGEST_TEXT_BYTES` replacing the two length
names, and every caller updated. The crate moved on 2026-12-19 (UTC) to
[`partsfoundry/sha256_digest`](https://github.com/partsfoundry/sha256_digest) at
`95efbda68290138951840835a3cc15c2398d3d4b`, with `publish = false`, no tag and no publish.
[nifeos/nife#5065](https://github.com/nifeos/nife/pull/5065) pinned that commit in
`crates/measured_boot` by `rev`, and the crate that remains, `nifeos/measured_boot`, pins it for
`nife`. The first crates.io publication remains a separate release ruling.
