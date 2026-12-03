# The built scope, checked against the review's bar

An appendix to [the milestone](../1136-domain-name-system-release-review.md).

The review found a crate that answered one name's A records short of its comparators, and
[the scope and name rulings](../1136-domain-name-system-release-review.md#scope-and-name) set a
reply check for every record type, with typed A and AAAA decoders. This appendix checks the code
that meets that scope against the bar the review set. It reads only what
partsfoundry/domain_name_system#19 changed. It reopens neither the scope nor a ratified name.

## What the check read and ran

`partsfoundry/domain_name_system` at `deaf66506c839f1c84347a1adebee42fa7ba6632`, the head of
`main` on 2026-12-01 (UTC), package `domain_name_stub_resolver` 0.1.0-pre.3, against `9064b40`,
the commit the block's finding status reads. A fresh-context lane read it and wrote nothing to the
repository. It read no report of the lanes that built the crate.

- Read: `src/lib.rs` and `src/wire_numbers.rs` above their tests, the manifest, the README, the
  changelog's newest entry, the fuzz target's header and the names of the new tests.
- Ran, in an exported copy on a Linux x86_64 host: `cargo test` passes, and
  `cargo build --lib --target x86_64-unknown-none` passes.
- Ran a scratch binary for the two behaviors marked "by running" below, and the benchmark under
  *Measured performance*.
- Read `hickory-proto` 0.26.4, `hickory-resolver` 0.26.4, `simple-dns` 0.13.1 and `domain` 0.13.1
  for the facts each finding cites.

## Prior art

Measured from the crates.io API on 2026-12-01 (UTC).

| crate | role | version read | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `hickory-proto` | leading | 0.26.4 | 114,316,892 | 38,989,985 | 176 | 2026-11-24 |
| `hickory-resolver` | neighbor: the resolver above it, read for its negative answer | 0.26.4 | 109,156,368 | 36,323,596 | 565 | 2026-11-24 |
| `simple-dns` | comparator | 0.13.1 | 14,134,537 | 4,510,895 | 41 | 2026-11-16 |
| `domain` | comparator | 0.13.1 | 13,997,326 | 2,438,131 | 46 | 2026-11-27 |

| axis | `domain_name_stub_resolver` | `hickory-proto` 0.26.4 | `simple-dns` 0.13.1 | `domain` 0.13.1 |
|---|---|---|---|---|
| a question's type | `RecordType`, any 16-bit value | `RecordType`, with `ANY` among its variants | `QTYPE`, apart from a record's `TYPE` | `Rtype`, one type for both |
| an AAAA address | `core::net::Ipv6Addr` | `AAAA(pub Ipv6Addr)` | `AAAA { address: u128 }` | `Aaaa`, holding an `Ipv6Addr` |
| a type with no decoder | raw data and its offset | `RData::Unknown` | an `RData` variant for each of its types | `UnknownRecordData` |
| reply check for any type | `Query::accept` | the caller's | the caller's | `Message::is_answer` and `canonical_name`, composed by the caller |
| a name with no such record | `ReplyError::NoRecord` | the resolver's `NoRecordsFound`, with a negative time to live | the caller's | the caller's |
| allocation | none | `alloc` | `alloc` | optional |

### What the new code does better

- Than all three: the check that made the crate worth taking for A records now holds for every
  type, in one call. `domain` comes nearest with `Message::is_answer` (the id, the response bit
  and the question) and `canonical_name` (the chain), and still leaves the owner check and the
  response code to the caller.
- Than `simple-dns`: an address is the standard library's type, for IPv6 as for IPv4.
- Than `hickory-proto` and `simple-dns`: an answer holds no copy of its records and no bound on
  their number, and still allocates nothing.
- The new decoders have their own Kani proof with its falsifying patch, and the fuzz target builds
  its query from the reply's own record type, so it reaches the check for every type.

## The items

Effort is XS (under an hour), S (a few hours) or M (a day or two), as in the block.

### P0

None.

### P1

#### Item 9: `Query::with_record_type` builds queries for types that name no record

Verified in source and by running.
`with_record_type` takes any `RecordType` and cannot fail. A meta type names no record: `ANY`
(255), the zone transfers (251 and 252), and `OPT` (41), which is a pseudo-record. `Query::accept`
takes only records of exactly the type asked. The probe asked for type 255 and offered a
well-formed reply holding an A record; it got `ReplyError::NoRecord`, whose text says the name has
no record of that type, which is false. A reply holding a record whose `TYPE` is the meta number
itself does pass `accept`, since the check compares the two numbers and nothing refuses a meta
type in a record. A second probe, at `deaf665`, offered one record of type 255 and got an `Answer`
holding it. That makes the defect worse: the crate refuses every true answer to such a
query and hands back, as an answer, a record no server may send. The crate's BUGS list says such
a query never passes because no record has a meta type, which the second probe shows false.
`simple-dns` keeps a question's `QTYPE` apart from a record's `TYPE`, so its types cannot confuse
the two; `hickory-proto` and `domain` each use one type for both.
Change: `with_record_type` refuses a type that names no record, with a new variant of the
non-exhaustive `Error`. The name `with_record_type` stays. Door: one-way at publish (door 6),
since a function that cannot fail cannot start to. Effort: XS.

#### Item 10: `ReplyError::NoRecord` lacks its ratified alias

Verified in source.
[1087's decision 5](../1087-domain-name-system-outside-review.md#decision-5-the-names-of-a-reply-of-any-record-type)
ratifies `NoRecord` with `#[doc(alias = "NODATA")]`. No file under `src/` holds the string
`NODATA`. Change: add the attribute. Door: two-way. Effort: XS.

Status: Done, partsfoundry/domain_name_system#21, merged at `1462c697711ca39860993aa99a11b52c0b1687da`.

### P2

#### Item 11: Reading an answer costs a fourth pass over the reply

Measured; see *Measured performance*.
`Answer` borrows the reply, and `Answer::records` walks the answer section again and decodes each
owner name again to find the records `accept` already counted. Reading the addresses adds about a
third to the cost of `accept` on a reply of two records and about a half on one of eight. With
that pass the crate takes longer than `hickory-proto` takes to parse the reply and filter its A
records, so the block's claim holds for the check and no longer for the check and the read
together. The cost is some 150 ns on a query that waits a network round trip, so it changes no
caller's design.
Change, behind the interface as ratified: `accept` records which answer records matched, and
`Records` skips the names it need not compare. Door: two-way. Effort: S.

#### Item 12: A negative answer carries no time to live

Verified in source.
`NoSuchName` and `NoRecord` are unit variants, and `accept` leaves the authority section unread.
RFC 2308 gives a negative answer a time to live from the zone's start of authority record there.
An AAAA query for a name that has only an A record is the common negative answer of a client that
asks for both, and a caller cannot cache it. `hickory-resolver` 0.26.4 carries `negative_ttl` and
the record in its `NoRecordsFound`. The variants stay as rule 4 of
[decision 0329](../../decisions/0329-one-error-convention-for-the-library-crates.md) keeps them.
Change: a function beside `accept` that reads the negative time to live from a reply `accept`
refused with either variant. Door: two-way; it adds. Effort: S.

#### Item 13: The address iterators are unnamed and have no length

Verified in source.
`Answer::ipv4_addresses` and `ipv6_addresses` return `impl Iterator`. A caller cannot name the
type to hold it in a struct, and loses the `len` that `Records` has and that the slice of the
earlier interface had. Change: a named iterator type for each, exact in size; the names are the
architect's. Replacing `impl Iterator` by a named type that implements it breaks no caller. Door:
two-way. Effort: XS.

#### Item 14: The second decoder that needs the message has no settled shape

Verified in source.
`Record::ipv4_address` and `ipv6_address` are methods, and a `Record` holds its data and not the
message. A canonical name's data may point back into the message, so its decoder is the free
function `canonical_name_target(message, &record)`. The decoders callers will ask for next read
names too: the mail exchange, the name server, the pointer and the service records. Each must take
the free function's shape unless `Record` learns to carry the message. `Record` is
`#[non_exhaustive]`, so it can. Change: decide the shape before the next decoder lands, so the
decoders do not split across two. Door: two-way today. Effort: S.

## One-way doors

Both are ruled 2026-12-02 (UTC) as recommended, and
[the block's *One-way doors*](../1136-domain-name-system-release-review.md#one-way-doors) holds each
rule. Each gives the recommendation first.

- Door 5 again, `MAXIMUM_IPV4_ADDRESSES`. The ruling of 2026-11-29 (UTC) kept the constant public
  as a floor, and partsfoundry/domain_name_system#19 removed it. Recommended: rule the removal. The constant fixed the capacity of an
  `Answer` that held copies, and the `Answer` built for the wider scope holds none, so the number
  bounds nothing a caller can observe. Prior art: `hickory-proto`, `simple-dns` and `domain`
  export no such bound.
- Door 6, a query for a type that names no record (item 9). Recommended: `with_record_type`
  returns `Result` and refuses a meta type. The other choice keeps it infallible and corrects the BUGS
  line. The stricter choice wins a close call: a later release can accept more types without
  breaking a caller, and cannot begin to refuse. Prior art: `simple-dns` separates the two kinds of
  type; RFC 8482 lets a server answer `ANY` with whatever it chooses, so no strict check of such a
  reply exists to build later.

## Measured performance

A Linux x86_64 host (an Intel Xeon Platinum 8160 at 2.10 GHz), rustc 1.100.1, release profile,
pinned to one core. The harness is a scratch crate in no repository, with the loop of
[the benchmark appendix](benchmark.md): each figure is the lowest of seven passes, and here the
lowest of six such runs. It depends by path on the crate at `9064b40` and at `deaf665`, and on
`hickory-proto` `=0.26.4` with only its `std` feature and `simple-dns` `=0.13.1`. Times are
nanoseconds for each reply.

| reply | `accept` and read, at `9064b40` | `accept`, at `deaf665` | `accept` and read, at `deaf665` | `hickory-proto` parse and filter | `simple-dns` parse and filter |
|---|---|---|---|---|---|
| `example.com`, two A records | 360.3 | 370.6 | 492.7 | 437.3 | 331.5 |
| `www.github.com`, a canonical name and an A record | 489.5 | 459.0 | 614.4 | 501.3 | 381.3 |
| eight A records, built for the bench | 1,157.9 | 1,164.4 | 1,780.6 | 1,256.7 | 950.3 |

"Read" sums every IPv4 address of the answer. The rivals' columns parse the whole message and sum
the addresses of its A records; neither checks the id, the question or the chain. The host ran
other work, so a difference of a few percent between columns means nothing.

## Checked, with no finding

- The eleven names of decision 5 are built as ratified; the alias of item 10 landed in partsfoundry/domain_name_system#21.
- `Query::accept` refuses a reply whose A or AAAA record has the wrong length before it believes
  any record, so each typed decoder answers `Some` for every record of its type an answer yields.
- A query for the canonical name record itself follows no chain, and its documentation says so.
- `Records` is a named iterator, exact in size and fused, and yields the ratified `Record`.
- The README, the crate page and the manifest's description state the wider scope. No file
  under `src/` or in the README still says the crate answers IPv4 only.
- `ReplyError` stays exhaustive, as door 2 ruled.

## BUGS

- The benchmark covers three small, well-formed replies on a shared host.
- The check did not mark the 54 guideline items again. It found none newly unmet.
- It read the comparators for the facts each finding cites and did not review them whole.
- The manifest's `repository` and the README's badges still name `partsfoundry/domain_name_system`,
  which is right until the repository takes the crate's name.
