---
status: NOT-STARTED
raised: 2026-12-01
promoted_from: the-merge-queue-replay-is-a-helper-anyone-can-rerun
milestone_dependencies: 1042
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1301. The merge queue replay is a helper anyone can rerun

Raised 2026-12-01 (UTC) while putting untracked work into the tree. The replay behind the
measurement of 2026-11-30 in [the queue's build window and
grouping](../../../notes/merge-queue/queue-sizing.md#the-measurement-of-2026-11-30-utc-group-size-stays-one)
exists only as scratch scripts on one maintainer's machine. Name: provisional.

Reuse: `helpers/ci_job_times.py` in nifeos/nife, which already reads every merge-group job through
the jobs API, and `helpers/merge_queue_share.py`, which already reads each pull request's
merge-queue timeline events. No new dependency.

## The problem

The record publishes the replay's numbers: the group-size table in `queue-sizing.md`, and the
60-slot fill share that [merge-group builds stop once they cannot
merge](1296-merge-group-builds-stop-once-they-cannot-merge.md) cites. Nothing in any repository can
produce them again. Milestone 1042 (a queue sized to the runner pool) moves `max_entries_to_build`
only on a measured day. The replay is how a lane judges a setting before trying it. The next
question about the window or the pool means rebuilding the model from nothing. Nobody can check the
published table against it.

## What the scratch scripts hold

About 900 lines of Python and three fetch scripts, in three parts:

- Fetch: nife's merge-group runs and their jobs, and each pull request's queue timeline. It also
  fetches the background load on the shared hosted pool: nife's other jobs and the other nifeos
  repositories' runs. A person saved some inputs by hand (the required checks, the ruleset).
- Observed: a window's merges, removals by reason and entry to merge median and p90. Also its
  builds per merge, its runner-minutes, and the share spent on builds that did not merge.
- Replay: the window's entries arrive in their observed order. Each gets a green build's job
  profile drawn from the window, with job dependencies read from timing. Jobs compete for
  the hosted slots left after the observed background load. The queue model is the one
  `queue-sizing.md` describes: one build per entry, removal about 20 seconds after the first
  required failure, a rebuild of each entry behind, no cancel. A seed decides which red entries
  were flakes. Variants are `ALLGREEN` with a minimum group and a wait, and `HEADGREEN` with a
  maximum group.

The window, the slot limit and the flake share are constants in the code, and nothing tests it.

## The work

1. A nife helper, `helpers/merge_queue_replay.py` (provisional). Its docstring opens with the
   question it answers: would a change to the queue's settings or to the hosted pool change the time
   from entry to merge, given the arrivals and builds a window actually saw?
2. It fetches through the readers `ci_job_times.py` and `merge_queue_share.py` already have, into a
   cache outside the repository. Nothing comes from a file a person saved. The window, slot limit,
   flake share and seed count are arguments.
3. `observed` prints the window's measured numbers. `replay` prints one row per setting, in the
   columns of the table in `queue-sizing.md`. Its first row replays the settings in force beside the
   observed values. A reader sees whether the model fits that window before reading the others.
4. A selftest holds the queue model to the behavior `queue-sizing.md` states, on a small invented
   history: a removal rebuilds only the entries behind it, a minimum group holds green entries
   back, and a red build is not cancelled.
5. `queue-sizing.md` names the helper and the command that produced each table, so a published
   number has a command beside it.

## Open questions

- Should the replay also model the cancels the merge-group-builds proposal adds? A lane could then
  check that proposal's saving the same way. That is a variant, not a blocker.

## Index row

The replay that set the queue's group size lives only in scratch scripts. Proposed: a nife helper
that refetches a window and replays it, with its question in its docstring and a selftest of the
queue model.
