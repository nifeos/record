---
status: NOT-STARTED
raised: 2026-12-09
milestone_dependencies: none
decision_dependencies: 336
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1232. nife boots every processor the firmware describes

*(The number, title and slug are provisional. The branch that wrote this block is
`lane/many-core-server`.)*

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`, as step 1 of
[journey 10 (nife grows with the hardware)](../journeys/10-nife-grows-with-the-hardware.md). It
builds the processor-bound ruling of [§336 (nife grows with the hardware)](../decisions/0336-nife-grows-with-the-hardware.md#the-processor-bound):
dense ids, a ceiling of 1,024, and a processor's slot that is not its hardware id.

Reuse: none exists. The work is the kernel's own boot path and its per-processor tables. FreeBSD's
`cpu_apic_ids` (`sys/x86/x86/mp_x86.c`) is the model for dense ids, and its `dpcpu` area and the
stacks its `init_secondary` path allocates are the model for per-processor memory taken at start.

## Goal

A two-socket x86_64 guest with 96 virtual processors under QEMU and KVM brings all 96 online, and
`smp_throughput` runs its curve from 1 to 96. The aarch64 and riscv64 `virt` machines do the same
at the largest processor count their interrupt controllers take in QEMU.

## What changes

Today the kernel seats a processor at the slot its hardware id names, and sizes every
per-processor array by `CPU_ID_BOUND`, 8. [§336's measurements](../decisions/0336-nife-grows-with-the-hardware/measurements.md)
found the rest of the chain:

- The current-processor page gains a word holding the machine's processor count, and the bound
  leaves the page's identity: a later change to the ceiling does not re-mint `MAGIC` or bump
  `VERSION` ([milestone 1084 (`current_cpu_contract`: what an outside maintainer would fix before it
  leaves)](1084-current-cpu-contract-outside-review.md)'s overruled Decision A).
- Ids are dense. A boot table maps each slot to its hardware id, the boot processor takes slot 0,
  and the others take the next slot as the kernel brings them up.
- The online mask and `cpu_set::Cpus` become a bitmap as wide as the ceiling of 1,024, not one
  `usize`.
- The machine statistics page carries a line for each present processor, and grows past one 4 KiB
  frame, which holds at most 63, when the count needs it.
- `lock_wait` stops assuming a power-of-two bound, and a thread's `last_cpu` and `placement`
  widen past `u8`, since the ceiling passes 255.
- The x86_64 MADT read takes x2APIC entries (type 9) as well as local APIC entries, keeps more than
  32, and reports the count the firmware described, not the count it kept.
- `uefi_loader`'s and `machine_discovery`'s 16 processors, riscv64's 16 harts and the GICv3 driver's
  8 redistributor slots and one region follow the bound.
- The kernel allocates secondary, interrupt and exception stacks and the `TSS` when a processor
  starts, and stops reserving them for every seat in the image.
- The x86_64 boot stores APIC ids wider than `u8`, and the VT-d interrupt remapping reaches x2APIC
  destinations past 255.

## What "done" looks like

1. `-smp 96,sockets=2,cores=24,threads=2` with two memory nodes boots with 96 online under KVM, and
   the boot log lists none parked.
2. A guest with more processors than the bound parks the rest and names the bound, as today.
3. An empty seat costs no more than 1 KiB of kernel memory: stacks and the `TSS` come from the
   processor's start.
4. `smp_throughput` reports a curve to 96, recorded in the pull request.

## BUGS

- `patches/std-nife/overlay/std/src/sys/thread/nife.rs` (lines 19 and 20) says the 17th spawn in a
  process returns `OutOfMemory`. It returns `TableFull`, which surfaces as `io::Error::other`.
- `take_thread_page` in `kernel/src/user/address_space_registry.rs` (line 301) returns `None` for
  both out of memory and no free slot, so the caller cannot tell the two apart.

## Index row

nife uses 8 processors on any machine today. A two-socket server with 96 hardware threads is the
first machine §336 measures, and nothing else in journey 10 has a measurement until nife runs on
all of them.
