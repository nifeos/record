# 1339 appendix: the names

An appendix to [the milestone](../1339-sha256-digest-release-review.md). It lists the names this
review adds, all provisional for a names round.

The names the 2026-12-18 (UTC) ruling ratified stand, including `Digest`, `Sha256`, `sha256`,
`hex`, `SHA256_LABEL`, `digest_text`, `parse_digest`, `DigestTextError`, `DIGEST_BYTES` and
`DIGEST_TEXT_BYTES`. The review reopens none and recommends no rename.

The review adds these provisional names:

- `WrongLength`, the variant P0-2 splits out of `DigestTextError::NotHex`.

The P2 items add provisional names for the same round:

- P2-1: a public byte-slice parser, with `parse_digest_bytes` as the recommended name.
- P2-2: a state export and restore pair on `Sha256`.
