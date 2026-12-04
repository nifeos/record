---
status: PARTIAL
raised: 2026-11-26
---
# 6. Boot a nife image whose launch volume is ext4, and read it from Linux

*The slug is this lane's coinage and provisional; calef names things.*

On 2026-11-25 (UTC) the architect ruled that ext4 through `rsext4` replaces RedoxFS, and §34
(RedoxFS is the primary filesystem) records that ruling and
[why RedoxFS cannot stay](../decisions/0034-redoxfs-primary.md#what-replaces-it-and-what-will-not). nife takes `rsext4` from
partsfoundry/rsext4, a staging point that empties: each fix lands there first and goes upstream to
`rcore-os/tgoskits`, and once upstream releases them nife takes `rsext4` from crates.io and
archives the fork.

This journey tells that move from a person's side. A person builds a nife image, boots it under
QEMU on aarch64, riscv64 or x86_64, installs a package with `jig`, and shuts it down. Then they
take the image to a Linux machine. `e2fsck -fn` passes on its data partition, and a mount or
`debugfs` lists the files `jig` installed. They need no nife tool on the Linux side.

The story turns on one ruling. §46 (we take what meets our bar) lets a crate that meets its bar
enter any layer, but an architect rules on each dependency. Milestone 190 (ext4, read and write)
holds the bar as its done-when. Steps 1 to 4 meet it, and step 5 is the ruling: `rsext4` is
adopted through partsfoundry/rsext4 (nifeos/record#420), and RedoxFS leaves only after milestone
1133 measures throughput. Today only nife's host-side oracle in `tools/ext4_oracle` and a
test-only QEMU image, which never ships, link `rsext4`; step 6 puts it in a shipped image.

The volume that changes is the launch store: the writable volume the image boots into, which
takes `jig` installs and holds the installed-programs table under `activation/`. §34 keeps the
root filesystem question apart from this one, and this journey does not answer it. A read-only
measured root over a writable layer remains open there.

The table holds the critical path and nothing else.

| step | milestone | decision | what this step needs |
|---|---|---|---|
| 1 | 190 | | the fork's fixes at the commit nife pins: bugs 1 to 3 and the recovery-flag order, each with a test, every `unsafe` argued and the Kani harnesses passing; nife's oracle pin moves to a fork commit that carries the recovery-flag order |
| 2 | 190 | | the differential oracle passing in CI on aarch64, riscv64 and x86_64, with every image in the corpus |
| 3 | 190 | | fuzzing that runs: the fork's fuzz targets and `ext4_server`'s in nife's rotation, with no open finding |
| 4 | 190 | | `ext4_server` as a nife program, reading and writing a Linux-formatted drive under QEMU on each architecture, with `e2fsck -fn` and `borg check` passing afterwards |
| 5 | 190 | 46 | the adoption ruling, given in its own pull request (nifeos/record#420) with each bar condition and the commit or test that meets it |
| 6 | 1131 | | the cut-over: the image builder makes an ext4 launch volume, the boot attaches it and `ext4_server` holds it, and `jig` installs and the `activation/` table land on it |
| 7 | 1131 | | the Linux half: the image's data partition passes `e2fsck -fn`, and a Linux mount lists what `jig` installed |
| 8 | 1133 | | filesystem operations timed on one ext4 volume, through nife and through Linux, on the same machine |
| 9 | 1132 | | RedoxFS leaves the tree, from the inventory of milestone 982 (Retire RedoxFS once a launch store proves itself), with a twin for each helper it still needs |

The steps run in order with one exception: steps 2 and 3 do not wait on each other. Steps 1 to 4
each cite milestone 190, so `script/journeys` prints one status for four slices, and the need
text says which slice each step reads. Step 6 follows step 5, which adopted `rsext4` for a
shipped image. Step 6 also attaches the launch volume at boot, and item 2 of
milestone 990 (the base image's first installed-programs table) has not yet built an attach for any
filesystem, so the cut-over carries that work for ext4. Step 8 needs a nife image on ext4, so it follows
step 6, and step 9 comes last.

Two steps cross repositories. A fix lands in partsfoundry/rsext4 first and nife's pin moves to
the landed commit in a separate pull request (step 1). Step 6 lands in nife, and basalt's pin then
moves to that nife commit.

## Off the critical path

- **Deferred: milestone 997 (ext4 through rsext4 under the crash injector).** No step
  waits on the power-cut, torn-write and lying-device sweeps. They keep running in CI, and the
  lying-device count already has its ruling, which milestone 997 records.
- **Milestone 909 (basalt composes the bootable image from its packages).** The cut-over needs a
  composed image that basalt boots on all three architectures, and basalt's `composed` job does
  that today. Item 3's table half, where a composed image keeps its first generation, waits on
  milestone 990 and sits on the launch volume, so it closes through 990 and the attach step 6
  carries. Only the `kernel` package, which does not touch the launch volume, stays off the path.

## What "done" looks like

Every step above at `BUILT`. A person builds a nife image, boots it, installs a package and shuts
it down. They then read its data partition on Linux with stock e2fsprogs and the kernel's own ext4
driver, and nothing reports an error. The same volume gives filesystem numbers on nife and on Linux
that a reader can set side by side. RedoxFS is gone from the tree.
