---
status: NOT-STARTED
raised: 2026-11-30
promoted_from: merge-group-builds-stop-once-they-cannot-merge
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1296. Merge-group builds stop once they cannot merge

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
- **A stale build.** When the queue removes an entry, it rebuilds each entry behind it on the new
  stack ([how the queue builds and
  rebuilds](../../../notes/merge-queue/queue-sizing.md#how-the-queue-builds-and-rebuilds)). The old
  build no longer decides anything, but 22 of the 25 stale builds in the window below ran to
  completion.

## The measurement

nifeos/nife's merge-group runs from 2026-11-26 to 2026-11-30 (UTC): 119 merges, 135 builds, 17 of
them red, about 8,000 hosted runner-minutes a day.

- Red builds used 16.2% of the merge-group runner-minutes.
- Cancelling a red build's remaining jobs at its first required failure saves about 5.6% of those
  minutes. A build spends the rest of the 16.2% before the failure, where no cancel can reach it.
- Cancelling a stale build when the queue rebuilds its entry saves about 2% more.
- Together that is about 600 job-minutes a day, 10 slot-hours. It matters most at the peaks: in the
  replay of the window, merge-group jobs filled all 60 hosted slots about 3% of the time, and a slot
  freed then shortens the wait of the next entry's jobs.

The saving is in runner time, not in time to merge: neither cancel changes when an entry merges or
leaves the queue.

## The work

- In each workflow the merge group runs, a job that fails a required check on a `merge_group`
  event cancels the rest of its run. A last step on `if: failure()` that runs `gh run cancel` on
  its own run would do it. A pull request run keeps going, since a lane reads every
  failure there.
- A newer build for the same pull request cancels the older merge-group run: a
  `concurrency` group keyed on the pull request number in the `gh-readonly-queue/<base>/pr-<N>-<sha>`
  ref, with `cancel-in-progress`, so the rebuild replaces the old build.
- Before either lands, a lane stages one queue removal and one rebuild on a branch and watches
  them. The question is whether a cancelled check on a build the queue has already left removes or
  stalls the entry that replaced it.
- `helpers/ci_job_times.py` reports the share of merge-group runner-minutes spent after a build's
  first required failure, so the same measure reads the saving after the change.

## Open questions

- Cancelling a red build loses the logs of jobs that would have failed later. A lane fixing
  the entry then finds its second failure on the next run, not this one. Whether that costs more
  than the minutes it saves is the question the first weeks answer.
- `merge-drain.yml` reruns, once, a run a concurrency group cancelled as a same-second duplicate.
  The stale-build cancel must not look like that case to it.

## Index row

A merge-group build runs to its end after its entry has left the queue or been rebuilt. Proposed:
cancel it at its first required failure or once a rebuild replaces it, saving about 600 runner-minutes a
day.
