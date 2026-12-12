---
status: REFUSED
raised: 2026-09-24
promoted_from: a-session-length-limit-and-what-it-would-be-set-from
refused_by: §338
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 645. A session length limit, and what it would be set from

*Title and slug are drafts.*

Refused by §338 (the retired per-turn context measure): the series this block waited on is
retired. Its trigger, enough weeks of per-turn context to show a distribution, has no instrument.
The block is refused rather than left waiting on a measurement nobody keeps.

## The question

Whether to impose a session length limit on the agent harness, and at what threshold. Today there
is none, and a long session's context grows until auto-compaction cuts it.

## Why it came up

calef raised it on 2026-09-24 after one measured session. That session read about 233 million
tokens against 5 million for the twenty lanes it dispatched, and
[what a session carries](../../notes/what-a-session-carries.md) records the practices behind the
gap. The note measures a session, not a distribution, and it names no instrument for a threshold.

## What a decision would have chosen between

Three levers, and they are not equivalent:

1. A `UserPromptSubmit` hook that warns past a threshold. Advisory. It costs nothing when wrong
   and it relies on a person acting on a warning, which is rung four of the ladder and is the rung
   this project's recorded failures live on.
2. `autoCompactEnabled: false`. Converts a slow bleed into a hard stop. It is the strongest of the
   three and it would also end sessions mid-task, which is a cost paid by whatever lane was
   holding uncommitted work at the time. `AGENTS.md` already names uncommitted work in a lane
   worktree as the one thing no part of this system protects.
3. `autoCompactWindow`. Moves where compaction fires without removing it. The middle option, and
   the one whose effect on cost nothing here has measured.

Doing nothing stays available and is the current state.

## Revisit

- **Condition.** A reliable measure of what a long session costs, or of how it degrades as it
  lengthens, that can show a distribution across weeks. A single session's token total is not that
  measure, and neither was the retired per-turn series.

## Index row

Refused by §338: the series it would have been set from is retired. The session-length question stays
open to a later, reliable instrument; the one measured session is in
`notes/what-a-session-carries.md`.
