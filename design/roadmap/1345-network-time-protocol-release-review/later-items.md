# P2: may follow

An appendix to [the milestone](../1345-network-time-protocol-release-review.md).

## P2-1. `Interval` offers no arithmetic operators

Verified in source.
`Interval` exposes `from_ticks`, `ticks`, `nanoseconds`, `microseconds` and `is_negative`. It implements no `Add`, `Sub` or `Neg`. A caller that combines two intervals must extract an `i128` tick count and add it by hand. `ntp-proto` implements `Add`, `Sub`, `Mul`, `Div` and `Neg` on `NtpDuration`, and `rsntp` converts its duration type to `std::time::Duration`, `chrono::Duration` and `time::Duration`. Change: after 0.1.0, implement `Add`, `Sub` and `Neg` on `Interval` with saturating arithmetic, documented as total like `nanoseconds`. Door: two-way, an addition. Effort: S.

## P2-2. `Query` has no `poll` accessor

Verified in source.
`Query` exposes `nonce` and `sent` accessors, and `with_poll` sets the advertised poll exponent. It exposes no accessor for the poll value. A caller reads it only from the third byte of `Query::request` or the derived `Debug` output. Change: after 0.1.0, add `const fn poll(&self) -> i8`. Door: two-way, an addition. Effort: XS.
