---
status: BUILT
built: 2026-11-26
raised: 2026-11-26
milestone_dependencies: 1087, 1129
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1136. `domain_name_system`: the release review's findings

*(The number and the slug are provisional.)*

Raised by review lane A of [milestone 1129 (the combine review)](1129-crate-interfaces-best-in-class.md). The lane read
`partsfoundry/domain_name_system` at `513558c`, the head of its `main`, as a stub-resolver author
weighing it against `hickory-proto` would. It changed no repository. The baseline is
[the outside review, 1087](1087-domain-name-system-outside-review.md) and
[the review package](../../notes/crate-reviews/domain-name-system.md). One settled choice stays
closed: 1087's item 12 keeps `Reject` exhaustive. The scope and the name are those of *Scope and
name* below, ruled after the review.

Reuse: the crate's tests and its three reply fixtures in `tests/fixtures/`, and a scratch benchmark
crate that [the benchmark appendix](1136-domain-name-system-release-review/benchmark.md) describes.
No new tool.

## Goal

A resolver author who reads the crate page finds addresses in the standard library's type, errors
that print and chain like any other, and a README whose example runs.

## Finding status

Each line reads against `partsfoundry/domain_name_system` at `9064b40`, the head of its `main`.

- Item 1 (P0), addresses as `[u8; 4]`: Done, partsfoundry/domain_name_system#12, building door
  1's `core::net::Ipv4Addr`.
- Item 2 (P1), errors that neither print nor chain: Done, partsfoundry/domain_name_system#12, with
  the wording, offsets and causes of decision 0329 in partsfoundry/domain_name_system#14.
- Item 3 (P1), the README's example does not compile: Done, partsfoundry/domain_name_system#12.
- Item 4 (P1), the package ships the repository: Done, partsfoundry/domain_name_system#12.
- Item 5 (P1), types without `Debug` or equality: Done, partsfoundry/domain_name_system#12.
- Item 6 (P2), twenty-two public functions without an example: Done, partsfoundry/domain_name_system#12.
- Item 7 (P2), `Name` cannot be a hash key: Done, partsfoundry/domain_name_system#12.
- Item 8 (P2), crates.io metadata: Done, partsfoundry/domain_name_system#12.
- Doors 3 and 4: Done, partsfoundry/domain_name_system#14.
- Item 10 of the built-scope check, the `NODATA` alias: Done, partsfoundry/domain_name_system#21,
  merged at `1462c697`.
- Door 5, the removal of `MAXIMUM_IPV4_ADDRESSES`: Done, partsfoundry/domain_name_system#19.
- Door 6, the refusal of a type that names no record: Done, partsfoundry/domain_name_stub_resolver#25.

## Open decisions

None. The six doors and the names ratified before 2026-12-01 are under *One-way doors* below. The
names partsfoundry/domain_name_system#19 built, ratified 2026-12-01 (UTC), are under
[1087's decision 5](1087-domain-name-system-outside-review.md#decision-5-the-names-of-a-reply-of-any-record-type).

## Prior art

Measured from the crates.io API on 2026-11-26 at 07:32 (UTC). The leading comparator is
`hickory-proto`.

| crate | role | version | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `hickory-proto` | leading | 0.26.4 | 111,984,337 | 38,124,907 | 175 | 2026-11-24 |
| `trust-dns-proto` | the same crate under its former name | 0.23.2 | 68,427,471 | 5,805,308 | 45 | 2023-10-23 |
| `simple-dns` | comparator | 0.13.1 | 13,765,116 | 4,334,418 | 38 | 2026-11-16 |
| `domain` | comparator | 0.13.0 | 13,823,798 | 2,328,675 | 45 | 2026-11-24 |
| `dns-parser` | comparator | 0.8.0 | 5,439,268 | 513,530 | 32 | 2018-08-06 |
| `dns-protocol` | comparator | 0.1.2 | 30,915 | 2,779 | 3 | 2024-06-12 |
| `smoltcp` | integration target | 0.14.0 | 11,087,347 | 3,453,932 | 133 | 2026-08-17 |

The lane read `hickory-proto`, `simple-dns`, `domain` and `smoltcp` at these versions. It measured
`dns-parser` and `dns-protocol` and did not read them.

| axis | `domain_name_system` | `hickory-proto` 0.26.4 | `simple-dns` 0.13.1 |
|---|---|---|---|
| allocation | none | `alloc` | `alloc` |
| scope | one name's A records, and the checks | every record type, encode and decode | most record types, encode and decode |
| an A record's address | `[u8; 4]` | `A(pub Ipv4Addr)` | `A { address: u32 }` |
| reply policy | `Query::accept`: id, question, chain, owner | the caller's | the caller's |
| error trait | none | `thiserror`, `#[non_exhaustive]` | `impl Error for SimpleDnsError` |
| name hash | none, on purpose | folds case, like its equality | hashes its labels |
| TCP framing | `request_tcp`, `TcpReply` | none found in its `src/` | none |

`smoltcp` 0.14.0 carries its own `wire/dns.rs` and names `core::net::Ipv4Addr` as its address type
in `wire/ipv4.rs`. A caller that pairs the two crates meets that type at the boundary.

[The prior-art appendix](1136-domain-name-system-release-review/prior-art.md) weighs each of these
crates and `dns-protocol` by its reply check, and says why the crate stays its own.

## What the crate does better

- Against `hickory-proto` and `simple-dns`: no allocation, so it runs where neither can. Both build
  a `Vec` of records per message.
- Against both: the acceptance policy is one call. `Query::accept` checks the id, the question, the
  canonical name chain and the owner of each address. A caller of either rival writes those checks
  itself, and a reply about one name could otherwise plant an address for another.
- Against both: that whole call took about the time `hickory-proto` takes only to parse the same
  reply (see *Benchmarks*).
- Against all of them: Kani proofs of the name decoder, the header codec and the TCP reassembly, each
  with the patch that breaks it.

## Findings

Every finding gives its evidence and its change, and says whether the lane verified it in the
source or inferred it. It names the door, and an effort size: XS under an hour, S a few hours, M a
day or two.

### P0

#### Item 1: Addresses as `[u8; 4]`

`Answer::ipv4_addresses` returns `&[[u8; 4]]`. The standard library's `core::net::Ipv4Addr` has
been stable since Rust 1.77, below the crate's `rust-version` of 1.88. `hickory-proto` 0.26.4's
`A(pub Ipv4Addr)` and `smoltcp` 0.14.0's address type are both that type. A caller converts each
address by hand before it can connect to it or compare it with one from either crate.

Change: return `&[Ipv4Addr]`, storing `Ipv4Addr` in `Answer`. Both are four bytes, and
`Ipv4Addr::octets` gives the array back. Verified in the source of all three crates. One-way: see
door 1 below. Effort XS.

### P1

#### Item 2: Errors that neither print nor chain

`Error` and `Reject` implement `Debug` and no `Display` or `core::error::Error`. The latter has been
in `core` since Rust 1.81. A caller cannot use `?` into a boxed error, cannot print a refusal for a
log, and loses the inner `Error` that `Reject::Malformed` carries. `hickory-proto` derives `Error`
on `DecodeError`, and `simple-dns` implements it on `SimpleDnsError`.

Change: `Display` on both, `core::error::Error` on both, and `source` on `Reject::Malformed`
returning its `Error`. Verified. Additive, two-way. Effort S. It follows milestone 1129's shared
error decision for its wording.

#### Item 3: The README's example does not compile

The README ends its example with `assert_eq!(answer.ttl(), 300)`, but the method is `ttl_seconds`.
No test catches it, because the crate does not include the README as a doctest. The crate page has
no code example of its own, so docs.rs shows none. The example also calls `unwrap` where the
guidelines ask for `?`.

Change: the README included as a doctest, `ttl_seconds` in the example, and `?` in a function that
returns a `Result`. Verified by reading `src/lib.rs` and the README. Two-way. Effort XS.

#### Item 4: The package ships the repository

`Cargo.toml` has no `include` list. `cargo package --list` names the `.github/` workflows and issue
templates, `.githooks/`, `.cargo/mutants.toml`, `docs/`, `deny.toml`, `_typos.toml` and
`rustfmt.toml` beside the source. `generational_table` and `byte_glob` already carry an `include`
list.

Change: `include` the source, the proofs' patches if the proofs should build from the
package, the README, the changelog and the licenses. Verified by running the command. Two-way.
Effort XS.

#### Item 5: Types without `Debug` or equality

`Reader` derives only `Clone`, and `TcpReply` derives nothing. A caller whose own state holds a
`TcpReply` cannot derive `Debug`. `Question`, `Record` and `Query` derive `Debug`, `Clone` and
`Copy` but not `PartialEq` or `Eq`, although `Name` has both. A test cannot `assert_eq!` a parsed
question against the one it sent. Change: `Debug` on `Reader` and `TcpReply`, printing positions
rather than the bytes, and `PartialEq` and `Eq` on the other three. Verified. Additive, two-way.
Effort XS.

### P2

#### Item 6: Twenty-two public functions without an example

Among them are `decode_name`, `Header::parse`, `Header::write`, `Reader::record`, `Query::request`,
`Query::request_tcp` and `TcpReply::feed`. The rivals are no better: `hickory-proto`'s
`op/message.rs` has two examples over its thirty-three public functions, and `simple-dns`'s
`packet.rs` has none over nineteen.

Change: examples on the functions a caller starts from: `Query::new`, `request`, `request_tcp`,
`accept`, `TcpReply::feed` and `decode_name`. Verified by reading each item. Two-way. Effort S.

#### Item 7: `Name` cannot be a hash key

`Name` compares without regard to ASCII case and documents why it has no `Hash`. `hickory-proto`
0.26.4 shows the way: its `Hash for Name` lowercases each byte as it feeds the hasher, so equal names
hash equally. Change: the same folding `Hash` on `Name`, which makes it a key for a cache. Verified;
the lane infers the need from the comparator. Additive, two-way. Effort XS.

#### Item 8: crates.io metadata

`Cargo.toml` has no `documentation` field. The categories already include `no-std::no-alloc`.
Change: add the field. Verified. Two-way. Effort XS.

## One-way doors

The architect ruled doors 1 to 4 on 2026-11-29 (UTC), and doors 5 and 6 on 2026-12-02 (UTC). The
rule in force comes first, then the reason.

1. The address type (item 1). Addresses are `core::net::Ipv4Addr`, as built. `[u8; 4]` needs no
   type but makes every caller convert, and only the first publish can change it for free.
2. `ReplyError` (named `Reject` until decision 0329's rule 10) stays exhaustive. Decision 0329's
   rule 4 settles it: an enum that another crate numbers one to one stays exhaustive, so a new
   refusal breaks the build of the contract that numbers each one. Item 2 adds traits, not variants.
3. Public fields. `Header` stays fully public, and `Question` and `Record` are `#[non_exhaustive]`.
   RFC 1035 fixes the header's layout, and a caller builds a `Header` to pass to `write`, so its
   fields earn their place. `Question` and `Record` are what `Reader` returns, and
   `Record.data_offset` is a position in the message, which no RFC fixes. The attribute keeps their
   fields readable, and a later release can drop it compatibly.
4. Wire numbers. Each is a newtype over its number, `RecordType` and `Class` over `u16`,
   `ResponseCode` over `u8` and `HeaderFlags` over `u16`, with its constants as associated
   constants and conversions to and from the integer. `hickory-proto` 0.26.4 has `RecordType`,
   `DNSClass` and `ResponseCode` enums with an `Unknown` variant. A newtype keeps an unknown code
   intact without that variant, and needs no dependency.
5. `MAXIMUM_IPV4_ADDRESSES` is gone, as partsfoundry/domain_name_system#19 built. This ruling
   replaces the one of 2026-11-29 (UTC) that kept it public at 8. The constant fixed the capacity of
   an `Answer` that held copies of the addresses, and the `Answer` of the wider scope borrows the
   reply and holds none, so the number bounds nothing a caller can observe.
6. `Query::with_record_type` returns `Result<Query, RecordTypeError>` and refuses record types 0 and
   65535 (`RecordTypeError::Reserved`), and 41 (`OPT`) and 128 to 255 (`RecordTypeError::QuestionOrMetaType`)
   before anything is built or sent. The names are ratified (2026-12-03 UTC). One variant covers 41 and
   128 to 255, with the doc aliases `OPT`, `QTYPE`, `ANY` and `Meta-TYPE` and no alias for the old
   `PseudoRecord` and `MetaType`. RFC 6895 section 3.1 counts `OPT` among the Meta-TYPEs and `ANY`,
   `AXFR`, `IXFR`, `MAILA` and `MAILB` as QTYPEs. It assigns 128 to 255 to Q and Meta-TYPEs together.
   [partsfoundry/domain_name_stub_resolver#28](https://github.com/partsfoundry/domain_name_stub_resolver/pull/28)
   built it, merged at `cea54e8`. No answer to a question for one of them can pass `Query::accept`, and a
   later release can accept more types without breaking a caller, where it could not begin to refuse.

Names ratified (2026-11-29 UTC):

- `MAXIMUM_COMPRESSION_POINTERS` and `Error::TooManyCompressionPointers`, which replace
  `MAXIMUM_POINTERS` and `TooManyPointers`, with no alias.
- `ReplyError`, which replaces `Reject` under decision 0329's rule 10.
- `RecordType`, `Class` and `ResponseCode`, as built.
- `HeaderFlags`, which replaces `Flags` with no alias, since an extension record carries a flags
  word of its own.
- The associated constants, as built, with the specification's terms as doc aliases: `A`, `CNAME`,
  `IN`, `NXDOMAIN`, `QR`, `TC`, `RD`, `OPCODE` and `RCODE`.
- `Class::INTERNET`, with doc alias `IN`, which replaces `CLASS_IN`. For that one name this ruling
  takes precedence over
  [1087's decision 2](1087-domain-name-system-outside-review.md#decision-2-the-specifications-abbreviations-in-public-names).
- `HeaderFlags::empty`, `is_empty`, `contains`, `intersects`, `insert` and `remove`, as built.
- `Error::EmptyLabel`, as built.
- The `offset` fields, which decision 0329's rule 6 settles, and `response_code`, which 1087's
  decision 2 settles.

## Scope and name

The architect ruled all four on 2026-12-01 (UTC). Each item gives the rule in force first, then
the reason.

1. The reply check works for every record type. A query names the type it asks for, and
   `Query::accept` checks the id, the question, the canonical name chain and the owner of each
   record whatever that type is. The check is what the crate is for, and a caller asking for any
   other type needs it as much as one asking for A.
2. The crate gives each accepted record's data raw, with typed decoders beside it: A and AAAA in
   0.1.0. A decoder for another type is a new method a minor release can add.
3. The refusal for a reply with no matching record takes a name that fits any type, not IPv4
   alone: `NoRecord`, which replaces `NoIpv4Address`.
4. The crate takes the name `domain_name_stub_resolver`. The old name claimed all of DNS, and the crate
   is the client half: no server, no zones and no DNSSEC.

partsfoundry/domain_name_system#19 builds all four.

## The built scope

[The built-scope check](1136-domain-name-system-release-review/built-scope-check.md) holds what
partsfoundry/domain_name_system#19 built for the scope above to this review's bar, at
`partsfoundry/domain_name_system@deaf6650`. It finds no P0. Two items land before the release: a
query for a type that names no record, and the `NODATA` alias. Four may follow. It recommends a
ruling on door 5 and opens door 6. *One-way doors* above holds the rule for each.

## Benchmarks

A Linux x86_64 host (an Intel Xeon Platinum 8160 at 2.10 GHz), rustc 1.100.0, release profile, over
two of the crate's own reply fixtures. Times are per reply.

| reply | `Query::accept` | `hickory-proto` parse | the same, then count A | `simple-dns` parse | the same, then count A |
|---|---|---|---|---|---|
| `example.com` | 333.6 ns | 398.1 ns | 414.0 ns | 315.9 ns | 505.2 ns |
| `www.github.com` | 412.1 ns | 470.6 ns | 663.5 ns | 366.6 ns | 487.4 ns |

`Query::accept` does more than the rivals' parse: it validates and follows the chain as well. The
count columns ran in a later invocation, so they are not exactly comparable with the parse columns
beside them. [The benchmark appendix](1136-domain-name-system-release-review/benchmark.md) gives the
command and what each column includes.

## The checklist

[The checklist appendix](1136-domain-name-system-release-review/checklist.md) marks all 54 items.
Eight are not met: C-COMMON-TRAITS (items 5 and 7), C-GOOD-ERR (item 2), C-CRATE-DOC and
C-QUESTION-MARK (item 3), C-EXAMPLE (item 6), C-METADATA (item 8), C-DEBUG (item 5) and C-BITFLAG
(door 4).

## Done when

- Item 1 lands, or the architect rules door 1 another way, before the 0.1.0 interface freezes.
- Items 2 to 5 land before the first release.
- Items 6 to 8 land, or each carries a ruling against it.
- The crate's interface matches the six door rulings above.

## BUGS

- The lane neither read nor benchmarked `dns-parser` or `dns-protocol`.
- The benchmark covers two replies, both small and well formed.

## Follow-on

- **Done.** Items 1 to 8, in partsfoundry/domain_name_system#12.
- **Done.** Doors 1 to 4 and the ratified names, in partsfoundry/domain_name_system#12 and
  partsfoundry/domain_name_system#14.
- **Done.** Door 5, in partsfoundry/domain_name_system#19.
- **Done.** Door 6, in partsfoundry/domain_name_stub_resolver#25.

## Index row

The release review of `domain_name_system` against `hickory-proto` and `simple-dns`. One item blocks
the 0.1.0 interface: addresses should be `core::net::Ipv4Addr`. Four land before the release:
printable errors, a README that compiles, an `include` list, and `Debug` and equality on
five types. Three may follow. Six one-way doors are ruled. The built-scope check of the wider scope finds no
P0, two items before the release, and one new door, since ruled.
