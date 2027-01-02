---
status: DECIDED
raised: 2026-12-27
decided: 2026-12-27
ratified_by: calef
---

# 347. The file server reaches only the Moho data partition

*(The section number is provisional until the merge queue lands it.)*

Ruled 2026-12-27 (UTC) in
[nifeos/nife#5452 comment 8114108763](https://github.com/nifeos/nife/pull/5452#issuecomment-8114108763).
The ruling chose option E: one shared crate, linked by the disk drivers, limits the file server to
the Moho data partition for every kind of disk, with no extra program between them. The NVMe driver
enforces the limit since [nifeos/nife#5452](https://github.com/nifeos/nife/pull/5452) merged. The
virtio and SD card drivers enforce it since
[nifeos/nife#5557](https://github.com/nifeos/nife/pull/5557) merged and closed
[nifeos/nife#5453](https://github.com/nifeos/nife/issues/5453).

## The shape

- The shared crate, `crates/partition_window`, holds the partition lookup and the range check. The
  lookup, `find_data_partition`, finds the partition whose type GUID is `MOHO_DATA`, from §45 (a nife
  partition is `EC5CC08B-D749-4434-AC38-A274C50385BA`, and that never changes). The range check is
  `Window::translate`, which came from the SD card driver's contract with its Kani proof.
- The disk driver enforces the limit, through the badge on the endpoint capability the client
  called. The file server gets an endpoint whose badge, `DATA_PARTITION_BADGE`, means "data partition
  only". Its block 0 is the start of the partition, and `GET_SIZE_BYTES` answers the length of the
  partition.
- The file server has a badge of its own because the kernel's own callers use the unbadged endpoint,
  which reaches the whole disk.
- The installer keeps the whole disk, because it writes the partition table.
- `moho_abi::block` does not change, and no file server changes for this.
- The driver treats a partition table from the disk as untrusted.
  `globally_unique_id_partition_table` parses it.

## The two conditions

1. A disk without exactly one Moho data partition gets no file server service on that endpoint.
   The driver refuses the file server's requests there, and never falls back to the whole disk. A
   raw test disk with no partition table keeps the unmarked connection.
2. The range check keeps its Kani proof in the shared crate.

## What the ruling rejected

- Option A puts the partition's base block on the block wire (`moho_abi::block`). It changes a wire
  format that every driver and client compiles in.
- Option B makes the file server find the partition itself. That, and the same crate inside the file
  servers, leaves the file server holding the whole disk, limited only by its own code.
- Option C puts a separate block service between the driver and the file server. It costs one more
  userspace hop on each disk request.

## Names

The names `partition_window` and `DATA_PARTITION_BADGE` are provisional.
