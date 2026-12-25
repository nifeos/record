# 1332 appendix: the names

An appendix to [the milestone](../1332-jh7110-watchdog-release-review.md). It lists the names this
review adds or changes. The ruling of 2026-12-25 (UTC) on
[partsfoundry/jh7110_watchdog#27](https://github.com/partsfoundry/jh7110_watchdog/issues/27#issuecomment-8055729160)
ratifies each public one.

- `DiscoverErrorKind::TooManySteps` (P0-2): the refusal for a node that names more SYS-domain steps
  than `ClocksAndResets` holds.
- `DiscoverErrorKind::UnsupportedSpecifier` (P0-2): the refusal for a node that names a clock or
  reset that is not a SYS-domain step.
- `DiscoverErrorKind::DuplicateRegisterWindow`: the refusal for a node whose `reg` gives a second
  register window.
- `RELOAD_COUNT_REGISTER`, `REMAINING_COUNT_REGISTER`, `CONTROL_REGISTER`,
  `INTERRUPT_CLEAR_REGISTER`, `MASKED_INTERRUPT_STATUS_REGISTER` and `LOCK_REGISTER`: the six
  register offsets, which had no suffix when the review read them.
- `rate_agrees` parameters `measured_hertz` and `expected_hertz` (P1-4): parameter names are no
  part of a Rust signature.
