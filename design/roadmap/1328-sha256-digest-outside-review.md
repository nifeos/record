---
status: BUILT
raised: 2026-12-18
built: 2026-12-26
delivered_by: nifeos/nife#5065, partsfoundry/sha256_digest#2
promoted_from: sha256-digest-outside-review
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1328. `sha256_digest`: what an outside maintainer would fix before the split crate moves

A read-only outside review of the hash and digest-text half of `crates/measured_boot` at nife
`d008b806b8` raised this on 2026-12-18 (UTC). It changes nothing. It lists what the split lane
changes before the code leaves nife for `partsfoundry/sha256_digest`, under
[nifeos/nife#5031](https://github.com/nifeos/nife/issues/5031). The baseline that stays closed is
the ruling of 2026-12-17 (UTC). The split follows crates.io candidacy and the new crate is a
publishable candidate in partsfoundry. First publication is a separate release ruling, `Name:`
blocks stay, and `measured_boot` pins the new crate by `rev`. The architect ruled the crate name,
the public names and the clearance on 2026-12-18 (UTC), in Decisions below.

Reuse: crate-workflows `v34` (`cc7b36fa1475`), `script/crate-review-packet`,
`script/crate-standalone`, `script/crate-move --dry-run`, the crate's host tests, its two Kani
harnesses with their falsification patches, and the FIPS 180-4 and NIST CAVS vector tests. No new
tool.

## Goal

A stranger finds `sha256_digest` on crates.io or in the partsfoundry organization. A stranger tells
in one screen what the hash and digest text do, builds, tests and proves the crate from its README
alone, and meets no nife path, milestone, section or test string outside the kept `Name:` blocks.
The template checks pass at ceiling 0 in the new repository.

## What was checked, and how

The review read `crates/measured_boot` and the consumers that name the moved items at nife
`d008b806b8`. [The package](../../notes/crate-reviews/sha256-digest.md) holds the full account.

| check | result |
|---|---|
| `cargo test -p measured_boot` | 17 host tests and 7 doctests pass |
| `script/crate-standalone --no-kani measured_boot` | 10 failures, all of them move work: inherited manifest keys, no `rust-version`, no README, no license files and citations of this tree. The host and three bare-metal targets build |
| `script/crate-move --dry-run --no-build --into <scratch> measured_boot` | stages at crate-workflows `v34`; the naming gates refuse `DIGEST_LEN`, `Sha256::len` and `DIGEST_TEXT_LEN`; six prose acronyms need expansion |
| `script/crate-review-packet measured_boot` | 1,184 source lines in one file, no `unsafe`, 2 harnesses paired with 2 patches, one dependency that stays, 14 dependent packages |
| `python3 helpers/name_release.py --draft measured_boot` | 36 rows; five moved names carry provisional blocks and five moved names carry none |
| crates.io API | `sha256` and `sha256sum` exist; `sha256_digest` and the other candidates below return 404 |

The review did not run Kani, the falsification replays, mutation, the stranger test or the template
workflows.

## Prior art

The closest crates on crates.io are RustCrypto's `sha2` 0.11.3 (1.46 billion downloads, hardware
dispatch across targets) and the older `sha256` 1.6.0, which holds the name this crate cannot take.
Neither offers the paired `sha256:<hex>` formatter and parser or the two Kani proofs. OpenBSD's
`lib/libc/hash/sha256.c` (ISC) is the strongest BSD model for a standalone SHA-256: one file,
streaming `Init`, `Update` and `Final`, and hardware block dispatch on aarch64 and amd64. NetBSD's
`common/lib/libc/hash/sha2/sha2.c` (BSD-3-Clause) builds the SHA-2 family for libc, kernel and
standalone with the same streaming interface. FreeBSD documents the same interface in
`lib/libmd/sha256.3` (2022) and carries no in-tree SHA-256 implementation in current `lib/libmd`.
Linux's `lib/crypto/sha256.c` (GPL-2.0-or-later) serves as a cross-check only.

## Finding status

- P0-1, the crate name: Done, nifeos/nife#5065.
- P0-2, the public names and the template naming gates: Done, nifeos/nife#5065.
- P0-3, the manifest and repository files do not stand alone: Done, [nifeos/nife#5065](https://github.com/nifeos/nife/pull/5065).
- P0-4, shipped text cites nife and the old crate name: Done, [nifeos/nife#5065](https://github.com/nifeos/nife/pull/5065).
- P0-5, proofs and tests are not yet in the crate: Done, [nifeos/nife#5065](https://github.com/nifeos/nife/pull/5065).
- P1-6, `DigestTextError` lacks `Display`, `core::error::Error` and `#[non_exhaustive]`: Done, [nifeos/nife#5065](https://github.com/nifeos/nife/pull/5065).
- P1-7, scope and performance are undocumented: Done, [nifeos/nife#5065](https://github.com/nifeos/nife/pull/5065).
- P1-8, nife's dev profile and verification tables name `measured_boot` only: Done, [nifeos/nife#5065](https://github.com/nifeos/nife/pull/5065).
- P2-9, no fuzz target is recorded as not applicable: Done, [nifeos/nife#5065](https://github.com/nifeos/nife/pull/5065).
- P2-10, mutation results for the new crate: Done, [partsfoundry/sha256_digest#2](https://github.com/partsfoundry/sha256_digest/pull/2).

## The items

Each item gives its finding, the evidence, the change, the door and the effort.

### P0-1, the crate name

Finding. The crate needs a crates.io name that is not taken; `sha256` belongs to an existing crate.

Evidence. crates.io returned data for `sha256` 1.6.0 and `sha256sum`; it returned 404 for
`sha256_digest`, `sha256_hash`, `sha256_text`, `digest_text` and `sha256_hex` on 2026-12-18 (UTC).

Change. Ratify `sha256_digest`, the two-word name that carries the algorithm and the value the crate
produces. The package's Crate name table gives the refused candidates and why each loses.

Door. One-way after the first publish. Effort. XS.

### P0-2, the public names and the template naming gates

Finding. The public names are not ratified, and the template refuses three names in the moved code.

Evidence. `python3 helpers/name_release.py --draft measured_boot` shows five moved names with
provisional blocks and five without. `register_names.py` on the staged tree refuses `DIGEST_LEN`,
`Sha256::len` and `DIGEST_TEXT_LEN` for missing their unit `_BYTES`.

Change. Ratify the public names as the package's Names table gives them. Rename `DIGEST_LEN` to
`DIGEST_BYTES`, `DIGEST_TEXT_LEN` to `DIGEST_TEXT_BYTES` and the private field `Sha256::len` to
`length_bytes`, with every caller updated. Keep the `Name:` blocks the issue preserves. The other
option keeps the two length names with exemptions in the new repository.

Door. One-way for the public names; the private field is two-way. Effort. S.

### P0-3, the manifest and repository files do not stand alone

Finding. The manifest and files cannot make a repository of their own.

Evidence. `script/crate-standalone --no-kani measured_boot` reports 10 failures. The manifest
inherits `license` and `lints`, has no `rust-version` or publishing metadata, and the crate has no
README, `LICENSE-MIT` or `LICENSE-APACHE`. The crate carries no `#![forbid(unsafe_code)]`.

Change. Create the repository from crate-workflows `v34`. Write the manifest keys as literals and
add `rust-version = "1.88"`, description, repository, readme, keywords, categories and docs.rs
targets. Copy both license texts and add `#![forbid(unsafe_code)]`. Write a README with the
template's sections, real examples, the proof names, the limitations and the license. Write a short
design note for the digest text format. Publication stays false.

Door. Two-way. Effort. S.

### P0-4, shipped text cites nife and the old crate name

Finding. The moved prose points a stranger at nife and calls the crate `measured_boot`.

Evidence. `script/crate-standalone --no-kani` lists 11 milestone, 10 section, 8 tree-path and 1
architect's-name lines in `measured_boot`; the dry run lists 17 mentions of nife. The doctests use
`measured_boot::`. `prose_acronyms.py` asks for expansion of FIPS, NIST and CAVS in the moved code.

Change. Rewrite the root doc, item docs, doctests and tests in the new crate's words, with the new
crate name, no nife path, milestone, section or record citation, and the acronyms expanded at first
use. Keep the `Name:` blocks. The digest label's reason and the refusal of bare hex belong in the
crate's own docs.

Door. Two-way. Effort. S.

### P0-5, proofs and tests are not yet in the crate

Finding. The two harnesses, their falsification patches and the hash tests still belong to
`measured_boot`.

Evidence. `crates/measured_boot/src/lib.rs` holds the two harnesses under `verification`, the FIPS
180-4 and NIST CAVS vector test, the streaming and bit-flip tests, the digest-text tests and three
doctests. Both patches target `src/lib.rs` of `measured_boot` and name its module path.

Change. Move the two harnesses and the tests to the new crate. Regenerate both falsification patches
over the new source for `-p1`, with the harness records naming the new crate, and prove in the new
repository's CI that each harness verifies and each patch turns its harness red. Keep the
`#[kani::unwind(72)]` and `#[kani::unwind(73)]` bounds and the claimed properties.

Door. Two-way. Effort. S.

### P1-6, `DigestTextError` lacks the library error convention

Finding. The public error type carries no message and no standard error trait.

Evidence. `DigestTextError` derives `Clone`, `Copy`, `Debug`, `PartialEq` and `Eq` and implements
no `Display`, no `core::error::Error` and no `#[non_exhaustive]`. `parse_digest` has no `# Errors`
section. Decision 329 requires all three for every library crate, and the convention is cheaper
before the first publish than after it.

Change. Implement `Display` with lower-case messages and no closing period for each variant,
implement `core::error::Error`, mark the enum `#[non_exhaustive]`, and list the variants under
`parse_digest`'s `# Errors` section.

Door. Two-way now; `non_exhaustive` becomes a one-way door at publish. Effort. S.

### P1-7, scope and performance are undocumented

Finding. A stranger cannot tell from the crate what it costs or how it differs from `sha2`.

Evidence. The moved docs say the implementation is about a hundred lines with no dependency and no
`unsafe`, and the review finds no hardware acceleration and no benchmark. `sha2` 0.11.3 offers
hardware dispatch and a wider family.

Change. State in the README that the crate is a portable scalar SHA-256 for a small trusted base,
that it has no hardware acceleration, and that a caller who needs throughput should weigh `sha2`.
Record the measured performance, or state plainly that no benchmark exists.

Door. Two-way. Effort. XS.

### P1-8, nife's dev profile and verification tables name `measured_boot` only

Finding. The hash code leaves `measured_boot`, but nife's optimized debug build and its proof rows
still point at the old package.

Evidence. `Cargo.toml` holds `[profile.dev.package.measured_boot] opt-level = 2` for the hash.
`script/verify` holds the `measured_boot 52` row for the two harnesses. In nife,
`helpers/kani-peaks.tsv` and `notes/project-metrics/falsification-times.tsv` hold rows for the same
harnesses.

Change. Add `[profile.dev.package.sha256_digest] opt-level = 2` in nife. Repoint or remove the
verification rows that belong to the moved harnesses there, and update the lockfiles, the
`script/verify` table and `.github/workflows/kani-reach.yml` in the same pull request as the move.
Remove or re-key the harness rows in those two nife files when the move lands.

Door. Two-way. Effort. S.

### P2-9, no fuzz target exists, and none is applicable

Finding. `measured_boot` has no fuzz target for the moved code.

Evidence. The dry run reports no fuzz target for the crate. The crate has no `unsafe`, the only
parser has the two Kani harnesses, and `parse_hex` checks the length before it indexes.

Change. Record in the README that no fuzz target exists and why, so a later reader does not read
the gap as an omission.

Door. Two-way. Effort. XS.

### P2-10, mutation results for the new crate

Finding. The mutation census row for `measured_boot` covers the whole old crate, not the split
crate.

Evidence. `.cargo/mutants-baseline.txt` records `measured_boot 148 5 4 10` from the 2026-10-19
census. The new repository starts with no weekly history.

Change. Let the new repository's first weekly mutation run set its own survivors, and write each
exemption with its reason in `.github/mutants-exempts`.

Door. Two-way. Effort. S.

## Decisions

The architect cleared [the package](../../notes/crate-reviews/sha256-digest.md) on 2026-12-18 (UTC)
on [nifeos/nife#5065](https://github.com/nifeos/nife/pull/5065). The ruling names the crate
`partsfoundry/sha256_digest` and clears it with `publish = false`, no tag and no publish. The first
crates.io publication is a separate release ruling.

### The public names

Ruled 2026-12-18 (UTC), option A: `DIGEST_BYTES` and `DIGEST_TEXT_BYTES` replace `DIGEST_LEN` and
`DIGEST_TEXT_LEN`, and the private field `Sha256::len` becomes `length_bytes`. The five names with
`Name:` blocks stay and keep their blocks: `SHA256_LABEL`, `digest_text`, `parse_digest`,
`DigestTextError` and `DIGEST_TEXT_BYTES` under its ruled spelling. The ruling ratifies `Digest`,
`Sha256` with `new`, `update` and `finalize`, `sha256` and `hex` as built, and adds `Display`,
`core::error::Error` and `#[non_exhaustive]` to `DigestTextError`. The crate and every caller carry
the names. The ruling refuses option B, which keeps the two length names with exemptions.

Door. One-way for the public names at the first publish; the private field is two-way.

### The crate and the merge

The crate stands at
[`partsfoundry/sha256_digest@95efbda68290138951840835a3cc15c2398d3d4b`](https://github.com/partsfoundry/sha256_digest/commit/95efbda68290138951840835a3cc15c2398d3d4b),
its merged fix commit, where its `check`, `proofs` and `mutation` runs pass as `publish = false`,
with no tag and no publication. [nifeos/nife#5065](https://github.com/nifeos/nife/pull/5065) merged
at `2444d7f27cea702ff38e2aff89e6c136804286da` on 2026-12-19 (UTC) and pins that commit in
`crates/measured_boot` by `rev`.

## Done when

Every finding reads Done, At the move, At the release or Will not fix. The crate name and public
names are ratified. The architect clears the review package. The new repository's `check` and
`proofs` runs pass at the commit nife pins. Nife's `script/lint`, the crate's tests and the
falsification replays pass.

## BUGS

- The review ran no Kani, no falsification replay, no stranger test, no mutation run and no
  template workflow.
- The previous performance and prior-art measurements for the whole `measured_boot` crate come from
  the record's trusted-init notes; this review read the current crates.io metadata and the BSD and
  Linux sources above, and made no benchmark.

## Follow-on

- **Done.** The merge of [nifeos/nife#5065](https://github.com/nifeos/nife/pull/5065) landed at `2444d7f27cea702ff38e2aff89e6c136804286da` on 2026-12-19 (UTC), and [partsfoundry/sha256_digest#2](https://github.com/partsfoundry/sha256_digest/pull/2) fixed the mutation gate and exemptions; the Finding status records each moved finding as Done.

## Release review

The release review under milestone 1129 (the combine review: each crate's interface against the
best in its space) is [1339](1339-sha256-digest-release-review.md). It records open P0 and P1
findings, one unruled one-way door and the verdict that the crate stays standalone.

## First publish

- [The first-publish appendix](1328-sha256-digest-outside-review/first-publish.md) records the crate's four conditions and next step.

## Index row

The cleared outside review and findings for the hash and digest-text half of `measured_boot`, moved
to `partsfoundry/sha256_digest@95efbda68290138951840835a3cc15c2398d3d4b` with `publish = false`, no
tag and no publish, and pinned in nifeos/nife#5065.
