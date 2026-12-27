# The API Guidelines checklist

An appendix to [the milestone](../1339-sha256-digest-release-review.md), giving a verdict on
each of the 54 items of the [Rust API Guidelines
checklist](https://rust-lang.github.io/api-guidelines/checklist.html) for
`partsfoundry/sha256_digest` at `bde4a89`. A finding named in a row is the block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `Sha256`, `DigestTextError`, `DIGEST_BYTES`, `DIGEST_TEXT_BYTES`, `SHA256_LABEL`, `digest_text` and `parse_digest` follow the case rules |
| C-CONV | not applicable | no `as_`, `to_` or `into_` method; the crate has no conversion of its own |
| C-GETTER | met | no method carries a `get_` prefix |
| C-ITER | not applicable | no collection type |
| C-ITER-TY | not applicable | no iterator type |
| C-FEATURE | not applicable | no features |
| C-WORD-ORDER | met | `DIGEST_BYTES`, `DIGEST_TEXT_BYTES`, `SHA256_LABEL` and `DigestTextError` put the subject before the kind or unit |
| C-COMMON-TRAITS | not met | `Sha256` lacks `Debug`, and `DigestTextError` lacks `Hash` (P1-1) |
| C-CONV-TRAITS | not applicable | no conversion between the crate's types today; P0-1's newtype uses `AsRef` and `From` |
| C-COLLECT | not applicable | no collection |
| C-SERDE | not applicable | no serialized form |
| C-SEND-SYNC | met | `Sha256`, `Digest` and `DigestTextError` hold plain data, so all are `Send` and `Sync` |
| C-GOOD-ERR | not met | `DigestTextError` has `Display`, `core::error::Error` and `#[non_exhaustive]`, but `NotHex` folds a wrong length and a non-hex byte (P0-2) |
| C-NUM-FMT | not applicable | no numeric type of its own |
| C-RW-VALUE | not applicable | no reader or writer type; `Sha256` is incremental hash state |
| C-EVOCATIVE | not applicable | no macro |
| C-MACRO-ATTR | not applicable | no macro |
| C-ANYWHERE | not applicable | no macro |
| C-MACRO-VIS | not applicable | no macro |
| C-MACRO-TY | not applicable | no macro |
| C-CRATE-DOC | not met | the crate page gives no example (P1-2) |
| C-EXAMPLE | not met | three of the public items carry an example, and `Sha256`, its methods and `hex` have none (P1-2) |
| C-QUESTION-MARK | not met | the examples use `unwrap` and none uses `?` (P1-2) |
| C-FAILURE | met | `parse_digest` carries an `# Errors` section with every variant, and no public function panics |
| C-LINK | met | items link to each other and to `Digest`, `digest_text`, `parse_digest` and the constants |
| C-METADATA | not met | the manifest lacks `documentation` and an `include` list, and `cargo package --list` names 46 files including repository files (P1-3) |
| C-RELNOTES | met | `CHANGELOG.md` has a line for `0.1.0-pre.1` |
| C-HIDDEN | met | the tests and proofs stay private, and `parse_hex` and `parse_digest_bytes` are private |
| C-SMART-PTR | not applicable | no smart pointer |
| C-CONV-SPECIFIC | not applicable | no conversion between types |
| C-METHOD | met | methods on `Sha256` take `self` or `&mut self`, and the other entry points take slices or references |
| C-NO-OUT | met | no out-parameter; `finalize`, `hex` and `digest_text` return their values |
| C-OVERLOAD | not applicable | no operator overload |
| C-DEREF | not applicable | no `Deref` |
| C-CTOR | met | `Sha256::new`, `Default`, `sha256` and `parse_digest` construct hashers and digests |
| C-INTERMEDIATE | met | `Sha256` exposes the streaming state a caller carries, and `Digest` returns the byte value a caller stores |
| C-CALLER-CONTROL | met | the caller supplies the bytes and their chunking and owns the input and output |
| C-GENERIC | not applicable | no generic type or function |
| C-OBJECT | not applicable | no trait |
| C-NEWTYPE | not met | `Digest` is an alias for `[u8; 32]`, not a distinct type (P0-1) |
| C-CUSTOM-TYPE | not met | `digest_text` and `hex` accept any `[u8; 32]` under the alias, and `parse_digest` returns one (P0-1) |
| C-BITFLAG | not applicable | no bit flag constant |
| C-BUILDER | not applicable | no type with many optional parts |
| C-VALIDATE | met | `parse_digest` refuses every malformed text; a `Sha256` accepts any byte string and `sha256` has no precondition |
| C-DTOR-FAIL | not applicable | no destructor |
| C-DTOR-BLOCK | not applicable | no destructor |
| C-DEBUG | not met | `Sha256` implements no `Debug` (P1-1) |
| C-DEBUG-NONEMPTY | met | the array output of `Digest` and the derived `DigestTextError` output show their values; `Sha256` lacks `Debug` (P1-1) |
| C-SEALED | not applicable | no trait |
| C-STRUCT-PRIVATE | met | `Sha256` keeps every field private; P0-1's `Digest` newtype would too |
| C-NEWTYPE-HIDE | not applicable | no newtype today; P0-1 recommends one |
| C-STRUCT-BOUNDS | not applicable | no generic struct with bounds |
| C-STABLE | met | no dependencies |
| C-PERMISSIVE | met | MIT OR Apache-2.0, with both texts at the crate root |

Totals: 18 met, 9 not met, 27 not applicable.
