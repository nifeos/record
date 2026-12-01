# Prior art for the reply check

An appendix to [the release review](../1136-domain-name-system-release-review.md).

[Decision 0248 (the resolver is its own confined program)](../../decisions/0248-the-resolver-is-its-own-confined-program.md)
weighed one other implementation, `smoltcp`'s DNS socket. This appendix weighs the crates a stub
resolver author could take instead, by the one question the crate exists to answer: does a reply
belong to the question the resolver sent. The lane read each from its published source on
2026-12-01 (UTC).
Versions, release dates and downloads (all-time / recent 90 days) are from the crates.io API the
same day.

| implementation | scope | how it solves the same problems | what a user coming from it will miss here |
|---|---|---|---|
| `hickory-proto` 0.26.4 (released 2026-11-24; 114.1M / 38.8M) | the full message model, encode and decode, every record type | always needs an allocator; its message layer does not check a reply against the question, so the caller writes that check | every record type decoded, EDNS, DNSSEC, the resolver and server built on it |
| `domain` 0.13.1, NLnet Labs (released 2026-11-27; 14.0M / 2.43M) | octets-generic messages, zone files, a resolver | the allocator is optional; 264 `unsafe` sites; depends on `octseq` and `jiff`; `is_answer` checks the id, the response flag, the question count and that the question is equal, and follows no canonical name chain and filters no owner | the record types, zone files and a resolver |
| `simple-dns` 0.13.1 (released 2026-11-16; 14.1M / 4.49M) | a packet builder and parser, most record types | no reply check | most record types, encode and decode |
| `dns-protocol` 0.1.2 (released 2024-06-12; 31.1k / 2.8k) | a message parser and writer | no allocator; forbids `unsafe`; depends on `memchr`; no reply check | little: its scope is close to this crate's, without the check |
| `smoltcp` 0.14.0's DNS socket (released 2026-08-17; 11.4M / 3.61M) | a stub client inside a network stack, `no_std`, no allocator | its reply check is nearly the same as this crate's, fused into its stack; it checks neither the class nor the truncation flag, and walks the answers in one forward pass | a socket that sends and retries for it |

Why the crate stays its own. The reply check is what the crate is for, and a caller of any crate
above needs it: three have none, `domain`'s stops at the question, and `smoltcp`'s comes only with its
stack. The wire coding beneath the check is small, and the crate's fuzz target and
Kani proofs already cover it, so taking a dependency for that part would add code to trust and
remove none of the work.
