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

Step 5 of journey 11. Milestone 997 (ext4 through rsext4, under milestone 37's crash injector)
swept power cuts, torn writes and dropped writes through `rsext4`. Each reply then followed a
commit. This milestone reruns those sweeps with commits grouped over 5 seconds, as §331 (when the
ext4 server commits its journal) rules.

The sweeps must cover data blocks, not only metadata. Under `data=ordered` a file's new data
reaches the device before the commit that names it. That order is safe for a fresh block. A block
freed and then reused is different. Its new contents can reach the device before the commit that
frees it from its old file. A cut in that window replays to a volume whose old file holds the new
file's bytes. ext4 refuses `journal_async_commit` with `data=ordered` to protect this order. The
sweeps check that every cut replays to a commit. They also check that no file holds bytes another
file wrote.

What drives it: delayed commit widens the window in which the device holds blocks that no commit
yet justifies.

Reuse: milestone 997's harness and the injector and outcome classes of milestone 37 (prove
RedoxFS's crash consistency). e2fsprogs is the oracle under §136 (a mature foreign implementation
earns its place as an oracle, not as a dependency).

## Done when

The three sweeps pass with delayed commit, including the data-block and reused-block cases.
`e2fsck -fn` reports no error after any of them.

## Index row

Milestone 997's crash sweeps pass with the ext4 server's commits grouped over 5 seconds, data and
reused blocks included.
