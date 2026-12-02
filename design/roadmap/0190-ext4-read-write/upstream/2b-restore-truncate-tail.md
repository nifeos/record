# Upstream item 2b: restore the zeroed tail when a truncate fails

Appendix to [milestone 190](../../0190-ext4-read-write.md), upstream item 2, second of its two
submissions (bug 2's lost tail). Name provisional.

Both submissions are upstream, each with the title and Chinese body below: the Issue as
[rcore-os/tgoskits#2828](https://github.com/rcore-os/tgoskits/issues/2828) and the pull request as
[rcore-os/tgoskits#2829](https://github.com/rcore-os/tgoskits/pull/2829). The patch beside this
file is the pull request's first commit; later commits extend the fix to the restarted shrink and to
pending shrinks, and the body below is the one the pull request carries now. The Issue names item
2a's Issue.

- Repository and branch: `rcore-os/tgoskits`, `dev`.
- Base commit: `0353572d1`, the one [every draft shares](README.md#what-every-draft-shares).
- The change: [`2b-restore-truncate-tail.patch`](2b-restore-truncate-tail.patch), one commit, `git
  format-patch` output. It applies to the base alone, but [item 2a](2a-free-empty-extent-index.md)
  adds its test at the same place in `fs/rsext4/tests/file_operations.rs`, and the two patches
  conflict there. So 2b went upstream after 2a, on its own branch from the base, and rebases on 2a
  once 2a lands; the Issue body says so.
- Issue settings: label `bug`, Type `Bug`, and the
  [shared rest](README.md#what-every-draft-shares).

## Issue (filed)

### Title

```
rsext4: a failed truncate leaves the file's tail zeroed
```

### Body (Chinese, as filed)

```markdown
## 当前问题

`truncate` 缩小文件失败时，文件内容被改动。缩小操作先把保留下来的末尾块中新文件末尾之后的字节清零，
再提交元数据事务。事务失败时元数据回滚，文件保持原来的大小，但被清零的字节不在回滚范围内，
因此一次失败的 truncate 会丢失从新文件末尾到该块末尾的数据，而调用方看到的是“操作失败、文件未变”。

- 代码版本：`dev` 分支 `6e80b940d`；crates.io 上的 rsext4 0.9.2 同样复现。
- 环境：x86_64 Linux 宿主，`rust-toolchain.toml` 指定的 nightly，`cargo test -p rsext4 --features host-test`
  使用的、可以在指定扇区注入写入失败的内存块设备。
- 复现步骤：创建一个两块长、内容非零的文件并卸载提交；关闭日志后让 inode 表所在扇区的写入失败；
  调用 `truncate` 缩小到 100 字节，然后重新读取文件。
- 实际结果：`truncate` 返回 `Io`，文件长度不变，但从第 100 个字节到第一个块末尾全部变成 0。
  期望结果：`truncate` 返回 `Io`，文件的每个字节都与原来相同。

## 修改方案

交付范围：清零时保存被替换的字节，单事务提交失败时把它们写回。具体为在 `fs/rsext4/src/file/io/zero.rs` 中新增
`zero_mapped_inode_tail_with_undo`，返回记录原字节的 `ZeroedTail`；`fs/rsext4/src/file/io/resize.rs` 的盘区路径和
传统间接块路径在单事务提交失败时，通过 `restore_tail_on_error` 把这些字节写回数据块缓存。原来的
`zero_mapped_inode_tail` 保留为不需要撤销的调用方的包装。

理由：保留“先清零再解除映射”的顺序，用撤销副本实现原子性，而不是改成提交之后再清零。ext4 格式文档
（4.1 Index Nodes、4.2 The Contents of inode.i_block）只描述磁盘上的字段，没有规定截断各步骤的顺序，`e2fsck` 也不检查文件末尾之后的字节。
因此这个顺序的依据是原有注释给出的理由：损坏的隐藏分支在修改任何数据之前就在预检阶段失败，改成提交之后再清零会失去这一点。
Linux 的 `ext4_truncate`（`fs/ext4/inode.c`）同样在 `ext4_ext_truncate` 之前清零末尾，这里只作为实现上的参照。代价是每次缩小多复制最多一个块的字节。

不包含：需要重新启动、分多个事务提交的缩小。较早的事务可能已经持久化，文件大小已经变化，恢复旧字节反而会把已经超出文件末尾的数据写回，
所以这条路径保持原有行为，代码中加注释说明。深度为 2 的盘区树缩小失败（`extent:empty_index`）是另一个 Issue。

依赖与兼容性：无新依赖，不改变磁盘格式和公开接口。合入顺序：`extent:empty_index` 的修复（#2826）与本任务在 `fs/rsext4/tests/file_operations.rs` 的同一位置新增测试，本任务的 PR 在它之后提交，并在它合入后变基到其上。负责人：@calef。期望季度：2026Q4。

## 测试验证

验收条件：在 `fs/rsext4/tests/file_operations.rs` 新增一个测试，按上面的步骤让盘区文件的 truncate 在写 inode 时失败，
要求返回 `Io`，并且文件的每个字节都与原来相同。去掉修复时该测试在第 100 个字节处发现差异，加上修复后通过。
`cargo xtask clippy --package rsext4`、`cargo fmt` 与 `cargo xtask test --since <基准>` 中的 rsext4 测试通过。
```

### Body (English rendering, for review)

```markdown
## Current problem

A failed `truncate` changes the file's contents. The shrink first zeroes the bytes after the new
end of file in the block it keeps, then commits the metadata
transaction. When the transaction fails, the metadata rolls back and the file keeps its old size,
but the zeroed bytes are outside the rollback, so a failed truncate loses the data from the new
end of file to the end of that block, while the caller sees "the operation failed and the file is
unchanged".

- Code version: `dev` at `6e80b940d`; rsext4 0.9.2 on crates.io reproduces it too.
- Environment: an x86_64 Linux host, the nightly `rust-toolchain.toml` names, and the in-memory
  block device `cargo test -p rsext4 --features host-test` uses, which can fail writes at a
  chosen sector.
- Steps: create a two-block file of nonzero bytes and commit it with an unmount; turn the journal
  off and make writes to the inode table's sector fail; call `truncate` to shrink the file to 100
  bytes, then read the file again.
- Actual result: `truncate` returns `Io` and the length is unchanged, but every byte from byte 100
  to the end of the first block is 0. Expected: `truncate` returns `Io` and every byte of the file
  is what it was.

## Proposed change

Scope: save the bytes the zeroing replaces, and write them back when the single-transaction commit
fails. Concretely, `fs/rsext4/src/file/io/zero.rs` gains `zero_mapped_inode_tail_with_undo`, which
returns a `ZeroedTail` holding the original bytes; when the single-transaction commit fails, the
extent path and the legacy indirect-block path in `fs/rsext4/src/file/io/resize.rs` write those
bytes back into the data block cache through `restore_tail_on_error`. The original
`zero_mapped_inode_tail` stays, as a wrapper for callers that need no undo.

Reasoning: keep "zero, then detach mappings" and get atomicity from an undo copy, rather than
zeroing after the commit. The ext4 format documentation (4.1 Index Nodes and 4.2 The Contents of
inode.i_block) describes on-disk fields only and is silent on the order of a truncate's steps, and
`e2fsck` does not check the bytes past end of file. The order therefore rests on the reason the
existing comment gives: a corrupt hidden branch fails in the preflight before any data is changed,
which zeroing after the commit would lose. Linux's `ext4_truncate` (`fs/ext4/inode.c`) implements
the same order, zeroing the tail before `ext4_ext_truncate`; it is cited only as an
implementation. The cost is copying at most one block's bytes per shrink.

Out of scope: a restarted shrink, which commits in several transactions. An earlier one may
already be durable and the file's size has then changed, so restoring the old bytes would write
back data that already lies past the end of file; that path keeps its existing behavior, with a
comment in the code saying why. A depth-2 extent tree that fails to shrink
(`extent:empty_index`) is a separate Issue.

Dependencies and compatibility: no new dependency; the on-disk format and the public interface do
not change. Merge order: the `extent:empty_index` fix (#<to be filled: 2a>) adds its test at the
same place in `fs/rsext4/tests/file_operations.rs`, so this task's pull request is filed after
that one and rebased on it once it lands. Owner: @calef. Target quarter: 2026Q4.

## Test plan

Acceptance: a new test in `fs/rsext4/tests/file_operations.rs` fails an extent file's truncate at
its inode write, as above, and requires `Io` and every byte of the file to equal what it was.
Without the fix the test finds a difference at byte 100; with it the test passes.
`cargo xtask clippy --package rsext4`, `cargo fmt` and the rsext4 tests in
`cargo xtask test --since <base>` pass.
```

## Pull request (filed)

### Title

```
fix(rsext4): keep a failed shrink from losing or re-exposing the tail
```

### Body (Chinese, as it stands)

```markdown
## 当前问题

关联 Issue：Closes #2828

truncate 在事务之外原位清零保留块的尾部，所以失败的缩小可能丢失旧大小以内的字节，或让后续写入暴露已截掉的尾部。

## 修改方案

- 单事务缩小：失败时用撤销副本恢复尾部。
- 分段缩小：先提交新大小和孤儿记录再清零，与 Linux `ext4_setattr` 相同。
- `pending_shrinks`：`truncate`、扩大文件的写入和预分配先完成已发布的缩小。
- std 测试另以 `--no-default-features` 运行 rsext4。

不改变磁盘格式和接口。

## 测试验证

- `file_operations.rs`、`extent_restart.rs` 和 `pending_shrink.rs` 中的故障注入测试，去掉对应修复时都失败。
- 在 460680730（已合并 `dev` f512f7843）上，两种配置分别通过 680 个和 675 个；只有 `filesystem_growth` 的两个测试失败，在 `dev` 上同样失败。
- clippy 和 fmt 通过；无法构建 `cargo xtask`（缺少 `libudev`）。
- 单事务返回 `Ok` 之后的窗口由 #2844 跟踪，修复在 #2845。
```

### Body (English rendering, for review)

```markdown
## Current problem

Linked Issue: Closes #2828

`truncate` zeroes the tail of the retained block in place, outside the transaction, so a failed
shrink can lose bytes within the old size, or let a later write expose the truncated tail.

## Change

- Single-transaction shrink: on failure, restore the tail from an undo copy.
- Restarted shrink: commit the new size and the orphan record first, then zero, the same as Linux's
  `ext4_setattr`.
- `pending_shrinks`: `truncate`, a write that extends the file, and preallocation first complete a
  shrink already published.
- The std tests also run rsext4 with `--no-default-features`.

The on-disk format and the interfaces do not change.

## Test results

- The fault-injection tests in `file_operations.rs`, `extent_restart.rs` and `pending_shrink.rs`
  each fail when their fix is removed.
- On 460680730 (with `dev` f512f7843 merged in), the two configurations pass 680 and 675 tests respectively;
  only two `filesystem_growth` tests fail, and they fail the same way on `dev`.
- clippy and fmt pass; `cargo xtask` cannot be built (`libudev` is missing).
- The window after a single transaction returns `Ok` is tracked by #2844, with the fix in #2845.
```

## Test evidence

Before filing, the [shared rerun](README.md#what-every-draft-shares) covered this patch. Without the
fix the new test failed (`left: Some(100)`, `right: None`), and with it the test passed. `cargo
xtask clippy --package rsext4` passed its 3 checks, and `cargo fmt --check` was clean. `cargo xtask
test` failed only the shared three growth tests. The runs below are the earlier ones, on
`6e80b940d`.

Run on the base commit above with the patch applied, on an x86_64 Linux host with e2fsprogs 1.47.2.
The test ran [red, then green](README.md#what-every-draft-shares), through the `file_operations`
profile. Then `cargo xtask clippy --package rsext4` and `cargo fmt --check -p rsext4`:

```
== 2c004f2c4 with zero.rs and resize.rs from the base
thread 'file_functional_tests::failed_extent_truncate_restores_the_zeroed_tail_of_the_retained_block' panicked at fs/rsext4/tests/file_operations.rs:2050:9:
assertion `left == right` failed: a failed truncate must leave every byte of the file as it was
  left: Some(100)
 right: None
test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 49 filtered out; finished in 0.10s
== 2c004f2c4 as committed
test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 49 filtered out; finished in 0.08s
passed checks: 3, failed checks: 0, skipped checks: 0
cargo fmt --check -p rsext4: clean
```

`cargo xtask test --since 6e80b940d`, run before the last edit to this commit, which changed only
comments, selected 20 packages and exited 1. rsext4 passed 543 tests, and it and ax-fs-ng failed
only the shared growth tests. Every other selected package passed. The README says [why the growth
tests fail](README.md#what-every-draft-shares). At the base commit the same three tests fail the
same way. Without `orphan_file`, they pass:

```
== host mke2fs.conf
thread 'growth_recovers_commit_checkpoint_and_flush_interruptions' panicked at fs/rsext4/tests/filesystem_growth.rs:562:65:
thread 'growth_preserves_files_and_exposes_new_groups_to_linux' panicked at fs/rsext4/tests/filesystem_growth.rs:225:5:
test result: FAILED. 1 passed; 2 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.37s
== MKE2FS_CONFIG without orphan_file
test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 99.90s
== ax-fs-ng with MKE2FS_CONFIG without orphan_file
test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 222 filtered out; finished in 7.10s
== ax-fs-ng with the host mke2fs.conf
thread 'root::grow::tests::root_growth_preserves_other_partitions_and_ext4_contents' panicked at fs/ax-fs-ng/src/root/grow.rs:533:17:
test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 222 filtered out; finished in 0.19s
```
