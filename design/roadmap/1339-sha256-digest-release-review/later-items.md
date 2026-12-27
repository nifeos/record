# P2: may follow

An appendix to [the milestone](../1339-sha256-digest-release-review.md).

## P2-1. No public parser for bytes

Verified in source.
`parse_digest` takes `&str`, and the byte parser `parse_digest_bytes` is private even though the
Kani harnesses call it and the format is ASCII. A `no_std` caller holding a byte buffer from
storage must first run UTF-8 validation and cannot call the parser over the bytes. Change: not in 0.1.0, ruled provisionally 2026-12-27 (UTC). After 0.1.0, make a byte-slice entry point public with the error type and an `# Errors` section, under
the ratified name `parse_digest_bytes`. Door: two-way (an addition). Effort: XS.

## P2-2. `Sha256` has no state export or restore

Verified in source.
The hasher's state is private and lives only in the value. `sha2` 0.11.3 implements
`SerializableState` for `Sha256`, whose 104 bytes hold the eight state words, the 64-bit block
count and the block buffer, through `digest`'s hazmat API; `ring` 0.17.14 has no equivalent. A caller that hashes a
long stream cannot save a checkpoint across a restart. Change: not in 0.1.0, ruled provisionally 2026-12-27 (UTC). After 0.1.0, add an additive state
export and restore pair, with a fixed-size byte form and provisional names. Door: two-way (an
addition). Effort: M.

## P2-3. The compression and streaming paths have no proof or fuzz target

Verified in source and the README.
The two Kani harnesses prove the text form only. The compression function, `Sha256::update`,
`finalize` and the streaming state rest on host tests and five expected digests. No fuzz target
exists, and the README says a fuzzer of the public interface would reach code the proofs do not
cover. Change: not in 0.1.0, ruled provisionally 2026-12-27 (UTC). After 0.1.0,
add a harness or fuzz target for the compression and streaming paths, with a
falsification patch for each new harness, or record in `BUGS` why no harness applies. Door:
two-way (tests). Effort: M.
