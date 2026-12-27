# 1345 appendix: the names

An appendix to [the milestone](../1345-network-time-protocol-release-review.md). It lists the names this review reopens or adds, all provisional for the names round of D4.

The names that the 2026-11-20 (UTC) ruling ratified stand, including `Timestamp`, `ShortFormat`, `Interval`, `Packet`, `Sample`, `Query`, `PORT`, `PACKET_BYTES`, `VERSION`, `UNIX_EPOCH_DELTA_SECONDS`, `MINIMUM_UNIX_SECONDS`, `MAXIMUM_UNIX_SECONDS`, `MAXIMUM_STRATUM`, `MAXIMUM_ROOT_DISTANCE`, `DEFAULT_POLL_EXPONENT`, the `mode` and `leap` constants and the method names, except `Reject`. Rule 10 of §329 (one error convention for the library crates), ruled 2026-12-25 (UTC), requires an error type's name to end in `Error`; this review reopens `Reject` and recommends `RejectError`.

The rule of 2026-12-09 (UTC) on quantity words before `_bytes` reopens no ratified name. `PACKET_BYTES` is a constant, and the only new byte count is the P0-3 field `received_length_bytes`, which that rule spells.

The review adds these provisional names:

- `RejectError`, replacing `Reject` (P0-3), with the fields `received_length_bytes`, `version`, `mode`, `code` and `stratum`.
- `TimestampError`, the error type of P0-2, with the variants `NanosecondsOutOfRange { nanoseconds: u32 }` and `SecondsOutOfRange { seconds: u64 }`, and the fields `nanoseconds` and `seconds`.
- The `Packet` accessors of P0-1: `leap`, `version`, `mode`, `stratum`, `poll`, `precision`, `root_delay`, `root_dispersion`, `reference_id`, `reference`, `origin`, `receive` and `transmit`.
- The `Sample` accessors of P0-1: `offset`, `delay` and `response`.
- `Packet::new` if D1 chooses A, or the `Packet::with_*` setters if D1 chooses B.

The P2 additions carry provisional names for the same round:

- P2-2: `Query::poll`.
