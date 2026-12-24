# 1334 appendix: the names

An appendix to [the milestone](../1334-jh7110-clock-and-reset-devices-release-review.md). It lists
the names this review adds or changes, provisional until the combined crate's names round.

- `Device::bring_up` parameter `maximum_status_reads` (P1-4), in place of `poll_limit`. It is the
  dependency's own parameter name; parameter names are no part of a Rust signature.
- `Device::set_rate` parameter `maximum_hertz` (P1-4), in place of `most_hertz`. It opens the
  limit with the estate's word and ends with its unit; parameter names are no part of a Rust
  signature.

partsfoundry/jh7110_clock_and_reset_devices#49 closed unmerged on 2026-12-24 (UTC) with no name
ratified; the findings go to the combined crate's names round.

The review adds no public type, function or constant. The five names ratified by Decision 2 of
1330 (`Registers`, `is_held`, `read`, `write` and `WindowName`) stand, and no later naming rule
reopens one. The crate's other public names wait on
[partsfoundry/jh7110_clock_and_reset_devices#26](https://github.com/partsfoundry/jh7110_clock_and_reset_devices/issues/26);
the fold carries them into the dependency's names.
