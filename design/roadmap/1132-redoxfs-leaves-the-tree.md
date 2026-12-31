---
status: PARTIAL
raised: 2026-11-26
delivered_by: nifeos/nife#5352, nifeos/nife#5540, nifeos/nife#5551
milestone_dependencies: 1131
decision_dependencies: 34
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1132. RedoxFS leaves the tree

*(The number, the title and the slug are provisional.)*

Raised 2026-11-26 (UTC) by lane `lane/journey-6-ext4-root-filesystem`, writing journey 6 (boot a
nife image whose launch volume is ext4, and read it from Linux). §34 (ext4 is the primary
filesystem and the launch store) says RedoxFS leaves through a milestone of its own, minted from
the inventory of milestone 982 (Retire RedoxFS once a launch store proves itself). This is that
milestone.

## What it removes

Milestone 982 holds the inventory, and this block does not copy it. In short: the vendored RedoxFS
and its patches, `redoxfs_server/`, `tools/redoxfs_host/`, the `redoxfs` package, its fuzz target,
the RedoxFS helpers in `xtask/src/disk.rs`, and the notes and decisions that describe RedoxFS as
current. Each helper either gets an ext4 twin or goes. The two RedoxFS holds in
`.github/dependabot.yml` go too: the `ignore` list of the `/fuzz` entry, and the whole entry for
`/redoxfs_server` and `/tools/redoxfs_host`.

The crash harness must get its twin. Milestone 37 (Prove RedoxFS's crash consistency) built the
injector, and milestone 997 (ext4 through rsext4, under milestone 37's crash injector) puts
`rsext4` behind it. The sweeps keep running on ext4 after RedoxFS goes.

The kernel benchmark in `kernel/src/bench/filesystem.rs` runs through `ext4_server` since the
cut-over, so milestone 38 (filesystem throughput) keeps a live instrument.

## What it waits on

Milestone 1131 (ext4 becomes the launch store), so nothing still boots from RedoxFS. The cut-over
and the removal are two steps (ruled 2026-12-01 (UTC)). After the cut-over, RedoxFS stays in the
tree, built and tested but not booted. The removal lands once all three of these hold, with no
long soak:

- the ext4 boot is green in the merge queue and in the weekly runs on aarch64, riscv64 and x86_64.
  The merge queue boots it on all three. `ci.yml` has a weekly run on `main` that boots it on all
  three too (nifeos/nife#5352), and the first green one, run 52288959686, shows the weekly half;
- the ext4 twins of the two RedoxFS crash-check helpers in `xtask/src/disk.rs` have landed: they
  did, in nifeos/nife#4615;
- the filesystem benchmark in `kernel/src/bench/filesystem.rs` runs through `ext4_server`: it does,
  since nifeos/nife#4589.

The adoption ruling of 2026-12-04 (UTC) (nifeos/record#420) added one more: measure throughput
beside Linux first. Milestone 1133 (filesystem operations on one ext4 volume) measured it on
2026-12-09.

Provisional, a two-way door (2026-12-25 UTC): what is left of milestone 1131 does not hold the
removal. Of its items only A′ (a clean volume after a restart: nifeos/ext4#37, and nife's pin of it,
nifeos/nife#5319) comes first, because it changes how a restart leaves the volume, and nife now has
it. The checks of items 4 and 5 have landed (nifeos/nife#5318 and nifeos/nife#5335). Of item 4, only
basalt's pin remains, and it needs nothing from RedoxFS.

The work is nifeos/nife#5302.

The conditions hold and the work has landed in four parts: nifeos/nife#5352 (the weekly run),
nifeos/nife#5540 (the system tests and the kernel on ext4 alone) and nifeos/nife#5551 (the server,
host tool, package and fuzz target). The fourth is nifeos/nife#5563 (the vendored engine and the
prose).

The `.extended-attributes` layer of §34 leaves with RedoxFS. On ext4, extended attributes are
ext4's own (ruled 2026-12-01 (UTC)), so the layer has no twin.

Reuse: none exists. Removal reuses milestone 982's inventory, and each twin reuses the ext4 side
of milestones 190 and 997.

## Done when

No file in nifeos/nife builds, vendors or tests RedoxFS. The crash sweeps, the filesystem
benchmark and every test that used a RedoxFS fixture run on ext4. The notes and the decisions that
name RedoxFS as current state the present rule.

## Follow-on

- **Done.** The weekly run of `ci.yml` on `main`, which boots ext4 on all three architectures:
  nifeos/nife#5352.
- **Done.** The system tests and the kernel on ext4 alone: nifeos/nife#5354 (nifeos/nife#5540).
- **Done.** The server, host tool, package and fuzz target: nifeos/nife#5355 (nifeos/nife#5551).
- **Outstanding.** The vendored engine and the prose: nifeos/nife#5356 (nifeos/nife#5563, in
  review). The milestone turns BUILT when it merges.

## Index row

RedoxFS leaves the tree once ext4 holds the launch store, and the crash harness and the benchmark
keep running on ext4.
