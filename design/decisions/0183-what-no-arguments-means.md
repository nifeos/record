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

## Refused

- Not everything as the default, with `--fast` for the subset. The default would take about an
  hour, and nobody would run it.
- Not everything the machine can support, derived from the host. Two contributors would run
  different sets from the same command, so neither could say what the other's green meant.
- Not nothing as the default, requiring a name every time. That deletes the one command a
  contributor remembers.
- Not `local` and `ci`. `ci` names a deployment rather than a property of the check, so it would
  be wrong the day this repository stopped using GitHub Actions. `local` is one of the vaguest
  words available in an operating system.
- Not `runner`, because this tree already spends the word in two senses, the CI machine and a
  script that runs something, across 163 files.
- Not `before-push` and `ci-only`, because two hyphenated compounds are heavy for a table column
  and `before-push` names a git hook that runs a different, smaller set.
- Not `fast` and `slow`, because the split is false in both directions: `image-permissions` is
  `check` and builds three kernels, and `supply-chain` is `check-world` and takes seconds on a warm
  cache.
- Not `gate` and `report`, because §134 (a harness carries a machine-replayable falsification
  record) already spends that split on the `script/` family itself.
