---
status: PARTIAL
promoted_from: the-owned-runner-image-passes-the-strict-canary
raised: 2026-11-05
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1046. The owned runner image passes the strict canary

Raised by lane/record-follow-on-items, which gathered the follow-on work of the owned-runner lanes.
The work is on the owned hosts, which the maintainers
who operate the pool change off-tree; nothing in this repository changes until the last item.

Reuse: the canary's strict image checks and dry run (`.github/workflows/owned-runner-canary.yml`,
`helpers/owned-image-probe.sh`) are the acceptance test, unchanged. No new tool.

## Background

[notes/owned-runners.md](../../notes/owned-runners.md) keeps `NIFE_RUNNER_OWNED` false until two
conditions hold. The first is the image: the strict canary and the dry run are both green on the
pool in one run, with no `FINDING` line. The proxy refuses nothing in that run but the runner's
own background requests to two named hosts. The second is capacity: evidence shows the pool can
carry the routed jobs at queue load ("Capacity at queue load", below). Each item below says whether
public run data shows it met, and what an open item still needs.

Ruled 2026-11-29 (UTC): the variable stays false until the pool meets the capacity condition as
well as the image condition.

The evidence run is the push run 42934754693 of `.github/workflows/owned-runner-canary.yml`. Its
`canary-owned` and `canary-owned-dry-run` jobs are green, with no `FINDING` line, and the other
green canary runs on the pool show the same probe output. A canary run that fails now shows a
runner that lost contact with GitHub or a probe that a host outage cut short, not an image finding.

## The work

1. The runner's work folder is `/home/runner/work`, the hosted layout. Met: the dry run prints
   `workspace: /home/runner/work/nife/nife`, and its QEMU cache restores there.
2. apt carries an `Acquire::http::Proxy` and `Acquire::https::Proxy` setting for the pool's proxy,
   and `sudo` keeps the proxy variables (`Defaults env_keep`). Met: the `apt-proxy` probe prints
   an apt proxy setting and `sudo keeps http_proxy`, and the dry run's `apt-get update` succeeds
   through the proxy. The probe prints only the first setting, so the run does not show the
   `https` setting by itself.
3. The proxy's allowlist holds the two hosts pip fetches from, `pypi.org` and
   `files.pythonhosted.org`. Met: the `pip` probe downloads `wheel` and `qemu.qmp` through the
   proxy.
4. The image carries a Rust toolchain manager under a system path such as `/opt/rust`, put on
   `PATH` for every job through the runner's `.env` file, so a workflow edit cannot remove it. Met:
   the `tools` probe finds `rustup` and `cargo` in `/opt/rust/cargo/bin`, and no workflow, helper
   or script in the tree puts that directory on `PATH`.
5. The image preinstalls the packages `script/ci-qemu` and `script/bootstrap` install, so a job
   spends no time on them and fetches nothing the proxy must allow for them. Met: in push run
   46232898016 the `packages` probe of `canary-owned` (job 141252447451) prints
   `packages: 17 checked, 0 missing`, with no `FINDING` line. The probe checks with `dpkg-query`
   each of the 17 distinct packages in `helpers/apt-packages.txt`, the list both scripts install
   from, and each missing one is a `FINDING` line that fails the job. The other green canary runs
   on the pool that day print the same line. None of the groups is a QEMU: the image needs no apt
   QEMU, because `script/ci-qemu` builds the pin.
6. Once the pool meets both conditions in notes/owned-runners.md, a maintainer sets the variable
   as that note says. Open: push run 46232898016 meets the image condition (Done when, below).
   The capacity condition is not met, and its evidence waits on the open choices below.

## Capacity at queue load

The routed jobs are the three stage 1 jobs: `swish-check-x86_64`, `crate-probes` and `bench`.
Before item 6, evidence must show the pool can carry them at queue load. The evidence has two parts:

- the measured duration of each routed job on an owned slot; and
- a replay of the merge-group runs, with the routed jobs placed on the owned slots, whose p90 run
  wall stays within a stated margin of the all-hosted p90.

### The measurement

A replay of the 812 merge-group runs of the 14 days before the ruling put the three routed jobs on
4 owned slots, first-come first-served, at 1.4 times the hosted duration. The 1.4 is the slowdown
measured for Kani on an owned slot.

| Model | Owned job wait, p90 | Runs made longer | Run wall, median | Run wall, p90 |
|---|---|---|---|---|
| All hosted (as today) | n/a | n/a | 15.9 min | 38.3 min |
| 4 slots, same speed as hosted | 23 min | 12% | 16.2 min | 41.9 min |
| 4 slots, 1.4 times slower | 126 min | 54% | 20.4 min | 140 min |
| 5 slots, 1.4 times slower | 30 min | 36% | 18.3 min | 50.9 min |

On backlog days the three jobs alone need about 5 slots running all day, against a queue that
builds 5 entries at once.

What the replay does not show:

- It leaves out push runs and canary load.
- It ignores how a slower queue starts fewer entries.
- The 1.4 figure comes from Kani, not from these three jobs.

### Open choices for the architect

- The margin: how far the replayed p90 run wall may sit above the all-hosted p90.
- The slot count the pool provides for the routed jobs.
- Which jobs to route: all three stage 1 jobs or a subset.

## Done when

- A canary run on the pool shows both owned probe jobs green, with no `FINDING` line, and the proxy
  refusal log shows no refusal for that run except the runner's own background requests to the two
  hosts notes/owned-runners.md names. Met by push run 46232898016. Its `canary-owned` and
  `canary-owned-dry-run` jobs are green with no `FINDING` line. The maintainers who run the pool
  checked the proxy's log for that run off-tree: it refused only the runner's two allowed
  background requests, one to each named host.
- Evidence shows the pool can carry the routed jobs at queue load: a measurement gives each routed
  job's owned-slot duration, and a replay with those durations keeps the p90 run wall within the margin
  the architect sets ("Capacity at queue load", above). Open.
- notes/owned-runners.md's description of the image states the work folder, the toolchain and the
  preinstalled packages. Met: the note states all three.

## Follow-on

- **Outstanding.** Two pieces remain: the capacity evidence, which waits on the open choices
  above, and then item 6, the switch.

## Index row

The owned runner image passes the strict canary and the dry run; the switch stays off until evidence shows the pool can carry the routed jobs at queue load. Open: the capacity evidence and the switch.
