---
status: NOT-STARTED
raised: 2026-11-29
promoted_from: a-per-file-data-checksum-in-an-extended-attribute
milestone_dependencies: 190
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1281. A per-file data checksum in an extended attribute

Raised 2026-11-29 (UTC) from the ruling on nifeos/nife#4190 that a nonzero lying-device count still
meets the bar of milestone 190 (ext4, read and write: a Rust implementation with libext2fs as the host-side oracle). Milestone 997 (ext4 through rsext4, under the
crash injector) runs the lying-device sweep and finds `rsext4`
silently wrong at 51 of 236 points, all of them file data blocks dropped or torn, because ext4
checksums metadata and not file data. This block closes that gap on volumes nife writes.

Reuse: ext4's extended attributes, which `rsext4` already reads and writes and which Linux ignores
under a name nife owns. No new dependency.

## The work

nife writes and checks a per-file data checksum, kept in an extended attribute that Linux ignores.
Nife computes it on each data write and checks it on each read, and a mismatch is an error, never
stale bytes.

## Costs

- A read-modify-write of the attribute on every data write.
- The attribute goes stale when Linux writes the file, because Linux does not know it exists. A
  file whose checksum is stale reads as unchecked until nife writes it again, and the design says
  how a reader tells stale from corrupt.

## Prior art

btrfs and ZFS checksum data in their formats. ext4 and XFS do not. Linux ext4 on the same
injector is 52 of 256 wrong in ordered mode and 52 of 358 in `data=journal` mode, all but one file
data in each, and btrfs is 0 of 1232 (nifeos/nife#4195). This block gives ext4 volumes nife
writes what btrfs and ZFS carry in their formats, without changing the on-disk format Linux reads.

## Done when

The lying-device count is 0 on volumes nife writes, under milestone 997's sweep.

## Index row

A per-file data checksum that nife writes and checks in an extended attribute Linux ignores, so the lying-device sweep finds no silently wrong file data on volumes nife writes. It costs a read-modify-write of the attribute on every data write, and the attribute goes stale when Linux writes the file.
