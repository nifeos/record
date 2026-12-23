---
status: DECIDED
raised: 2026-12-21
decided: 2026-12-21
ratified_by: calef
---

# 342. The semver breaks reported on `extensible_host_controller_interface` are false positives

*(The section number is provisional until the merge queue lands it.)*

Ruled 2026-12-21 02:52 UTC on partsfoundry/extensible_host_controller_interface#75, recorded in
[the ruling comment](https://github.com/partsfoundry/extensible_host_controller_interface/pull/75#issuecomment-7900013785)
and merged at commit `4ea938d`: the six semver breaks the labeler reported are false positives.

## The rule in force

1. The six semver breaks are the XHCI-4 and XHCI-8 renames ruled on
   partsfoundry/extensible_host_controller_interface#66 on 2026-12-17 (UTC): `RouteString::tiers`
   to `tier_count`, `Hub::ports` to `port_count`, `SlotContext::entries` to `context_entries`, and
   `COMMAND_INTERRUPTS` to `COMMAND_INTERRUPT_ENABLE`.
2. The crate has no published release, so no published version breaks.
3. No code change is due.

## Why

The pull request partsfoundry/extensible_host_controller_interface#75 carried a names-only change
that applied the renames ruled on its names round. The labeler reported the renames as semver
breaks, and the pull request waited for an architect under the `needs-architect` label.
The ruling answers every open ask on the pull request and marks the report false positive. The
pull request merges with its names as ruled.

## What waits on this

Nothing. The crate's next publish carries the ruled names, and no lane changes code for this
ruling.
