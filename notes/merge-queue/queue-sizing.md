# The queue's build window and grouping

[Milestone 1042 (a queue sized to the runner pool)](../../design/roadmap/1042-the-merge-queue-is-sized-to-the-runner-pool.md) answers COE action item 5 of
[the merge queue backlog](../coes/2026-11-03-merge-queue-backlog.md). The rule in force is below.
[`notes/merge-queue.md`](../merge-queue.md) holds the summary under "The queue's own settings".

A group runs about 11 jobs at once, so 5 groups need about 55 of the 60 hosted slots. The build
window and the pool are one budget: a wider window on the same pool makes every group slower.

| setting | value | what moves it |
|---|---|---|
| `max_entries_to_build` | 5 | It rises to 8 only after a measured day shows the median hosted job waiting under one minute with 5 groups building. |
| grouping | `ALLGREEN`, one entry to a group | A measured case for a larger group. The measurement of 2026-11-30, below, found none. |

Milestone 965 (gating CI rents more concurrency before it owns a runner) decides the plan upgrade
separately.

## How the queue builds and rebuilds

GitHub's merge queue builds one merge commit per entry, on a temporary branch that holds the target
branch, every entry ahead of it and the entry itself. It never builds one commit for a group:
[GitHub's merge queue documentation](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
says, under "Managing a merge queue", that "Merge limits do not combine `merge_group` builds". The
group size (`min_entries_to_merge`, `max_entries_to_merge`) decides only how many green entries
merge together.

Under `ALLGREEN` an entry leaves the queue at its build's first failed required check, and each
entry behind it that already had a build in the window is rebuilt on the new stack (the docs'
"Failing CI" example). The entries ahead of it are untouched. That holds at any group size, so a
larger group does not make a red entry cost more rebuilds, and it does not save any either. In
nifeos/nife's merge-group runs a removal follows the first required failure by about 20 seconds,
and a failed or superseded build is not cancelled: 22 of 25 superseded builds in the window below
ran to completion.

With "Only merge non-failing pull requests" off (`HEADGREEN`), a failing entry may merge inside a
group whose last entry passed. That merges a commit whose own build was red into `main`.

## The measure the window reads

`ci-job-waits.svg` in [project-metrics.md](../project-metrics.md) charts the weekly median wait of a
hosted merge-group job, creation to start, against the one-minute line. The share of jobs that
waited over five minutes sits beside it in `notes/project-metrics/ci-job-waits.csv`.

## The measurement of 2026-11-19 (UTC)

The queue merged 68 pull requests and removed 2 entries without merging them, one by hand and one
for a failed check. The median from a pull request's last entry to its merge was 15 minutes, and the
p90 27 minutes. Both come from nifeos/nife's pull request timelines (GitHub's
`AddedToMergeQueueEvent` to `MergedEvent`), for the pull requests merged that UTC day. Recent
merge-group runs took 10 to 15 minutes. The weekly CI build, first job start to last job end, had a
median of 19.0 minutes and a p90 of 34.0 in 2026W47.

## The measurement of 2026-11-30 (UTC): group size stays one

Settings stay as they are: one entry to a group, under `ALLGREEN`. A larger
`min_entries_to_merge` only holds green entries back until enough are ready, and `HEADGREEN` lets
red commits into `main` for a gain that rests on an unconfirmed reading of the docs.

The window is 2026-11-26 to 2026-11-30 (UTC): 119 merges, 17 red merge-group builds and 13
removals for a failed check. Observed, the time from a pull request's last entry to its merge
(`AddedToMergeQueueEvent` to `MergedEvent`) had a median of 15.3 minutes and a p90 of 30.2.

A replay put the same entries, in their observed arrival order and with their observed build
times, through a model of the queue as described above, with merge-group jobs competing for the 60
hosted slots. Each number is the mean of 12 seeds. A seed decides which red entries were red in
their own code and which were flakes, at a share of 75% flakes; 50% and 100% move the results by
under 1.5 minutes. The replay of today's settings gives 15.6 and 29.7 minutes, within half a minute
of what was observed, which is what makes the other rows worth reading.

| setting | median (min) | p90 (min) | removals for a failed check, per day |
|---|---|---|---|
| `ALLGREEN`, one entry (in force) | 15.6 | 29.7 | 2.67 |
| `ALLGREEN`, `min_entries_to_merge` 2, wait 5 min | 20.4 | 33.0 | 2.67 |
| `ALLGREEN`, `min_entries_to_merge` 3, wait 10 min | 25.2 | 33.5 | 2.67 |
| `HEADGREEN`, `max_entries_to_merge` 2 | 15.6 | 25.0 | 2.34 |

- The median and p90 are from a pull request's entry to its merge, per entry.
- Each step in `min_entries_to_merge` adds about 5 minutes to the median: the wait for a partner,
  since the builds are the same builds. The removals do not move, and neither does contention for
  runners (the peak of merge-group jobs reaches the 60-slot limit in every row).
- `HEADGREEN` with a maximum of 2 cuts the p90 by about 5 minutes only under the docs' most
  favorable reading: that a red entry stays in the queue while one behind it in its group is still
  building, and merges if that one turns green. The docs do not say so, and a red build's commit
  then lands on `main`.
