# ext4, read and write: the adoption of rsext4 and its evidence

[Milestone 190](../0190-ext4-read-write.md) adopts ext4 through `rsext4`, taken from
partsfoundry/rsext4 against §46 (thin primitives or whole subsystems)'s bar, as ruled on
nifeos/record#420. Until milestone 1132 (RedoxFS leaves the tree) removes it, RedoxFS stays built
and tested beside ext4, so the cut-over can be undone. This page records the evidence the adoption
rests on, at the commit nife pinned at the adoption: the `unsafe`, the proofs, the dependency graph
per target, the maintenance evidence, the oracle phase by phase and what an upgrade reruns.

## The pin

The evidence below was read at partsfoundry/rsext4@d65184b2, version `0.10.0-partsfoundry.1`, the
commit nife pinned at the adoption. The pin has moved since, and `ext4/rsext4_volume/Cargo.toml` in
nifeos/ext4 holds it. Every gate below passed at d65184b2: the fork's `check` and `proofs`
workflows, and nife's merge group for nifeos/nife#4519, which moved the pin there.

## `unsafe`

Every use is in `src/crc32c/` or its tests. `src/lib.rs` denies `unsafe_code` and
allows it only on the `crc32c` module, and `Cargo.toml` denies `unsafe_op_in_unsafe_fn`,
`clippy::undocumented_unsafe_blocks` and `clippy::missing_safety_doc`. `docs/unsafe-review.md`
gives each use its argument:

| where | uses | what checks each |
|---|---|---|
| `src/crc32c/x86_64.rs`, built on x86_64 | `unsafe fn crc32c_hardware` and two `asm!` blocks (`crc32`) | the caller guarantees `sse4.2` on every CPU; both operands are registers and the instruction changes no flags |
| `src/crc32c/arm64.rs`, built on little-endian aarch64 | `unsafe fn crc32c_hardware`, and nine blocks inside it: five aligned reads and four pointer steps | the caller guarantees the CRC instructions; each read stays inside the slice and is aligned, argued block by block |
| `src/crc32c/crc32c.rs` | `unsafe fn enable_hardware_crc32c`, and its one call site of `crc32c_hardware` | the environment that sets the flag guarantees the instructions on every CPU, which is the contract of both hardware functions |
| `src/crc32c/crc32c.rs`, test modules | four: two hardware calls, an `extern` block and `sched_setaffinity` | each test detects the feature first, or pins its thread to one CPU before asking `cpuid` |
| `tests/` | two calls of `enable_hardware_crc32c` | one binary computes no checksum after the call; the other detects the feature first |

On riscv64 the library compiles only `enable_hardware_crc32c`, whose flag nothing reads there: the
table path runs.

## Proofs

Eight Kani harnesses run in the fork's `proofs` workflow, each with a falsification patch. Decoding
a superblock, a group descriptor, an extent record or node, or a directory entry reads only inside
its slice, for every input up to a stated bound. A directory block walk ends inside its block. The
software CRC32C and its tables equal the bitwise definition.

## Dependencies

`cargo tree -e normal` gives the same graph on `x86_64-unknown-none`,
`aarch64-unknown-none-softfloat` and `riscv64gc-unknown-none-elf`. The lockfiles of the rsext4
workspaces and the test image (`tools/ext4_oracle` and `tools/ext4_server_program`) agree:
`bitflags` 2.13.2, `spinning_top` 0.4.0 over `lock_api` 0.5.0 and `scopeguard` 1.2.0, and
`thiserror` 2.0.21 with its derive macro. Each is the newest release of its crate. nife's main
`Cargo.lock` has `lock_api` 0.4.14 and `thiserror` 2.0.19 instead. `spinning_top` and `lock_api`
0.5.0 are new to nife's shipped graphs. The test image's server program also links `talc`, whose
`lock_api` is 0.4. So that one graph holds two versions of `lock_api`. Since the cut-over of
milestone 1131 (ext4 becomes the launch store), nifeos/nife@0192164465, the image boots that
program, the shipped `Cargo.lock` holds `talc`'s `lock_api` 0.4.14 beside `rsext4`'s 0.5.0, and
`deny.toml` states the exception as a shipped graph's. The fork is a git dependency in
the partsfoundry organization, pinned by `rev`, which §305 (git dependencies on `nifeos` and
`partsfoundry` only, pinned to a landed commit) allows.

## Maintained

Partly met. Upstream `tgoskits` is not archived, no RustSec or GitHub advisory names the crate, and
`fs/rsext4` took 42 commits over its last three months. Of those, 21 are the fork's own
submissions and 3 are release bot commits, so upstream's own work is 18 commits by four people.
§46's fourth condition asks whether upstream releases fixes, and it has released nothing since
0.9.2: every fix upstream merged after that release reaches a user only through a git
dependency. partsfoundry/rsext4 merges upstream `dev` through its `upstream sync` workflow.

## What the fork carries

The fork is a staging point that empties: each fix goes upstream, and once upstream releases them
nife takes `rsext4` from crates.io and the fork is archived. §305 rules out a git dependency on
`tgoskits`, so a release is the only way out. The fork carries more than upstream has seen. At
the pin it holds 14 merged pull requests with no `tgoskits` counterpart, 13 fixes and one test: partsfoundry/rsext4#146, partsfoundry/rsext4#148, partsfoundry/rsext4#150, partsfoundry/rsext4#155, partsfoundry/rsext4#156, partsfoundry/rsext4#157, partsfoundry/rsext4#163, partsfoundry/rsext4#164, partsfoundry/rsext4#165, partsfoundry/rsext4#168, partsfoundry/rsext4#171,
partsfoundry/rsext4#172, partsfoundry/rsext4#173 and partsfoundry/rsext4#174. They cover freed-block reuse, extent splits and holes, truncation, journal
credits and the end-of-file tail. Upstream has two of the fork's pull requests open, `tgoskits`
#2845 (a shrink's commit order) and #3124 (a test harness change).

## Known faults

Two faults stand at the pin, and the adoption takes them as they are:

- Between commits, the journal protects nothing. `ext4_server` sets a five-second deadline, but
  the test image's loop holds no timer, so idle loss has no bound (0190's BUGS).
- `rsext4` is silently wrong at 51 lying-device points, all dropped or torn file data. The ruling on
  nifeos/nife#4190 accepts 51 of 236 as meeting the bar, as milestone 997 (ext4 through rsext4 under
  the crash injector) records; at the pin the sweep has 238 points and the same 51 wrong.

## Prior art

§34 (ext4 is the primary filesystem and the launch store) names Fuchsia, which moved devices from minfs to Fxfs in
place once Fxfs had proven itself: the shape this swap takes. The strongest BSD example verified
here is FreeBSD 13.0, whose release notes say its ZFS implementation is now provided by OpenZFS. It
moved from a port of its own to the shared upstream, the end state this fork aims for, and like
`rsext4` it is a whole filesystem taken from another system.

## The oracle, phase by phase

From that merge group. A blank cell is a phase that runs on x86_64 only.

| phase | aarch64 | riscv64 | x86_64 |
|---|---|---|---|
| read, `rsext4` against `debugfs`: 16 outcomes, 11 equal and 5 refused as recorded | as recorded | as recorded | as recorded |
| read through `ext4_server`: 8 outcomes, 7 equal and 1 refused | as recorded | as recorded | as recorded |
| Linux as a second reader: 16 outcomes | | | as recorded |
| write, 16 cases: 64 outcomes, `e2fsck -fn` and `debugfs` as recorded | as recorded | as recorded | as recorded |
| write through `ext4_server`: 64 outcomes | as recorded | as recorded | as recorded |
| borg round trip at 512 and 4,096-byte sectors | passes | passes | passes |
| `ext4_server` under QEMU: 33 script lines, then `e2fsck -fn` and `borg check` | passes | passes | passes |
| power cut, 119 points | | | all recover |
| torn write, 476 points | | | all recover |
| reordering, 340 points | | | all recover |
| lying device, 238 points at the pin | | | 51 silently wrong; the ruling accepted 51 of 236 |

The refused reads are an `inline_data` image and 1 KiB and 2 KiB blocks on a 4,096-byte-sector
device, listed in [the milestone's `BUGS`](../0190-ext4-read-write.md#bugs). Every write leaves a
volume `debugfs` reads equal. Eight of each 64 have `e2fsck` suggest a narrower or shorter extent
tree, with exit 0, and through `ext4_server` eight more stop where the contract refuses the
operation.

## Upgradable

§81 (a dependency stays upgradable) holds. The fork tracks upstream `dev` by merge, never by
rewrite, and carries a fix only until upstream releases it. An upgrade is one `rev` in three
manifests and their lockfiles. That diff is in the scope of `ext4-read-oracle`, so the merge group
reruns every phase above on all three architectures. It also runs `ext4-server-qemu` on each, and
the fuzz rotation over the fork's eight targets and the server's two. The fork's own gates, Kani
included, pass before its `main` moves.
