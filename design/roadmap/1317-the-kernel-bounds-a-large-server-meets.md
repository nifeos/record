---
status: NOT-STARTED
raised: 2026-12-09
promoted_from: the-kernel-bounds-a-large-server-meets
milestone_dependencies: 1232
decision_dependencies: 336
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1317. The kernel bounds a large server meets

Raised 2026-12-09 (UTC) by lane `lane/many-core-server`, from the audit of fixed bounds in
[§336 (nife grows with the hardware)](../../decisions/0336-nife-grows-with-the-hardware/bounds.md).
These bounds are internal to the kernel, so raising one needs no ruling. None of them is in
journey 10's milestones, and each stops nife from using part of a large server. Name: provisional.

Reuse: none exists for the kernel's own tables. FreeBSD's per-processor interrupt vector space
(`sys/x86/x86/local_apic.c`, `apic_alloc_vector`) and its several IO APICs (`sys/x86/x86/io_apic.c`)
are the models for the two interrupt items.

## The work

In the order a two-socket x86_64 server meets them:

1. More than one IO APIC. The kernel drives the first and ignores the rest, and every
   two-socket x86_64 server has more than one. Route each interrupt line to the IO APIC whose range
   holds it.
2. MSI vectors per processor. The kernel has 63 MSI vectors for the whole machine and never
   reuses one. One multi-queue NVMe drive with a queue per processor spends 96. Allocate vectors
   per processor, as FreeBSD does, and free them when a function releases them.
3. Every PCI segment. The kernel reads the first MCFG entry only. Read them all, and give the
   bus walk a segment number.
4. More IOMMU units. The DMAR and IVRS readers keep 8 units; servers place one per root-port
   group. Keep as many as the firmware lists.
5. Memory and devices past 2 TiB. The x86_64 direct map covers 2 TiB, drops RAM above it and
   cannot reach a device register placed above it. Size it from the highest address the firmware
   reports. The proposal for a narrowed direct map ([1303-a-narrowed-direct-map.md](1303-a-narrowed-direct-map.md))
   changes what the map covers, and this item follows its design.
6. GIC ITS collections. Every LPI goes to one collection, so one processor. Give each processor
   a collection, so a device's queues can interrupt the processor that serves them.
7. NVMe namespaces and queues. The driver uses namespace 1 and one queue pair. Take every
   namespace, and a queue pair per processor up to what the controller offers.
8. The NVMe server's client windows. It serves 3, which size the IOMMU-confined DMA run. Size the
   run from the clients the server has.

The 255 live address spaces are already a proposal of their own,
[1253-live-address-spaces-pass-255-with-sixteen-bit-asids.md](1253-live-address-spaces-pass-255-with-sixteen-bit-asids.md).

## What "done" looks like

Under QEMU with KVM, a q35 guest with two IO APICs, two PCI segments, an NVMe drive with 64 queues
and 4 TiB of guest-physical address space above RAM boots, and each item's self-test names what
it found.

## Index row

The kernel's own fixed bounds grow with the machine, so a table sized for a small one stops refusing a large server.
