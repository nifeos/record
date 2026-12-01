# 1208: what the monokernel shares with nife, and what it must not fork

The appendix to [milestone 1208](../1208-the-capability-monokernel.md). Counts are at
`nifeos/nife@f4778fe2e`.

## What the monokernel shares with nife

| shared | how |
|---|---|
| `moho_abi` | one crate, one version gate; both kernels pin it, and a new number lands in both or in neither |
| The Moho object core | the capability dispatch (`invoke`), the object kinds and their methods, the capability table, address spaces and scheduling policy, moved out of `kernel/src` into a crate both kernels link (name provisional, owned by the architect). nife's kernel is 89,497 lines in 285 files under `kernel/src`, 29,895 of them under `kernel/src/arch` |
| basalt's userspace | every program in the image, unchanged and unrebuilt; basalt picks the kernel per image, as §323 (the binary interface, and the names of the project's layers) says in ruling 5 |
| partsfoundry's crates | the 19 that nife's kernel pins today, among them `capability_table`, `grant_plan`, `static_elf`, `boot_ladder`, `device_tree_blob`, `pci_configuration_space`, the driver crates and the contracts, each at the pin the other kernel uses |
| The service crates | the store, the drivers and the network stack, linked as libraries rather than started as processes; each needs its handler split from its serve loop, which milestone 1070 (the placement curve) begins |
| The boot chain | `uefi_loader` and its chooser, the `boot_slot` state, the slot layout of §244 (the installed disk has four partitions), the `MOHO_BOOT` and `MOHO_DATA` partition types ruled 2026-12-01 (UTC); a slot can hold any kernel that speaks Moho, ruled the same day |
| The store's on-disk format | the same file server crate reads the same `MOHO_DATA` volume on either kernel, so a machine that falls back from one to the other finds its data |

## What it must not fork

- `moho_abi`, its numbers and its version gate. A kernel that wants a call the other lacks takes a
  binary interface of its own, as §323 says.
- The semantics of an object method: what it checks, what it refuses and with which error. Both
  kernels run the one object core, so a difference can only come from the path between a caller
  and a service, and the conformance suite covers that path.
- A service crate. A kernel-side copy of a driver or of the store is a fork, however small.
- The partition types, the slot header and the store format.
- The architecture layer. Trap entry, context switch, the cycle counters and the interrupt
  controllers become crates both kernels link before the monokernel's first boot, not after.
