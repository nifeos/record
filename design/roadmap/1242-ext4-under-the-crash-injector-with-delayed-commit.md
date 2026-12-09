---
status: NOT-STARTED
raised: 2026-12-10
milestone_dependencies: 997, 1238
decision_dependencies: 34, 331
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1242. ext4 under the crash injector with delayed commit

*(The number, title and slug are provisional.)*

Step 5 of journey 11. Milestone 997 swept power cuts, torn writes and dropped writes through
`rsext4` with a commit before every reply. This milestone reruns those sweeps with commits grouped
over 5 seconds, as §331 (when the ext4 server commits its journal) rules.

The sweeps must cover data blocks, not only metadata. A file's data block, or a block freed and
reused, may reach the device before the commit that names it. Under `data=ordered` that order is
what keeps a reader from seeing another file's old bytes, and ext4 refuses `journal_async_commit`
with `data=ordered` because that option breaks it. The sweeps check that after every cut the
volume replays to a commit and no file names a block whose contents belong to another file.

What drives it: delayed commit widens the window in which the device holds blocks no commit yet
justifies.

Reuse: milestone 997's harness, milestone 37's injector and outcome classes, and e2fsprogs as the
oracle under §136.

## Done when

The three sweeps pass with delayed commit, including the data-block and reused-block cases, and
`e2fsck -fn` reports no error after any of them.

## Index row

Milestone 997's crash sweeps pass with the ext4 server's commits grouped over 5 seconds, data and
reused blocks included.
