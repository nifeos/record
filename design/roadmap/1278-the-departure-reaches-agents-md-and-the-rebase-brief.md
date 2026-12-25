---
status: PARTIAL
raised: 2026-11-24
promoted_from: the-departure-reaches-agents-md-and-the-rebase-brief
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1278. The departure reaches `AGENTS.md` and the rebase brief

Raised by the documentation audit of 2026-11-24 (UTC), [the record's departure](../audit-reports/2026-11-24-the-records-departure.md), findings 7 and 8. Severity medium
for both: one is the file every agent reads first, and the other is a brief a lane follows step by
step.

Reuse: every item edits a file that exists. No new dependency.

## The work

1. Done in [nifeos/nife#5275](https://github.com/nifeos/nife/pull/5275): nife's `AGENTS.md` links
   the design record's files in nifeos/record, and names no path that nife no longer holds.
2. nife's `briefs/rebase-onto-main.md` names only the conflicts a nife branch can still meet. Of
   its nine conflict classes, four are about files that left with the record:
   `design/roadmap/README.md` (class 1), `notes/benchmarks*` (class 3), the decisions index and
   `script/decisions --check` (part of class 4) and the milestone blocks with
   `script/roadmap --migrate` (classes 8 and 9). Its closing gate runs `script/roadmap --check`.
   None of those scripts is in nife. The brief keeps the classes that remain (bench files, a
   renamed heading, `AGENTS.md`, shell scripts under `helpers/`) and drops the rest; the record's
   own conflicts, if they need a brief, get one here.

## Follow-on

- **Done.** Item 1, in [nifeos/nife#5275](https://github.com/nifeos/nife/pull/5275).
- **Outstanding.** Item 2, the rebase brief. nife's `briefs/rebase-onto-main.md` on main at
  `fff0ef6935` still has the nine classes, checked 2026-12-25 (UTC).

## Index row

`AGENTS.md` and the rebase brief name where the record went, so an agent's first file and first brief agree.
