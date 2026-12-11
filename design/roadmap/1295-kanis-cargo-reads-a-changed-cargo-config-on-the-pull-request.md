---
status: NOT-STARTED
raised: 2026-11-30
promoted_from: kanis-cargo-reads-a-changed-cargo-config-on-the-pull-request
milestone_dependencies: 1118
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1295. Kani's cargo reads a changed cargo configuration on the pull request

Raised 2026-11-30 (UTC) by lane `milestone/1193-reproducible-shipped-artifacts` (nifeos/nife#4259),
after the merge queue ejected it.

Reuse: verify.yml's draft gate and `helpers/harness_change.py`, which already decide on a pull
request whether the proofs run; the Kani install every prove job already makes. No new dependency.

Name: provisional. Every new name below is the lane's, not a ruling.

## The problem

Milestone 1118 (the prove shards run on a pull request that changes a harness) runs the Kani jobs
on a pull request only when a harness, a falsification patch or `script/verify` changes. Every
other change meets Kani first in the merge group.

Kani does not use the tree's toolchain. It drives the nightly its own release pins, and on
2026-11-30 those were cargo 1.100 (Kani 0.68.0) and cargo 1.93 (the riscv64 row's Kani 0.67.0).
Both are older than the tree's cargo. Both read the workspace's `.cargo/config.toml`, the
`rust-toolchain.toml` that selects the tree's toolchain, and every `Cargo.toml` before they prove
anything. A key the tree's cargo accepts and an older one refuses stops every proof job.

That happened to nifeos/nife#4259. It set `[profile.release] trim-paths` in `.cargo/config.toml`,
stable on the tree's cargo. Its pull request ran no proofs, since no harness changed. Merge-group
run 46521348512 then failed in every Kani job with "feature `trim-paths` is required ... not
stabilized in this version of Cargo", and the queue ejected the entry. The same command under
each pinned cargo would have failed on the pull request in seconds.

## The work

1. When a pull request changes `.cargo/config.toml`, `rust-toolchain.toml` or any `Cargo.toml`,
   verify.yml runs a provisionally named `kani cargo parse` step. It installs each Kani the tree
   pins, as the prove jobs do, and runs `cargo metadata --format-version 1 --no-deps` at the
   workspace root under each one's cargo. A refusal fails the pull request and prints that cargo's
   error.
2. The step reads the set of pinned Kanis from where the tree already pins them (`.kani-version` and the
   riscv64 patch's file name), never restated, so a Kani bump changes the step with no edit.
3. The step does not set `harness=true`. It parses; it does not prove, so the full proofs stay in
   the queue as milestone 1118 ruled.
4. The same change removes the BUGS entry #4259 adds to the header of `helpers/harness_change.py`
   ("Nor does a change to a file every Kani cargo parses").

## Done when

- A pull request that puts `[profile.release] trim-paths = "all"` back in `.cargo/config.toml`
  fails the new step on the pull request, and the milestone cites that run.
- A pull request that changes none of the three files skips the step.
- The BUGS entry in `helpers/harness_change.py` is gone.

## Index row

Every pinned Kani's cargo parses a changed cargo configuration or manifest before it can reach the merge queue.
