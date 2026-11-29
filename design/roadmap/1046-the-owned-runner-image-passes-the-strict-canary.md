---
status: REFUSED
promoted_from: the-owned-runner-image-passes-the-strict-canary
raised: 2026-11-05
refused_by: none
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1046. The owned runner image passes the strict canary

Refused 2026-11-29 (UTC). The project retires the owned runner pool, and every nife job runs on
GitHub-hosted runners. The maintainers keep the pool's host-side recipe off-tree, so they can
rebuild it. [notes/owned-runners.md](../../notes/owned-runners.md) says what a rebuild must hold.

Raised by lane/record-follow-on-items, which gathered the follow-on work of the owned-runner lanes.

## Why

The image met its condition: a canary run on the pool had both probe jobs green with no `FINDING`
line, and the proxy refused only the runner's own background requests to its two named hosts.
Capacity decides it. A 14-day measurement of every nifeos hosted run, 2026-11-15 to 2026-11-29
(UTC), shows where the queue's time goes and what owned slots could take from it.

- The busy windows are the 60 shared hosted slots saturating: 32 stretches, 1,500 minutes in all.
  In them a required merge-group job waited a median of 8 minutes for a runner.
- In those windows required jobs hold an average of 54.6 of the 60 slots. Work that gates nothing
  holds 2.7 slots, 1.35 of them x86_64.
- Moving all non-gating x86_64 work to owned slots would save about 0.6 minutes of wait per required
  job. That is about 1 to 3 minutes per merge group, against a p90 merge-group run of 38 minutes.
- Routing gating jobs to owned slots makes the queue slower. A replay of the 812 merge-group runs of
  the same window put `swish-check-x86_64`, `crate-probes` and `bench` on 4 owned slots. Each ran at
  1.4 times its hosted duration, the slowdown measured for Kani on an owned slot.

| Model | Owned job wait, p90 | Runs made longer | Run wall, median | Run wall, p90 |
|---|---|---|---|---|
| All hosted | n/a | n/a | 15.9 min | 38.3 min |
| 4 slots, same speed as hosted | 23 min | 12% | 16.2 min | 41.9 min |
| 4 slots, 1.4 times slower | 126 min | 54% | 20.4 min | 140 min |
| 5 slots, 1.4 times slower | 30 min | 36% | 18.3 min | 50.9 min |

The pool cannot shorten a merge group in either placement: the gating work is too large for it and
the non-gating work too small to matter. The replay leaves out push runs, and it ignores how a slower
queue starts fewer entries; neither changes the direction.

The demand figures come from the Actions API's run and job records for the nifeos repositories. A
job counts as gating when a required check of a merge group or pull request names it. A job's wait
runs from creation to start, as `helpers/ci_job_times.py` in nifeos/nife counts it.

## Revisit

- **Condition.** Required jobs still wait on the hosted cap after the project acts on the trigger of
  milestone 965 (gating CI rents more concurrency before it owns a runner). A replay then shows that
  owned slots of a stated count and speed would cut the p90 merge-group run. The maintainers then
  rebuild the pool from the kept recipe, under the rules notes/owned-runners.md lists.

## Index row

Refused 2026-11-29: the owned runner pool is retired and every job runs hosted. Required jobs fill 54.6 of the 60 hosted slots in busy windows, so moving the 1.35 slots of non-gating x86_64 work saves about a minute per group. Routing gating jobs to 4 slower owned slots would push the p90 run from 38 to about 140 minutes.
