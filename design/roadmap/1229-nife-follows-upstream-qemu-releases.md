---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1229. nife follows upstream QEMU releases

*(The number, title and slug are provisional. The branch that wrote this block is
`milestone/1229-nife-follows-upstream-qemu-releases`.)*

Raised 2026-12-04 (UTC). nife runs exactly one QEMU, and nothing moves it. At
nifeos/nife@94fb8c082e:

- `.qemu-version` pins 11.1.2. download.qemu.org has 11.1.4 as the newest stable release, and
  11.2.0 at rc2.
- `script/ci-qemu` builds the pinned release from source, on Linux and macOS alike, and every CI job
  that boots a kernel caches that build under a key of `hashFiles('.qemu-version')`. `script/qemu-check`
  refuses any other version, §322 (the QEMU bootstrap is the one QEMU check), because the icount
  floors in `bench/baseline-*.txt` count guest instructions under one emulator. Each floor's
  `# qemu:` line names it, and `cargo xtask bench --check` fails a run on any other.
- `.github/workflows/toolchain-bump.yml` moves only the Rust nightly. Its `restamp` job builds one
  tree under both nightlies on one runner. It carries a floor across only when every row moved less
  than 0.5%, and less than 2% since the last `--save` (milestone 598 (a nightly bump restamps the
  floors it proves it did not move)). Otherwise the bump stays red, and a person re-records the
  floor with `script/bench --save --why`.
- A Homebrew QEMU on a Mac drifts ahead of the pin, so a lane there runs `script/ci-qemu`'s build.

## What it builds

- `script/qemu-bump`: finds the newest stable release on download.qemu.org that is newer than the
  pin. A release candidate never qualifies. It writes the version to `.qemu-version`.
- A scheduled workflow, `.github/workflows/qemu-bump.yml`, that runs it and opens or updates one pull
  request on a fixed branch, never a push to `main`. CI on that pull request builds the new QEMU
  through the cache key and runs every gate on it.
- A QEMU term for `--restamp`. The kernel binary is the same under both emulators, so the A/B runs
  one build under the pinned QEMU and the new one on one runner. Under the same two bounds, which a
  QEMU restamp counts in the same cumulative ledger as a nightly one, it rewrites only the
  `# qemu:` line and adds a `# why:` line. It never writes a floor number.
- The pull request body carries the restamp table. When a floor cannot be carried, the body names
  that floor and the command a person runs, and the branch stays red until a person re-records it.
- A pull request title that marks a minor-version move (11.1 to 11.2) as one, since a minor
  release can change device models.
- A loud failure. When the download or the build fails, the workflow goes red and
  opens a draft pull request titled for the breakage, as `toolchain-bump.yml` does when its overlay
  does not build.

Nothing merges past the usual gates.

## Scope

Stable releases only, on the hosts `script/ci-qemu` already builds for. Homebrew is out: a Mac lane
keeps using the cache build. Moving QEMU's configure flags or device set is out.

Start this once a measurement explains the x86_64 icount drift. call_reply and broker_rtt rose 2.3% in the
2026-12-03 (UTC) re-record on `main` and 2.6% in the 2026-12-04 one on nifeos/nife#4539, and nobody
has found the cause. A QEMU move in that window would mix an emulator term into a drift nobody has
attributed. That measurement has no milestone number, so `milestone_dependencies` cannot name it,
and `script/roadmap --ready` offers this block before it is startable.

Reuse: `toolchain-bump.yml`'s propose, restamp and pull-request steps, `xtask/src/restamp.rs`, and
`script/ci-qemu`'s build and prefix. No new dependency.

## Done when

- The workflow has opened at least one real QEMU bump pull request, and that pull request merged.
- A falsification breaks the download and then the build, and the workflow goes red and opens the
  breakage draft each time, rather than staying silent.

*Name: provisional (milestone 1229: `script/qemu-bump` and `.github/workflows/qemu-bump.yml`). The
lane that builds them writes a `# Name: provisional` block in `script/qemu-bump`'s header, where
`script/names --unratified` finds it.*

## Index row

nife pins one QEMU because its icount floors count instructions under one emulator, and nothing
moves the pin. This milestone adds a scheduled job that proposes each new stable QEMU by pull
request, carries the floors across when it proves the emulator did not move them, and names the
floors a person must re-record when it did.
