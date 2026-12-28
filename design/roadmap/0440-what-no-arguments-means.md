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

§183 (what `script/ci-build` with no arguments means, and its two tiers) rules
that `script/ci-build` with no arguments runs the `check` tier, and names the two tiers `check`
and `check-world` (ruled 2026-12-28 UTC). This milestone carries the rename in nife.

## The work in nife

Rename the tier tags in `script/ci-build` and its copies, and remove the PROVISIONAL header:

1. `script/ci-build`: the tier column of the table, the header and the `--list` output. The
   no-argument path runs the `check` tier in the table's order, cheapest first. The `check-world`
   rows stay nameable, and the no-argument path never runs them.
2. `CONTRIBUTING.md`: the two `every local check` sentences and the sentence that names the
   `local` and `ci` tiers.
3. `.github/pull_request_template.md`: the comment that says the no-argument run covers every check
   a pull request must pass. Correct it to say the no-argument run is the `check` tier.
4. `notes/scripts.md`: the `script/ci-build` row. State there that the no-argument run is the
   `check` tier and that the two tiers are `check` and `check-world`.
5. Any other mention in nife of the tier tags, including the comments in
   `.github/workflows/ci.yml`.

The PROVISIONAL paragraph in `script/ci-build`'s header goes.

The record pages in force that name the old tags take the new ones once nife's rename lands:

- §174 (which caller each of the three uncalled instruments gets), in
  `design/decisions/0174-a-caller-for-the-three-uncalled-instruments.md`. An edit to §174 is an
  edit to a decision, so it needs the architect.
- milestone 340 (`script/image-permissions` reports and does not gate, because it is not in the
  ruleset).
- milestone 341 (give the three instruments nothing runs a caller).
- milestone 397 (`script/bootstrap` installs what is missing, and also judges whether the machine
  is good enough).
- `notes/check-inventory.md`, `notes/scripts/build-test-and-gate.md`, `notes/boot-ladder.md` and
  `design/roadmap/0286-one-enumeration-of-the-gates.md`.

Every other record page in force that names `local` or `ci` as a tier is included.

Reuse: none exists; the work renames a tag in nife's own `script/ci-build` and the files that name
it.

## Index row

The table comes from milestone 286 (one enumeration of the checks that gate a pull request),
which gave `script/ci-build` one row per check with a tier tag. §183
(what `script/ci-build` with no arguments means, and its two tiers) rules that
`script/ci-build` with no arguments runs the `check` tier and that the two tiers are `check` and
`check-world`. The work left is the rename in nife and the removal of the PROVISIONAL header.
