---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1129, 1142
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1206. One direct memory access region trait for the drivers

*(The number, title and slug are provisional.)*

Raised 2026-12-01 (UTC) from door D7 of milestone 1142 (`designware_mobile_storage`: the release
review's findings). The architect ruled D7 on 2026-12-01 (UTC). For 0.1.0,
`designware_mobile_storage`, `designware_ethernet_quality_of_service` and `e1000e_ethernet` each
keep their own `unsafe trait DirectMemoryAccessRegion`. One shared trait is this milestone. It is
not started.

Reuse: considered `embedded-dma`, whose `ReadBuffer` and `WriteBuffer` traits describe one buffer
a peripheral reads or writes for one transfer. Its traits report a pointer and a length, not a bus
address seen by the device, and they say nothing about memory the device keeps reaching between
transfers, as a descriptor ring does. The shared trait needs both, so this milestone writes its own.

## Why it stands on its own

The three traits answer one question: the device's view of a block of memory the driver does not
own. They differ in small ways. The two network drivers take `u64` offsets and return the bus
address as `VirtualDeviceAddress`. The storage driver takes `u32` offsets, returns a `u64`, reports
its length, and puts the barrier on the region rather than on `Tails`. A caller that drives a disk
and a network card on one board implements the same idea three times, for one block of memory.

A shared trait in its own crate ends that. If each driver adopts it through a blanket impl of its
own trait, the change is additive: no implementer of a driver's trait breaks, and a caller can
move to the shared trait at its own pace.

## Prior art

- Linux's DMA mapping API (`Documentation/core-api/dma-api.rst`). One interface for every driver:
  `dma_alloc_coherent` for memory the device keeps reaching, `dma_map_single` and `dma_map_sg`
  for one transfer, and `dma_addr_t` for the address the device sees, which may differ from the
  physical address behind an IOMMU. The drivers share the mapping layer and never define their
  own. This milestone takes the same split of the device's address from the CPU's.
- `stm32-eth` and `esp-emac`. Each keeps its own buffer and descriptor types inside the crate,
  and no two Ethernet drivers in the embedded Rust ecosystem share a trait. That is the
  state the 0.1.0 ruling keeps. It costs a caller nothing while each driver runs alone, and it
  costs a type per driver once one board runs several.
- `embedded-dma`, above. The HALs that use it share it, and it shows a small trait crate
  with no dependencies can carry an `unsafe` promise for many drivers.

Where this differs from Linux: there is no kernel to own the mapping, so the caller's type makes
the promise, as an `unsafe impl`, and the driver only reads and writes through it.

## The work, in order

1. Choose the crate's name and the trait's method names in a names round, under the rules the
   names rounds already apply. The crate needs a repository in partsfoundry, which needs the
   architect's go.
2. Write the crate: `no_std`, no dependencies, one `unsafe trait` with the safety promises the
   three traits make today, `u64` offsets, the device's address, the length and a barrier.
3. In each of the three drivers, through its own pull request, add
   `unsafe impl<T: shared::Trait> DirectMemoryAccessRegion for T`, and convert at the boundary
   where the offset widths or the barrier differ.
4. Each driver's simulator tests also run against a region that implements only the shared trait.

Effort: M, a guess.

## Done when

1. The shared trait's crate exists in partsfoundry, `no_std` with no dependencies, its safety
   promises written on the trait, and every gate of the crate template passes.
2. Each of `designware_mobile_storage`, `designware_ethernet_quality_of_service` and
   `e1000e_ethernet` implements its own `DirectMemoryAccessRegion` for every type that implements
   the shared trait, through a blanket impl.
3. `cargo semver-checks` against each driver's previous release reports no breaking change, so
   the adoption is additive.
4. Each driver has a test that runs its data path with a region that implements only the shared
   trait.
5. The DMA regions row of milestone 1129 (the combine review) names the crate.

## Index row

Three drivers each define a `DirectMemoryAccessRegion` trait for one idea, a block of memory the
device reaches. This puts one shared `unsafe trait` in its own crate and has each driver adopt it
through a blanket impl, so no caller breaks.
