---
status: PARTIAL
raised: 2026-12-27
milestone_dependencies: 1129, 1102
decision_dependencies: 329
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1345. `network_time_protocol`: the release review's findings

*(The number and the slug are provisional.)*

The release review of `partsfoundry/network_time_protocol` at commit `53ca3f0185aaee3b84faadf9fcb06bb8cd3a5971`, version 0.1.0-pre.1, sits under milestone 1129 (the combine review: each crate's interface against the best in its space), whose [block](1129-crate-interfaces-best-in-class.md) sets its form. The crate joined partsfoundry at its move after 1129 measured its scope. The baseline is milestone 1102 (`network_time_protocol`: what an outside maintainer would fix before it leaves), [its block](1102-network-time-protocol-outside-review.md), and the cleared package [`notes/crate-reviews/network-time-protocol.md`](../../notes/crate-reviews/network-time-protocol.md). The package, the four recorded design decisions, and the nine Kani harnesses stay closed. The review reopens the public `Packet` and `Sample` fields, the `Option` of `Timestamp::from_unix`, the `Reject` error type and its name, and the documentation examples.

Reuse: the crate's nine Kani harnesses and falsification patches, the outside review's `docs/era-pivot.md` and `docs/what-is-proved.md`, and the comparator sources below.

## The combine question

The verdict of the combine question is that the crate stays standalone. No comparator offers its combination of `no_std`, no allocation, no dependencies, no `unsafe`, a fixed era pivot that refuses out-of-window times, and nine Kani proofs with falsification patches. The ranked comparators serve other contracts. `rsntp` is a socket client that needs `std`, with `chrono` and `tokio` on by default. `sntpc` is a socket client with timestamp and socket traits, and it reconstructs the era by a nearest-era guess against the caller's clock. `ntp-parser` is a `nom` demonstration parser with public fields, extension fields, a `Vec` of extensions and no response checks. `ntp-proto` is the packet and algorithm library behind ntpd-rs, with `std`, a crypto provider and an alpha interface that its own documentation calls unstable. None replaces `network_time_protocol`, and none shares its exact 48-byte, no-socket interface with its checks. [The prior art](#prior-art) gives each difference.

## Finding status

- P0-1, `Packet` and `Sample` expose public fields: Open.
- P0-2, `Timestamp::from_unix` answers `Option` for two refusals: Open.
- P0-3, `Reject` does not follow the error convention and its name does not end in `Error`: Open.
- P1-1, the crate page and public items lack examples and `# Errors` sections: Open.
- P1-2, the value types lack `Hash`: Open.
- P2-1, `Interval` offers no arithmetic operators: Open.
- P2-2, `Query` has no `poll` accessor: Open.

## Open decisions

D1 and D4 are open, each with its recommendation under [One-way doors](#one-way-doors); in D1 only the way a caller builds a `Packet` stays open. Rule 1 of §329 (one error convention for the library crates) settles D2, and rules 2, 4, 5, 9 and 10 of §329 settle D3.

## Goal

A stranger who needs to parse or build NTPv4 packets, validate a reply, or convert an NTP timestamp picks this crate over the socket clients and the daemon's protocol library. The crate compiles without the standard library, allocates nothing, refuses bad input with named errors that implement `core::error::Error`, proves its invariants with Kani, and never reaches outside the 48 bytes it is given.

## What the review read and ran

[The appendix](1345-network-time-protocol-release-review/what-was-checked.md) lists the files, commands, comparators and the comparison on each axis.
[The guidelines table](1345-network-time-protocol-release-review/api-guidelines.md) marks all 54 items.

## Prior art

Measured from the crates.io API on 2026-12-27 (UTC). A stranger wants the NTPv4 wire format and the reply checks without a socket, a clock or a policy. Three Rust crates solve that problem and rank by 90-day downloads. `ntp-proto` and `ntp` 0.5.0 sit below the third and do not rank. `statime` serves the neighboring daemon problem and does not rank; its library exports only the daemon's command-line entry points. The review needed no system outside Rust, because the three ranked crates each draw more than 10,000 downloads in 90 days.

| crate or system | role | version read | total | 90 days | reverse dependencies | updated |
|---|---|---|---|---|---|---|
| `rsntp` | ranked 1: SNTP client library | 4.1.2 | 4,454,811 | 341,517 | 10 | 2026-06-12 |
| `sntpc` | ranked 2: SNTP client library with socket and timestamp traits | 0.11.0 | 1,004,218 | 197,276 | 12 | 2026-07-06 |
| `ntp-parser` | ranked 3: NTP packet parser over nom | 0.6.0 | 1,442,101 | 155,411 | 1 | 2021-09-13 |
| `ntp-proto` | measured and read, not ranked: ntpd-rs packet parsing and algorithms | 2.0.0-alpha.20261113 | 118,950 | 51,814 | 7 | 2026-11-13 |
| `statime` | neighbor, measured and read, not ranked: time synchronization daemon | 2.0.0-beta.20261224 | 1,893,661 | 65,972 | 2 | 2026-12-24 |
| `ntp` | measured, not read, not ranked: older NTP parser and socket client | 0.5.0 | 256,475 | 5,737 | 4 | 2018-06-29 |

The `updated` column gives the publish date of the version read. No integration crate applies: the crate takes and returns byte slices and arrays, owns no socket or stream, and the shared byte-sink ruling of 2026-12-20 (UTC) keeps `embedded-io` out of every public interface for 0.1.0.

### What `network_time_protocol` does better

- Than `rsntp`: it compiles without `std`, allocates nothing and forbids `unsafe`, where `rsntp` needs `std` and allocates a `String` for an ASCII reference identifier. Both use a fixed era pivot on the high bit. This crate refuses an out-of-window time; `rsntp` has no such refusal, subtracts in floating point and panics before 1970. It separates the nonce from the sent time; `rsntp` puts the clock reading in the transmit field. It requires exactly 48 bytes and version 4; `rsntp` accepts longer packets, version 3 and broadcast replies.
- Than `sntpc`: it owns no socket and no timestamp trait, and its public packet type carries the full 48-byte wire record. Its fixed era pivot is deterministic; `sntpc` guesses the era from the caller's clock. It checks causality and rejects a negative delay; `sntpc` clamps that delay to the clock precision. It rejects versions 1 to 3; `sntpc` accepts every version from 1 to 4. It ships nine Kani proofs and falsification patches; `sntpc` has none.
- Than `ntp-parser`: it is `no_std` and dependency-free, where `ntp-parser` needs `std`, `nom` and `nom-derive`. It validates a reply, computes offset and delay, handles the 2036 era and proves its parsing with Kani. `ntp-parser` holds a `Vec` of extensions, leaves timestamps as raw `u64`, has no response checks or era handling, and calls itself a demonstration parser. Both expose public packet fields, which P0-1 changes here. This crate's decode runs in 6.22 ns against 44.20 ns for `ntp-parser`'s parse.
- Than `ntp-proto`: it has no dependency, no `std` requirement and no crypto provider, where `ntp-proto` needs `std`, `statime-base`, `rand`, `serde`, `tracing` and a crypto provider. `ntp-proto` is a 2.0 alpha that calls itself unstable. It refuses extension fields and MACs instead of parsing NTS and NTPv5, which keeps the interface at 48 bytes. It proves its decoding and checking with Kani; `ntp-proto` has no Kani proof. Its decode runs in 6.22 ns against 59.66 ns for `ntp-proto`'s deserialize.
- Than `statime` and `ntp`: it is a library for the wire format, not a daemon binary or an old socket parser. `statime` exports only its command-line entry points. `ntp` depends on `std` and old versions of `time`, `error-chain` and `log`.
- Than every comparator: its nine Kani harnesses each carry a falsification patch, and its range rules refuse an out-of-window time instead of wrapping it.

## The items

Effort is XS (under half a day), S (half a day), M (a day or two) or L (longer). P0 changes a public item 0.1.0 would freeze. P1 lands before the first release, and P2 may follow.

### P0: the 0.1.0 interface

#### P0-1. `Packet` and `Sample` expose public fields

Verified in source (C-STRUCT-PRIVATE).
`Packet` has thirteen public fields and no `#[non_exhaustive]`; `Sample` has three. `Packet::parse` decodes 48 wire bytes into `Packet`, and `Query::accept` returns a `Sample` that carries the decoded reply. A caller can build either value in any state, and a later field breaks every caller that builds or destructures it. The [documentation standard](../tenets/documentation-standard.md#decoded-input-has-accessors-not-public-fields) keeps decoded input private behind accessors (ruled 2026-12-07 UTC). `ntp-proto` 2.0.0-alpha.20261113 keeps every `NtpHeaderV3V4` field private. It gives accessors for most of them, none for the origin or reference timestamp, and setters only under test and internal features. Change: make the fields private on both types, add a `const` accessor named after each field, and give a caller a way to build a `Packet` per [D1](#one-way-doors). Door: one-way (D1). Effort: M.

#### P0-2. `Timestamp::from_unix` answers `Option` for two refusals

Verified in source (C-GOOD-ERR, C-FAILURE).
`Timestamp::from_unix` returns `Option<Timestamp>` and answers `None` for a `nanoseconds` value of 1,000,000,000 or more and for a `seconds` value above `MAXIMUM_UNIX_SECONDS`. Rule 1 of §329 (one error convention for the library crates) makes each input decision a `Result` with a crate error type. `ntp-proto` uses `TryFrom` and its own error types for fallible conversions, and `rsntp` returns `Result` for protocol failures. Change: return `Result<Timestamp, TimestampError>` with `# Errors`. `TimestampError` is a `#[non_exhaustive]` enum with variants `NanosecondsOutOfRange { nanoseconds: u32 }` and `SecondsOutOfRange { seconds: u64 }`. Each variant with named fields also carries `#[non_exhaustive]`. It derives `Debug`, `Clone`, `Copy`, `PartialEq`, `Eq` and `Hash`, implements `Display` and `core::error::Error`, and keeps the refused value. Door: settled by §329 rule 1 (recorded as D2). Effort: S.

#### P0-3. `Reject` does not follow the error convention and its name does not end in `Error`

Verified in source (C-GOOD-ERR, C-WORD-ORDER).
`Reject` derives `Debug`, `Clone`, `Copy`, `PartialEq` and `Eq`. It implements neither `core::fmt::Display` nor `core::error::Error`, is not `#[non_exhaustive]`, and carries data in five tuple variants. Rules 2, 4 and 5 of §329 require `Display`, `Error`, `#[non_exhaustive]` and named fields for each data-bearing variant. Rule 10 requires an error type's name to end in `Error`; the 2026-11-20 (UTC) ruling ratified `Reject` before that rule. `sntpc`'s `Error` is `#[non_exhaustive]`; `ntp-proto`'s errors implement `Display` and `std::error::Error`. Change: rename `Reject` to `RejectError` provisionally under D4, add `#[non_exhaustive]` to the enum and each data-bearing variant, give the data variants named fields (`Length { received_length_bytes: usize }`, `Version { version: u8 }`, `Mode { mode: u8 }`, `KissOfDeath { code: [u8; 4] }` and `Stratum { stratum: u8 }`), and implement `Display` and `core::error::Error`. Door: shape settled by §329 rules 2, 4, 5 and 9; name one-way (D4). Effort: S.

### P1: before the first release

#### P1-1. The crate page and public items lack examples and `# Errors` sections

Verified in source (C-CRATE-DOC, C-EXAMPLE, C-QUESTION-MARK, C-FAILURE).
The crate page in `src/lib.rs` has no code example. Only `Reject` and `Query` carry an `# Examples` section among the public items. Both examples use `unwrap`, and neither uses `?`. `Packet::parse`, `Query::accept` and `Timestamp::from_unix` describe failures in prose and carry no `# Errors` section. The README example runs as a doctest through `ReadmeDoctests` and uses `unwrap`. `sntpc` 0.11.0 puts `# Errors` sections and `?` examples on its entry points. Change: add a crate-level example and examples on the entry points a caller starts from, with `?` in examples that return `Result` or `Option`. Add `# Errors` to every fallible public function. Keep the README example compiling as a doctest. Door: two-way. Effort: M.

#### P1-2. The value types lack `Hash`

Verified in source (C-COMMON-TRAITS).
`Packet` derives `Clone`, `Copy`, `PartialEq`, `Eq`, `Debug` and `Default`; `Sample`, `Query` and `Reject` derive the first five. None derives `Hash`, while `Timestamp`, `ShortFormat` and `Interval` do. Each field of those four types is `Hash` once `Packet` is. A caller can use the time and interval values as map keys, but not the packet, sample, query or refusal. Change: derive `Hash` on `Packet`, then on `Sample`, `Query` and `Reject`. Door: two-way. Effort: XS.

### P2: may follow

The P2 items are in [the appendix](1345-network-time-protocol-release-review/later-items.md). Each is a two-way fix or addition.

### Measured performance

On this Linux x86_64 host with an Intel Xeon Platinum 8160 CPU and rustc 1.101.0, a scratch crate used the release profile (`opt-level = 3`, `lto = true`, `codegen-units = 1`). The command is `cargo run --release --quiet`. Each figure is the median of five runs over 5,000,000 iterations, after a 1,000-iteration warmup, and includes the loop and `black_box`.

| operation | `network_time_protocol` | `ntp-parser` 0.6.0 | `ntp-proto` 2.0.0-alpha.20261113 |
|---|---|---|---|
| decode 48 bytes | 6.22 ns (`Packet::parse`) | 44.20 ns (`parse_ntp`) | 59.66 ns (`NtpPacket::deserialize` with `NoCipher`) |
| encode 48 bytes | 4.91 ns (`Packet::to_bytes`) | not measured | 59.97 ns (`NtpPacket::serialize`, with `Cursor` setup) |
| check and compute a sample | 18.23 ns (`Query::accept`) | not measured | not measured |

`Query::accept` includes parse, the ordered refusals and the offset and delay arithmetic; no comparator exposes the same call. `rsntp` and `sntpc` keep their packet types private and their client entry points need a socket, so the review did not benchmark them. `ntp-parser` has no encoder or reply check, so only its parser was benchmarked; `parse_ntp` includes its `nom` parsing and an empty extension list. `ntp-proto`'s deserialize includes its extension-field scan with `NoCipher`; its serialize includes the `Cursor` setup and buffer fill. The crate's fixed-point arithmetic and single-pass decode are faster on every shared operation.

## One-way doors

- D1, the `Packet` and `Sample` fields (P0-1). Ruled 2026-12-07 (UTC): private fields and one `const` accessor for each value on both types, as [the documentation standard](../tenets/documentation-standard.md#decoded-input-has-accessors-not-public-fields) states. `Sample` carries the decoded reply, so it follows the same rule. Open: how a caller builds a `Packet`. Recommend B: `Query`-style `with_*` setters on `Packet::default()`. A adds `Packet::new` taking the thirteen fields in wire order instead. C keeps private fields and accessors and exposes no way to build a `Packet`. `ntp-proto` is near C: its field setters build only under test and internal features, though it has constructors for poll and response packets. A and B keep the ability to build a test reply, which the public fields give today. A needs `#[allow(clippy::too_many_arguments)]`, and its four `Timestamp` and two `ShortFormat` arguments can be swapped without a compile error. B avoids both. Its costs are that a caller can leave a field at its default, and a `with_*` setter takes a `u8` that can exceed the wire field, which `Packet::to_bytes` masks. The accessors and setters keep `u8`, as [the cleared package](../../notes/crate-reviews/network-time-protocol.md) keeps `u8` so that a caller can inspect a value outside the RFC's list.
- D2, the `Timestamp::from_unix` refusal (P0-2). Settled by §329 rule 1: `Result<Timestamp, TimestampError>`. The shape follows §329 rules 2, 4, 5 and 9. The name and variants are provisional in D4.
- D3, the `Reject` error shape (P0-3). Settled by §329 rules 2, 4, 5 and 9: `Display`, `core::error::Error`, `#[non_exhaustive]`, and named fields on the data-bearing variants. The rename is one-way in D4.
- D4, the names (P0-2, P0-3 and Names). Open. Recommend A: rename `Reject` to `RejectError`, and take `TimestampError`, its variants `NanosecondsOutOfRange` and `SecondsOutOfRange` with their fields `nanoseconds` and `seconds`, as written. Take the `RejectError` fields `received_length_bytes`, `version`, `mode`, `code` and `stratum`, the accessor names from D1, and the builder or constructor D1 adds. B picks other spellings for some of them; C keeps `Reject` as an exception to rule 10. A rename after publication breaks callers.

## Names

The names that the 2026-11-20 (UTC) ruling ratified stand, except `Reject`. Rule 10 of §329 (one error convention for the library crates), ruled 2026-12-25 (UTC), requires an error type's name to end in `Error`, so this review reopens `Reject` and recommends `RejectError`. The rule of 2026-12-09 (UTC) on quantity words before `_bytes` reopens no ratified name: `PACKET_BYTES` is a constant. It spells the new P0-3 field `received_length_bytes`, the only new byte count. [The appendix](1345-network-time-protocol-release-review/provisional-names.md) lists `Reject`, the new names and the P2 names. D4 asks for the round.

## Evidence for the shared decisions

[The appendix](1345-network-time-protocol-release-review/shared-decisions.md) gives this crate's evidence for each shared decision.

## Follow-on

- **Outstanding.** The open P0 and P1 findings, rulings for D1 and D4, and the names round.
- **Recorded.** The P0 changes break the interface of a crate that nife pins at `85f8726`, so the pull request that makes them in `partsfoundry/network_time_protocol` carries `needs-architect`, under [the documentation standard](../tenets/documentation-standard.md#a-break-needs-an-architect).
- **Recorded.** P2-1 and P2-2 may follow 0.1.0 as two-way fixes and additions.
- **Recorded.** The first-publish appendix [1102](1102-network-time-protocol-outside-review/first-publish.md) records condition 3 open with this block as its source, condition 2 open on the reopened and provisional names, and condition 4's item 5c open on the P0 breaks.

## Done when

This review closes when every P0 and P1 item reads Done or Will not fix, the architect rules D1 and D4, the names round ratifies the new names, and `script/review-status` reports BUILT.

## BUGS

- The review ran no Kani, mutation, fuzzing or bare-metal build; the crate's workflows and the 2026-12-23 stranger run carried those. That run, at `85f8726`, verified all nine harnesses and patches. Its findings went to issues in the crate repository and its cleanup issue, all since closed.
- The benchmark does not time `rsntp` or `sntpc`, because they keep their packet types private.
- The crates.io figures move after the measurement date.
- The review read the comparators from crates.io archives at the versions in the table; `statime` exports only its command-line entry points.

## Index row

The release review of `network_time_protocol` against `rsntp` 4.1.2, `sntpc` 0.11.0 and `ntp-parser` 0.6.0, with `ntp-proto` 2.0.0-alpha.20261113 measured beside them. It finds that the crate stays standalone: it is `no_std`, has no dependency or allocation, forbids `unsafe`, keeps a fixed era pivot, and proves its invariants with nine Kani harnesses. Three P0 items and two P1 items come before 0.1.0, and two P2 items may follow; D1 and D4 wait for the architect.
