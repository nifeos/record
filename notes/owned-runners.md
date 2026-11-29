# Owned runners: retired, and what a rebuild must hold

*Name: provisional, minted 2026-11-03 (UTC) by lane/owned-runners-canary.*

COE action item: notes/coes/2026-11-03-merge-queue-backlog.md, action 3.

The organization runs no CI on hardware it owns. Every nife job runs on GitHub-hosted runners, and
no workflow names an owned label. The project retired its owned runner pool on 2026-11-29 (UTC).
The maintainers keep the pool's host-side recipe off-tree, so they can rebuild it.
[Milestone 1046 (the owned runner image passes the strict canary)](../design/roadmap/1046-the-owned-runner-image-passes-the-strict-canary.md)
holds the measurement behind the retirement and the condition for revisiting it. nifeos/nife's
`lint/removed.tsv` lists the tree files that served the pool (the canary workflow, its image probes
and the routing lint), each with the last commit that held it.

A rebuilt pool keeps the rules below, which are what made the pool safe to run.

## Admission

The host admits exactly two kinds of job: `merge_group` on a ref under `gh-readonly-queue/main/`,
and `push` to `main`. It turns away `pull_request` and `workflow_dispatch` jobs at the door.

## Forks

Unreviewed fork code never runs on owned infrastructure, the ruling that milestone 965 (gating CI
rents more concurrency before it owns a runner) records. A merge group runs each pull request's own
code, its workflow files included, so nobody arms or enqueues a fork's pull request while owned
runners serve the queue. A member pushes the reviewed commits to a branch in nifeos/nife instead.

## Routing

A job that can run on a pull request picks the pool only on the two admitted events, so no job
waits for a runner that will refuse it. The form is one expression per job:

```yaml
runs-on: ${{ vars.NIFE_RUNNER_OWNED == 'true' && (github.event_name == 'merge_group' || github.event_name == 'push') && 'nife-owned-x86_64' || 'ubuntu-26.04' }}
```

## Slots

Each job gets a fresh rootless container, just-in-time and ephemeral, with 4 vCPUs, 16 GiB of
memory, `/dev/kvm`, a 50 GB volume and a 90-minute limit. The image is Ubuntu 26.04 with the work
folder at `/home/runner/work`, the hosted layout. It preinstalls the packages of
`helpers/apt-packages.txt` and puts a Rust toolchain manager on a system path.

## Egress

Every request goes through an allowlist proxy. During "Set up job" the runner's worker asks for
`pkg.github.com` and `copilot-proxy.githubusercontent.com` as a connectivity check (`InitializeJob`
in the runner's `src/Runner.Worker/JobExtension.cs`). No job needs either host, so both stay off the
allowlist, and a refusal of either is no finding.

## On any runner

No job in a `pull_request_target` or `workflow_run` workflow names a pull request's head.
`helpers/pull_request_head_check.py` in nifeos/nife checks that, and it stays whether or not a pool
exists.
