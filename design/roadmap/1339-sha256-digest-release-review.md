---
status: BUILT
raised: 2026-12-27
built: 2026-12-27
delivered_by: partsfoundry/sha256_digest#39
milestone_dependencies: 1129, 1328
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1339. `sha256_digest`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/sha256_digest` at commit
`bde4a89efeea643bfad8c3d51f5bb2500867a49a`, version `0.1.0-pre.1`, under milestone 1129 (the
combine review: each crate's interface against the best in its space), whose
[block](1129-crate-interfaces-best-in-class.md) sets its form. The baseline is milestone 1328
(`sha256_digest`: what an outside maintainer would fix before the split crate moves),
[its block](1328-sha256-digest-outside-review.md), and the cleared package
[`notes/crate-reviews/sha256-digest.md`](../../notes/crate-reviews/sha256-digest.md). The package,
the split, the 2026-12-18 (UTC) name ruling and the two Kani harnesses stay closed. The review
reopens no ratified name and proposes one new variant name.

Reuse: the prior-art table below, the outside review's reading of the OpenBSD, NetBSD and Linux
SHA-256 code, and a scratch benchmark against `sha2` 0.11.3.

## The combine question

The verdict of the combine question is that the crate stays standalone. No comparator offers its
combination of no dependencies, no allocation, no `unsafe`, the paired `sha256:<hex>` text codec
with a strict parser, and two Kani proofs with falsification patches. `bitcoin_hashes` 1.2.0 is a
`no_std` hash library whose SHA-256 digest is its own type. `sha2` 0.11.3 leads on
throughput where hardware instructions exist and on the breadth of the SHA-2 family. `ring`
0.17.14 is a general cryptography library with assembly and C backends. `hmac-sha256` 1.1.17 is
a dependency-free `no_std` SHA-256 with HMAC and HKDF and no text form. `sha256` 1.6.0 is a
`std`-only wrapper that returns a hex `String`, and `digest` 0.11.3 defines traits without an
implementation. None replaces this crate or offers its paired formatter and parser. [The prior art](#prior-art)
gives each difference.

## Finding status

- P0-1, `Digest` is a bare array alias: Done, [partsfoundry/sha256_digest#39](https://github.com/partsfoundry/sha256_digest/pull/39).
- P0-2, `DigestTextError::NotHex` folds two causes: Done, [partsfoundry/sha256_digest#39](https://github.com/partsfoundry/sha256_digest/pull/39).
- P1-1, `Sha256` lacks `Debug` and `DigestTextError` lacks `Hash`: Done, [partsfoundry/sha256_digest#39](https://github.com/partsfoundry/sha256_digest/pull/39).
- P1-2, the crate page and public items lack examples: Done, [partsfoundry/sha256_digest#39](https://github.com/partsfoundry/sha256_digest/pull/39).
- P1-3, the package ships repository files: Done, [partsfoundry/sha256_digest#39](https://github.com/partsfoundry/sha256_digest/pull/39).
- P2-1, no public byte parser: Will not fix for 0.1.0, ruled provisionally 2026-12-27 (UTC): it follows
  0.1.0 as a two-way addition.
- P2-2, `Sha256` has no state export or restore: Will not fix for 0.1.0, ruled provisionally 2026-12-27
  (UTC): it follows 0.1.0 as a two-way addition.
- P2-3, the compression and streaming paths have no proof or fuzz target: Will not fix for 0.1.0,
  ruled provisionally 2026-12-27 (UTC): it follows 0.1.0 as a two-way test.

## Open decisions

None. The ruling of 2026-12-27 (UTC) on D1 takes option A: `Digest` is a newtype with a private `[u8; DIGEST_BYTES]`
field and the standard `AsRef` and `From` conversions. Decision 0329 (one error convention for
the library crates), rule 5, settles D2. The names round of 2026-12-27 (UTC) ratified `WrongLength` and
`parse_digest_bytes`.

## Goal

A stranger who needs a SHA-256 digest and the labeled text form picks this crate over the
RustCrypto family and the `ring` cryptography library. A digest is its own type rather than any
32-byte array, and the parser refuses each damaged input with a cause of its own. The crate page
and every entry point carry an example, and the package holds the crate's files only.

## What the review read and ran

[The appendix](1339-sha256-digest-release-review/what-was-checked.md) lists the files, the
commands, their results, the comparators and the benchmark's method.
[The guidelines table](1339-sha256-digest-release-review/api-guidelines.md) marks all 54 items.

## Prior art

Measured from the crates.io API on 2026-12-27 (UTC). A stranger wants a SHA-256 digest and its
text form. Three Rust crates solve the same problem and rank by 90-day downloads. `ring` is a
neighbor, a general cryptography library, so it does not rank. `sha256`,
`solana-nostd-sha256` and `tape-sha256` sit below the third and do not rank, and `sha256` is read
anyway for the name it holds. `digest` is the
RustCrypto trait crate that `sha2` implements, so it is measured as an integration target. The
crate itself is not on crates.io, where the API answers 404.

| crate or system | role | version read | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `sha2` | ranked 1: the RustCrypto SHA-2 family with hardware dispatch | 0.11.3 | 1,532,190,142 | 541,485,315 | 32,166 | 2026-11-30 |
| `bitcoin_hashes` | ranked 2: the rust-bitcoin `no_std` hashes, with a SHA-256 digest type | 1.2.0 | 78,508,357 | 22,067,600 | 200 | 2026-08-05 |
| `ring` | neighbor, not ranked: a general cryptography library with a SHA-256 digest interface | 0.17.14 | 1,080,034,468 | 317,105,086 | 2,731 | 2025-03-11 |
| `hmac-sha256` | ranked 3: a dependency-free `no_std` SHA-256 with HMAC and HKDF | 1.1.17 | 36,910,812 | 9,926,943 | 107 | 2026-12-17 |
| `sha256` | measured and read, not ranked: a `std`-only wrapper that returns a hex `String` | 1.6.0 | 40,154,104 | 4,986,374 | 283 | 2025-03-02 |
| `digest` | integration: the RustCrypto hashing traits `sha2` implements | 0.11.3 | 1,708,824,944 | 589,289,926 | 1,261 | 2026-05-03 |

The `updated` column gives the publish date of the version read.

### What `sha256_digest` does better

- Than `sha2`: it writes and reads the labeled `sha256:<hex>` text form in a fixed array of
  bytes. Output is lower case, upper-case hex is accepted on input, each failure has a named
  refusal, and two Kani harnesses prove the round trip and the shape of what parses.
  `sha2` returns the bare digest through the `digest` traits and has no text formatter or parser.
  This crate has no dependency and no `unsafe`; `sha2` depends on `digest`, `cfg-if` and
  `cpufeatures`, and its hardware backends use `unsafe`.
- Than `bitcoin_hashes`: it has the labeled text form, the two Kani proofs, no dependency and no
  `unsafe`. `bitcoin_hashes` has `unsafe` hardware backends and writes unlabeled hex only with its
  `hex` feature. It leads on a distinct digest type (P0-1) and on midstate export (P2-2).
- Than `hmac-sha256`: it has the labeled text codec, the two Kani proofs and no `unsafe`.
  `hmac-sha256` returns a bare `[u8; 32]`, makes one volatile read in `unsafe`, and adds HMAC,
  HKDF and constant-time verification, which this crate does not offer.
- Than `ring`: it has no C or assembly, no build script, no dependency and no `unsafe`, and it
  proves its text codec. `ring` builds assembly and C backends and links a runtime. Its `Debug`
  output for a digest reads `SHA256:<hex>`, and it has no parser for that text.
- Than `sha256`: it works in `no_std` without allocation and has a public incremental hasher. `sha256` is `std`-only, allocates a `String` for every digest, has no public
  incremental hasher and depends on `sha2` 0.10, `bytes`, `hex`, `async-trait` and `tokio`.
- Than `digest`: it is an implementation a caller can use directly, with the text form and the
  proofs, where `digest` defines traits only.

## The items

Effort is XS (under an hour), S (half a day), M (a day or two) or L (longer). A P0 item changes a
type, an argument list or a name that 0.1.0 would publish. A P1 item lands before the first release
and is two-way.

### P0: the 0.1.0 interface

#### P0-1. `Digest` is a bare array alias

Verified in source.
`pub type Digest = [u8; DIGEST_BYTES]` makes a SHA-256 digest the same type as any 32-byte
array. `digest_text` and `hex` accept any `[u8; 32]`, `parse_digest` returns one, and the
crate's own type docs say a digest from another algorithm gets its own type, which an alias
cannot provide. `sha2` 0.11.3 returns `Output<Sha256>`, `digest`'s array of 32 bytes, which is
the same type as the SHA-512/256 output, and
`ring::digest::Digest` is an opaque struct that carries its algorithm. Change: make `Digest` a
struct with a private `[u8; DIGEST_BYTES]` field, deriving `Clone`, `Copy`, `Debug`, `Default`,
`Eq`, `Hash`, `Ord`, `PartialEq` and `PartialOrd`, implementing `AsRef<[u8]>`, `From<[u8; DIGEST_BYTES]>` and
`From<Digest> for [u8; DIGEST_BYTES]`, and keep the name `Digest`. The derived `Debug` prints the
32 bytes as decimal numbers; a hand-written hex `Debug`, `Display` and `FromStr` over the labeled
form can land later without a break. Door: one-way (D1). Recommend A, the newtype; alternative
B keeps the alias. Effort: S.

#### P0-2. `DigestTextError::NotHex` folds two causes

Verified in source.
Rule 5 of decision 0329 asks for a variant for each cause. `parse_hex` returns `None` for two causes. One is a value that is not 64 characters, as
`parse_digest("sha256:abc")` shows. The other is a character that is not hexadecimal, as a
64-character `g` string shows. The `# Errors` section documents both under
`DigestTextError::NotHex`. Change: split the variant into `WrongLength` for a value that is not 64 characters and `NotHex`
for a byte that is not hexadecimal. Update `Display`, `# Errors`, the docs and the tests, and
keep the variant names apart from the message wording. Door: settled by decision 0329 rule 5 (recorded as D2). Effort: S.

### P1: before the first release

#### P1-1. `Sha256` lacks `Debug` and `DigestTextError` lacks `Hash`

Verified in source (C-COMMON-TRAITS, C-DEBUG).
`Sha256` derives `Clone`, implements `Default` and has no `Debug`, so a caller cannot print a
hasher in a test or a log; `sha2` 0.11.3 implements `Debug` on `Sha256` as `Sha256 { ... }`.
`DigestTextError` derives `Clone`, `Copy`, `Debug`, `Eq` and `PartialEq` and no `Hash`, while
standard error kinds derive the common traits. Change: implement `Debug` for `Sha256` by hand
with a short `Sha256 { ... }` that prints no state, and derive `Hash` on `DigestTextError`. Door:
two-way. Effort: XS.

#### P1-2. The crate page and public items lack examples

Verified in source (C-CRATE-DOC, C-EXAMPLE, C-QUESTION-MARK).
The crate page in `src/lib.rs` gives no code example. Only `sha256`, `digest_text` and
`parse_digest` carry one among the public items, so `Sha256`, `new`, `update`, `finalize` and
`hex` have none. The README's example is not a doctest, and the examples that unwrap use
`unwrap` rather than `?`. Change: add a crate-level example and an example on each public item a
caller starts from, make the README example a doctest, and use `?` in examples that return
`Result`. Door: two-way. Effort: S.

#### P1-3. The package ships repository files

Verified by `cargo package --list --allow-dirty` (C-METADATA).
The list has 46 files, including `.github/`, `.githooks/`, `CODEOWNERS`, `CONTRIBUTING.md`,
`SECURITY.md`, `_typos.toml`, `deny.toml`, `docs/`, `falsifications/`, `rustfmt.toml` and
`Cargo.toml.orig`. The manifest has no `include` list and no `documentation` key. Change: add an
`include` list naming `/src/**`, `/falsifications/**`, `/README.md`, `/CHANGELOG.md`,
`/LICENSE-APACHE` and `/LICENSE-MIT`, and add
`documentation = "https://docs.rs/sha256_digest"`. Door: two-way. Effort: XS. Cargo still adds `Cargo.toml.orig`, `Cargo.lock` and `.cargo_vcs_info.json` to the package.

### P2: may follow

The P2 items are in [the appendix](1339-sha256-digest-release-review/later-items.md). Each is a
two-way addition or test.

Constant-time comparison is not a finding: the crate hashes public bytes and holds no key, so
comparing two digests reveals no secret. A caller that verifies a keyed authentication tag uses
HMAC and a constant-time compare, as `hmac-sha256` provides.

### Measured performance

On this Linux x86_64 host with an Intel Xeon Platinum 8160 CPU and rustc 1.101.0, in a scratch
crate with the release profile, over 4 MiB of input. The command is `cargo run --release
--quiet`. Each row is the median of 21 runs; the 64-byte row runs 1,000 digests in each run. Both
sides include the full hash and finalization of the same 4 MiB buffer, and the streaming rows
add 64 calls and the chunk-loop bookkeeping. The host's CPU has no `sha_ni` flag, so `sha2`
0.11.3 used its portable `soft` backend throughout; on a host with SHA extensions or aarch64
SHA2 instructions `sha2` dispatches to hardware and this crate has no acceleration.

| operation | `sha256_digest` | `sha2` 0.11.3 |
|---|---|---|
| one-shot 4 MiB | 26,349,693 ns (151.8 MiB/s) | 24,960,371 ns (160.3 MiB/s) |
| streaming 4 MiB in 64 KiB chunks | 26,469,839 ns (151.1 MiB/s) | 25,619,652 ns (156.1 MiB/s) |
| one 64-byte message | 757.0 ns | 799.8 ns |

On the same portable scalar path the two are close: this run shows the crate 3 to 6 percent slower
on 4 MiB and 5 percent faster on a 64-byte message. Repeated runs on a shared host changed the
order, so the figures do not rank them. No `bitcoin_hashes`, `ring`, `hmac-sha256` or `sha256` benchmark ran; not run.

## One-way doors

- D1, the `Digest` type (P0-1). Ruled 2026-12-27 (UTC): option A, a newtype with a private array field
  and the standard `AsRef` and `From` conversions. An alias lets any 32-byte array stand for a
  SHA-256 digest and cannot grow a method of its own. B keeps the alias.
- D2, the error variants (P0-2). Settled by decision 0329 rule 5: split `NotHex` into
  `WrongLength` and `NotHex`, each with its own `Display` message.

## Names

The review reopens none of the names that the 2026-12-18 (UTC) ruling ratified. The names round
of 2026-12-27 (UTC) ratified the names this review adds, `WrongLength` and `parse_digest_bytes`.
[The appendix](1339-sha256-digest-release-review/provisional-names.md) lists them.

## Evidence for the shared decisions

[The appendix](1339-sha256-digest-release-review/shared-decisions.md) gives this crate's evidence
for each shared decision.

## Follow-on

- **Done.** P0-1, P0-2 and P1-1 to P1-3, in
  [partsfoundry/sha256_digest#39](https://github.com/partsfoundry/sha256_digest/pull/39); D1 and
  the names, ruled 2026-12-27 (UTC).
- **Recorded.** P2-1 to P2-3 do not hold 0.1.0, ruled provisionally 2026-12-27 (UTC); each follows
  0.1.0 as a two-way addition or test.
- **Recorded.** The P0 changes break the interface of a crate that nifeos/nife pins through
  `measured_boot`, so the pull request that makes them in `partsfoundry/sha256_digest` carries
  the `needs-architect` label under the documentation standard.
- **Recorded.** The first-publish appendix
  [1328](1328-sha256-digest-outside-review/first-publish.md) records condition 3 met with this
  block as its source, and condition 4 open on the soak
  ([partsfoundry/sha256_digest#38](https://github.com/partsfoundry/sha256_digest/issues/38)).
- **Recorded.** The crate's README says no fuzz target exists and that the compression and
  streaming paths are not proved; P2-3 records the gap.

## Done when

The review closes once every finding reads Done or Will not fix, D1 has a ruling, the names
round ratifies the new provisional names, the changes land in `partsfoundry/sha256_digest`, and
`script/review-status` lists BUILT.

## BUGS

- The review ran no Kani, no falsification replay, no mutation run, no fuzzing, no semver check
  and no bare-metal build. The 2026-12-23 stranger run, at an earlier commit, ran the proofs, the
  replays and the bare-metal builds; the crate has no fuzz target and no tag to check against.
- The benchmark measured only `sha2` 0.11.3 on a host without SHA extensions, so both sides ran
  their portable scalar path; no hardware-accelerated path and no `bitcoin_hashes`, `ring`,
  `hmac-sha256` or `sha256` was measured.
- `aws-lc-rs` and `openssl` are general cryptography libraries like `ring` with more downloads
  than the third ranked crate; the review did not read them.
- The crates.io figures are a point reading and will drift.
- The review read `sha2`, `bitcoin_hashes`, `ring`, `hmac-sha256`, `sha256` and `digest` at the versions in the prior-art table.
  `ring`'s assembly and C backends include code under permissive licenses recorded in its
  repository; the review read them for interface shape only.

## Index row

The release review of `sha256_digest` against `sha2` 0.11.3, `bitcoin_hashes` 1.2.0, `ring` 0.17.14, `hmac-sha256` 1.1.17 and `sha256` 1.6.0,
with `digest` 0.11.3 as an integration target. It finds that the crate stays standalone: it is
dependency-free, allocation-free and free of `unsafe`, and proves its labeled text codec with
two Kani harnesses. Two P0 items and three P1 items came before 0.1.0, and three P2 items follow it; D1 has a ruling.
