# Journey 8: what the second kernel shares with nife, and what neither may fork

The appendix to [journey 8](../08-a-second-kernel-for-moho.md). Counts are at
`nifeos/nife@f4778fe2e`.

## What it shares

| shared | how |
|---|---|
| `moho_abi` | one crate, one version gate; both kernels pin it, and a new number lands in both or in neither (door 8) |
| The Moho object core | the capability dispatch (`invoke`), the object kinds and their methods, the capability table, address spaces and scheduling policy, linked from nife's kernel library, as `system_tests` links it today. It becomes a crate of its own (name provisional) when the second kernel has to build a piece differently, and not before. nife's kernel is 89,497 lines in 285 files under `kernel/src`, 29,895 of them under `kernel/src/arch` |
| The architecture layer | trap entry, context switch, the cycle counters and the interrupt controllers, linked from the same library. Milestone 1039 (the kernel leaves nife) moves `kernel/src/arch/` with the kernel; if it lands first, the second kernel crate moves with it |
| basalt's userspace | every program in the image, unchanged and unrebuilt; basalt picks the kernel per image, as §323 (the binary interface, and the names of the project's layers) says in ruling 5 |
| Library crates | nife's kernel pins 17 partsfoundry crates, each from its own repository, at `nifeos/nife@bdbdde6d7`. `grant_plan` and `boot_ladder` are nife crates that do not publish, and `file_system_fixture` is a nifeos crate that does not publish. Ruling 03b of milestone 1129 (the combine review of each crate's interface) folds the eleven contract crates into `moho_abi`. The second kernel takes all of them at the pins nife uses (door 10) |
| The service crates | the store is `redoxfs_server`, a workspace of its own; the drivers and the network stack are modules of nife's `components` crate. All become libraries the kernel links, not processes it starts. Each needs its handler split from its serve loop, which milestone 1070 (the placement curve) begins |
| The boot chain | `uefi_loader` and its chooser, the `boot_slot` state and the slot layout of §244 (the installed disk has four partitions). The partition types are `MOHO_BOOT` and `MOHO_DATA`, which §45 (a nife partition is `EC5CC08B-D749-4434-AC38-A274C50385BA`, and that never changes) and §244 fix. Whether the chooser's handoff assumes anything of nife is unchecked; step A checks it |
| The store's on-disk format | the same file server reads the same data volume on either kernel, so a machine that falls back from one to the other finds its data |

## What neither may fork

- `moho_abi`, its numbers and its version gate. A kernel that wants a call the other lacks takes a
  binary interface of its own, as §323 says.
- The semantics of an object method: what it checks, what it refuses and with which error. Both
  kernels run one object core, so a difference can only come from the path between a caller and a
  service, and the conformance suite covers that path.
- A service crate. A kernel-side copy of a driver or of the store is a fork, however small.
- The partition types, the slot header and the store format.
- The architecture layer.
