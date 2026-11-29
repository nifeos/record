---
status: NOT-STARTED
raised: 2026-11-29
milestone_dependencies: none
decision_dependencies: 15, 323, 330
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1190. The progenitor reads its devices from a boot-information page

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1190-boot-information-page`.)*

Raised 2026-11-29 (UTC), when milestone 811 (the boot services leave the kernel)'s fork 2 deferral
ended: device count has nearly reached dozens. Milestone 811's steps 5 to 9 wait on this one.

The purpose: the kernel writes one read-only page that names every device it hands the progenitor,
by kind, with the slots of its capabilities and its interrupt. The page also carries the boot facts
that are not objects, such as whether the CPU has a seed instruction. The progenitor reads the page
instead of knowing a slot number per device. Today its table names 41 slots, most of them a
device's.

Why a stranger would want it: a board gets a driver because the kernel says its device is there.
Nobody has to give the device a slot number in two programs that must agree. Each device a port adds
today costs a new fixed slot, an `assert_eq!` in the kernel and a field in the progenitor's table.

## What exists, checked 2026-11-29 (UTC)

Read from nifeos/nife's `main` at `c88f244289`.

- `components/src/progenitor.rs`'s `GRANTS` names 41 fields over slots 0 to 50 of a 64-slot
  table. `kernel/src/user/progenitor_boot.rs` inserts each grant at its explicit slot and asserts
  the slot it got.
- The progenitor tells a device is absent by probing its slot (`NoSuchSlot`), and it tells the
  real-time clock's kind by which of slots 48, 49 and 50 the kernel filled.
- Two facts already travel outside the table: start word 0 carries the console UART's register
  shape, and start word 3 the kernel's version pair. One fact has no carrier at all: whether the
  CPU has a seed instruction (`RDSEED`, `RNDRRS`). The kernel probes it and builds the entropy
  service itself (`boot_instruction_entropy` in `kernel/src/user/device_starters.rs`), which is
  milestone 811's step 5.
- Kernel-written read-only pages each have a contract crate: `crates/base_digest_contract`
  (magic `BASEDIG1`, interface 22), which the kernel writes once for the progenitor alone, and
  `crates/current_cpu_contract` (magic `CURRCPU1`, interface 10), in every process. Each magic
  carries its layout's version as a digit, and a layout break re-mints it.
- §330 (a `DeviceFrame` names a run of pages) gives a register window one capability with a page
  count. No method reads that count back: `PageFrame`'s methods in `moho_abi` are `MAP`, `REVOKE`
  and `SLICE`.

## Scope

In: the page's contract crate, the kernel writing it, the progenitor reading it, and the seed
instruction as its first fact. Every device grant the kernel makes today moves onto the page,
so the progenitor's `GRANTS` keeps only the slots that are not devices (the untyped, its own
space, the pages above).

Out:

- Device regions in seL4's sense, where the progenitor retypes raw device memory into frames. §330
  says only the kernel mints a `DeviceFrame`, once per device, at boot. This page describes the
  capabilities the kernel minted; it mints nothing.
- A boot-information page for programs below the progenitor. §15 (the native ABI) deferred that
  shape for programs a loader builds, until a loader must start programs whose layout it cannot
  know. This page has one writer, the kernel, and one reader, the progenitor.
- Starting any service. Milestone 811's steps do that, each on this page.

## Rulings

Every fork was ruled on 2026-11-29 (UTC), on nifeos/record#157. Each fork, its options and its
seven questions are in
[`1190-the-progenitor-reads-its-devices-from-a-boot-information-page/forks.md`](1190-the-progenitor-reads-its-devices-from-a-boot-information-page/forks.md).

| fork | ruling |
|---|---|
| 1, what an entry holds | A: one fixed-size record per device or fact, holding a kind, an instance number, a value word and up to three capability references by role (registers, interrupt, DMA), each a slot and a page count. An absent device has no record; a fact is a record with no capabilities. |
| 2, where the capabilities go | A: fixed slots stay for what is not a device, the page sits at a fixed slot, and device capabilities go first-free. Milestone 166 (one boot loader)'s same slot layout on every architecture becomes the same page format. |
| 3, naming | A: a kind is a number in the contract crate, never reused, and a reader skips a kind it does not know. An interrupt is named by its `Interrupt` capability's slot, with no hardware number. |
| 4, versioning | The contract-crate precedent, and yes on the residue: the crate declares the page part of the binary interface under §323 (the binary interface). |
| 5, the multi-page window | Settled by §330: an xHCI window is one `DeviceFrame`, so it is one capability reference. |

## Prior art

- seL4's `seL4_BootInfo` (`libsel4/include/sel4/bootinfo_types.h`, `master`, read 2026-11-29). A
  fixed struct with an untyped list, each `seL4_UntypedDesc` a physical address, a size and an
  `isDevice` byte. Extra chunks follow it, each an `seL4_BootInfoHeader` of `id` and `len`, from
  one global id list (`X86_VBE`, `ACPI_RSDP`, `FDT` and others). It carries no version field and no
  interrupt list: the root task holds `seL4_CapIRQControl` and asks for a handler by number.
- Genode's platform driver (release notes 20.05 and 21.02, read 2026-11-29; the platform driver's
  own README returned 404, so the element syntax comes from memory). A devices ROM describes each
  device by name, with its memory ranges and interrupts; the platform driver reads it and serves
  each client a virtual bus by policy, and a client names a device, never its interrupt.

## Dependencies

None to start. nifeos/nife#4178 built §330, so a register window is one capability already.

Reuse: the sibling pages' contract crates (`base_digest_contract`, `environment_contract`) give
the shape of the crate, its magic and its Kani-proved reader. No crate outside the tree describes
nife's capabilities; seL4's and Genode's formats describe their own objects.

Effort: M. One contract crate, the kernel's writer, and the progenitor's reader replacing its
probes; no system call changes.

## Done when

On aarch64, riscv64 and `x86_64` under QEMU, on the default build and the `shell` build:

1. The progenitor's `GRANTS` names no device slot, and it reaches every device it starts through
   the page. `script/swish-check` passes on all three.
2. The page carries the seed-instruction fact: present on `x86_64` and on aarch64 with
   `FEAT_RNG`, absent on riscv64. A host test of the contract crate shows a page with an unknown
   kind still reads, and a Kani proof shows the reader never panics on any page.

## Index row

The kernel writes one read-only page naming every device it hands the progenitor, by kind, slot and
interrupt, plus boot facts such as the CPU's seed instruction. The progenitor reads the page instead
of knowing a slot number per device, so a new device costs a page entry, not a slot that two
programs must agree on. Milestone 811's steps 5 to 9 wait on it.
