# 1332 appendix: the names

An appendix to [the milestone](../1332-jh7110-watchdog-release-review.md). It lists the names this
review adds or changes, provisional until a names round.

- `DiscoverErrorKind::TooManySteps` (P0-2): the refusal for a node that names more SYS-domain
  steps than `ClocksAndResets` holds. The variant name is provisional.
- `DiscoverErrorKind::UnsupportedSpecifier` (P0-2): the refusal for a node that names a clock or
  reset that is not a SYS-domain step. The variant name is provisional.
- `rate_agrees` parameters `measured_hertz` and `expected_hertz` (P1-4): parameter names are no
  part of a Rust signature.
