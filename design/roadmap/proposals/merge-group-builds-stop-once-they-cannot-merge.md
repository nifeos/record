---
status: PROPOSED
raised: 2026-11-30
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# Merge-group builds stop once they cannot merge

Raised by the merge queue replay of 2026-11-30 (UTC), which measured where the queue's runner
minutes go while it checked whether a larger group would help. Name: provisional.

Reuse: the merge-group runs of `ci.yml` and `verify.yml` in nifeos/nife, and `helpers/ci_job_times.py`,
which already reads every merge-group job and its runner minutes. No new dependency.

## The problem

A merge-group build runs to its end whatever happens to its entry. Two cases spend minutes nothing
reads:

- **A red build.** Under `ALLGREEN` the queue removes the entry about 20 seconds after its first
  failed required check. The build's other jobs keep running for minutes after that, and no check
  of theirs can change the outcome.
- **A superseded build.** When an entry ahead is removed, the queue rebuilds each entry behind it on
  the new stack ([how the queue builds and
  rebuilds](../../../notes/merge-queue/queue-sizing.md#how-the-queue-builds-and-rebuilds)). The old
  build no longer decides anything, but 22 of the 25 superseded builds in the window below ran to
  completion.

## The measurement

nifeos/nife's merge-group runs from 2026-11-26 to 2026-11-30 (UTC): 119 merges, 135 builds, 17 of
them red, about 8,000 hosted runner-minutes a day.

- Red builds used 16.2% of the merge-group runner-minutes.
- Cancelling a red build's remaining jobs at its first required failure saves about 5.6% of those
  minutes. The rest of the 16.2% is spent before the failure, so no cancel can save it.
- Cancelling a superseded build when its entry is rebuilt saves about 2% more.
- Together that is about 600 job-minutes a day, 10 slot-hours. It matters most at the peaks: in the
  replay of the window, merge-group jobs filled all 60 hosted slots about 3% of the time, and a slot
  freed then shortens the wait of the next entry's jobs.

The saving is in runner time, not in time to merge: neither cancel changes when an entry merges or
leaves the queue.

## The work

- In each workflow the merge group runs, a job that fails a required check cancels the rest of its
  run when the event is `merge_group`, for example a last step on `if: failure()` that runs
  `gh run cancel` on its own run. A pull request run is left alone, since a lane reads every
  failure there.
- A merge-group run is cancelled when a newer build for the same pull request starts: a
  `concurrency` group keyed on the pull request number in the `gh-readonly-queue/<base>/pr-<N>-<sha>`
  ref, with `cancel-in-progress`, so the rebuild replaces the old build.
- Before either lands, one queue removal and one rebuild are watched on a branch that stages them,
  to confirm that a cancelled check on a build the queue has already left does not remove or stall
  the entry that replaced it.
- `helpers/ci_job_times.py` reports the share of merge-group runner-minutes spent after a build's
  first required failure, so the saving is measured after the change as it was before it.

## Open questions

- A red build that is cancelled loses the logs of jobs that would have failed later. A lane fixing
  the entry then finds its second failure on the next run, not this one. Whether that costs more
  than the minutes it saves is the question the first weeks answer.
- `merge-drain.yml` reruns, once, a run a concurrency group cancelled as a same-second duplicate.
  The superseded-build cancel must not look like that case to it.

## Index row

A merge-group build runs to its end after its entry has left the queue or been rebuilt. Proposed:
cancel it at its first required failure or when it is superseded, saving about 600 runner-minutes a
day.
