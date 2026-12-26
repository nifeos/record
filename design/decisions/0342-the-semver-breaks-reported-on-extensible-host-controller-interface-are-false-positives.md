---
status: DECIDED
raised: 2026-12-20
decided: 2026-12-21
ratified_by: calef
---

# 342. The semver breaks reported on `extensible_host_controller_interface` are false positives

*(The section number is provisional until the merge queue lands it.)*

Ruled 2026-12-21 02:52 UTC on partsfoundry/extensible_host_controller_interface#75, recorded in
[the ruling comment](https://github.com/partsfoundry/extensible_host_controller_interface/pull/75#issuecomment-7900013785)
and merged at commit `4ea938d`: the six semver breaks the labeler reported are false positives.

## The rule in force

1. The six semver breaks are four renames, the XHCI-4 and XHCI-8 renames ruled on
   partsfoundry/extensible_host_controller_interface#66 on 2026-12-17 (UTC): `RouteString::tiers`
   to `tier_count`, `Hub::ports` to `port_count`, `SlotContext::entries` to `context_entries`, and
   `COMMAND_INTERRUPTS` to `COMMAND_INTERRUPT_ENABLE`. The labeler reports each of the two field
   renames, on `Hub` and `SlotContext`, twice: once for the missing field and once for the new one.
2. The crate has no release on crates.io, only pre-release tags, so no published version breaks.
3. No further code change is due in the crate.

This ruling covers these six reports only. A later break in the crate that no ruling names still
waits for an architect, before its first release or after it
([the documentation standard](../tenets/documentation-standard.md#a-break-needs-an-architect)).
An agent releases the hold on a break that a ruling of the architect names exactly
([§88 (`needs-architect` as a required check)](../decisions/0088-needs-architect-as-a-check.md#amendment-2026-12-25-two-holds-an-agent-may-release)).

## Why

The labeler adds `needs-architect` when `cargo-semver-checks` reports a major break against the
newest release tag. It cannot tell a ruled rename from an unruled one. Here the ruling of
2026-12-17 (UTC) already covered all six reports, and no published version carries the old names,
so the report raised nothing new to decide.

## What waits on this

Nothing. The pull request merged on 2026-12-21 (UTC) with the names as ruled.
