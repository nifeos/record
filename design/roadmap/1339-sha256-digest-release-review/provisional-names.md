# 1339 appendix: the names

An appendix to [the milestone](../1339-sha256-digest-release-review.md). It lists the names this
review adds.

The names the 2026-12-18 (UTC) ruling ratified stand, including `Digest`, `Sha256`, `sha256`,
`hex`, `SHA256_LABEL`, `digest_text`, `parse_digest`, `DigestTextError`, `DIGEST_BYTES` and
`DIGEST_TEXT_BYTES`. The review reopens none and recommends no rename.

The names round of 2026-12-27 (UTC) ratified the names this review adds:

- `WrongLength`, the variant P0-2 splits out of `DigestTextError::NotHex`.
- `parse_digest_bytes`, the public byte-slice parser P2-1 adds after 0.1.0.

P2-2 adds a state export and restore pair on `Sha256` and proposes no name for it until a lane
builds it.
