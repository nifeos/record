# Prior art for the reply check

An appendix to [the release review](../1136-domain-name-system-release-review.md).

[Decision 0248 (the resolver is its own confined program)](../../decisions/0248-the-resolver-is-its-own-confined-program.md)
weighed one other implementation, `smoltcp`'s DNS socket. This appendix weighs the crates a stub
resolver author could take instead, by the one question the crate exists to answer: does a reply
belong to the question the resolver sent. The lane read each from its published
source on 2026-12-01 (UTC), and `n0-dns-resolver`, `sansio-dns` and `verilith-dns` on 2026-12-04
(UTC). Versions, release dates and downloads (all-time / recent 90 days) are from the crates.io API
on the same days.

| implementation | scope | how it solves the same problems | what a user coming from it will miss here |
|---|---|---|---|
| `hickory-proto` 0.26.4 (released 2026-11-24; 114.1M / 38.8M) | the full message model, encode and decode, every record type | always needs an allocator; its message layer does not check a reply against the question, so the caller writes that check | every record type decoded, EDNS, DNSSEC, the resolver and server built on it |
| `domain` 0.13.1, NLnet Labs (released 2026-11-27; 14.0M / 2.43M) | octets-generic messages, zone files, a resolver | the allocator is optional; 264 `unsafe` sites; depends on `octseq` and `jiff`; `is_answer` checks the id, the response flag, the question count and that the question is equal, and `Message::canonical_name` follows the canonical name chain from the question, up to 19 links (the twentieth pass must find no further one; its documentation says 20), skipping records that do not parse and not checking class; neither filters the records by owner, so the caller compares each owner with the canonical name | the record types, zone files and a resolver |
| `simple-dns` 0.13.1 (released 2026-11-16; 14.1M / 4.49M) | a packet builder and parser, most record types | no reply check | most record types, encode and decode |
| `dns-protocol` 0.1.2 (released 2024-06-12; 31.1k / 2.8k) | a message parser and writer | no allocator; forbids `unsafe`; depends on `memchr`; no reply check | little: its scope is close to this crate's, without the check |
| `smoltcp` 0.14.0's DNS socket (released 2026-08-17; 11.4M / 3.61M) | a stub client inside a network stack, `no_std`, no allocator | its reply check is nearly the same as this crate's, fused into its stack; it checks neither the class nor the truncation flag, and walks the answers in one forward pass | a socket that sends and retries for it |
| `n0-dns-resolver` 0.1.2 (released 2026-12-01; 1.69M / 1.69M) | an asynchronous stub resolver: system configuration, retries, a cache, DNS over TLS and HTTPS | needs the standard library and `tokio`; takes its wire coding from `simple-dns`; 5 `unsafe` sites; its first filter takes a reply by id, response flag and question, but by id and response flag alone when the reply does not parse, or is a format error (`FORMERR`) with no question, which is a cue to ask again without EDNS; a truncated reply past that filter starts TCP; the later check is strict on id, response flag, question and code, and the records taken are those on the canonical name chain | everything outside the one reply: sockets, retries, EDNS, a cache |
| `sansio-dns` 0.1.0 (released 2026-10-18; 30 / 30) | a stub resolver without sockets or timers, which calls itself an experiment | built on `hickory-proto` with the standard library; no `unsafe`; matches a reply by id, opcode and question, or over a stream by id alone when the reply carries no question; follows the canonical name chain; ids, retries, timeouts, TCP, TLS and a cache of failures and negative answers only; fuzzed | the state machine around the reply: retries, timeouts, TCP, TLS, that cache |
| `verilith-dns` 0.1.0 (released 2026-11-27; 3 / 3) | a message parser and writer, proved with Verus, and a replacement for parts of c-ares | standard library by default, an allocator without it; 51 `unsafe` sites, some of them its C interface; its proofs cover parsing and serializing messages of any size; four fuzz targets; no reply check | proofs of the wire coding without a size bound |

Why the crate stays its own. The reply check is what the crate is for, and a caller of any crate
above needs it: four have none, and `domain`'s covers the question and the chain but leaves owners
to the caller. The checks of `smoltcp`, `n0-dns-resolver` and `sansio-dns` each come only with the
stack, the runtime or the allocator around them. The wire coding beneath the check is small, and the crate's fuzz target and
Kani proofs already cover it, so taking a dependency for that part would add code to trust and
remove none of the work.
