---
status: NOT-STARTED
raised: 2026-09-13
milestone_dependencies: none
decision_dependencies: 183
machine_requirements: none
specific_machine: none
needs_person: no
---
# 440. What `script/ci-build` with no arguments should mean

§183 (what `script/ci-build` with no arguments means, and what the two tiers are called) rules
that `script/ci-build` with no arguments runs the `check` tier, and names the two tiers `check`
and `check-world` (ruled 2026-12-28 UTC). This milestone carries the rename in nife.

## The work in nife

Rename the tier tags in `script/ci-build` and its copies, and remove the PROVISIONAL header:

1. `script/ci-build`: the tier column of the table, the header and the `--list` output. The
   no-argument path runs the `check` tier in the table's order, cheapest first. The `check-world`
   rows stay nameable, and the no-argument path never runs them.
2. `CONTRIBUTING.md`: every mention of the two tier tags.
3. `.github/pull_request_template.md`: the sentence that names the tiers.
4. `notes/scripts.md`: the `script/ci-build` row and every mention of a tier.
5. Any other mention in nife of the tier tags, including the comments in
   `.github/workflows/ci.yml`.

The PROVISIONAL paragraph in `script/ci-build`'s header goes.

The record pages `notes/check-inventory.md`, `notes/scripts/build-test-and-gate.md` and
`design/roadmap/0286-one-enumeration-of-the-gates.md` name the old tags and take the new ones once
nife's rename lands.

Reuse: none exists; the work renames a tag in nife's own `script/ci-build` and the files that name
it.

## Index row

The table comes from milestone 286 (one enumeration of the checks that gate a pull request),
which gave `script/ci-build` one row per check with a tier tag. §183
(what `script/ci-build` with no arguments means, and what the two tiers are called) rules that
`script/ci-build` with no arguments runs the `check` tier and that the two tiers are `check` and
`check-world`. The work left is the rename in nife and the removal of the PROVISIONAL header.
