---
status: DECIDED
raised: 2026-09-19
decided: 2026-12-28
ratified_by: calef
---

# 183. What `script/ci-build` with no arguments means, and what the two tiers are called

Ruled 2026-12-28 (UTC):

1. `script/ci-build` with no arguments runs the `check` tier, in the table's order, cheapest first.
2. The two tiers are named `check` and `check-world`. `check` names the checks a developer waits
   for before pushing. `check-world` names the checks only a runner waits for, which the
   no-argument path never runs.
3. A gate people skip is not a gate, so the no-argument path stays a subset.
