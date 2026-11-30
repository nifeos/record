---
status: NOT-STARTED
raised: 2026-11-30
milestone_dependencies: 200
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1194. MMIO register addresses stop being bare `u64`

A follow-on to milestone 200 (a virtual address and a physical address stop being the same type).

Reuse: milestone 200's types and its `memory_address_kinds` crate, which this milestone extends rather than replaces; no outside crate types an MMIO address.

**In brief.** An MMIO register base is a physical address that a driver reaches through a mapping.
Today it is a `u64`. nife's `notes/unsafe-obligations.md` records `gic.rs::initialize` taking one on
trust. The same bare `u64` is the MMIO base in jh7110_clock_and_reset, jh7110_entropy and
pci_configuration_space, and the `Region::start` of device_tree_blob. Milestone 200 left them out,
and this milestone types them once its types (`memory_address_kinds`) exist.

## What is open

To bring when the milestone starts:

1. **Open.** Whether an MMIO physical address is a `PhysicalMemoryAddress` or a kind of its own. It
   is physical but not memory, so the ratified name may not fit.
2. **Open.** Whether drivers take the mapped register base as a typed virtual address, so that the
   physical base is typed at the mapping and the virtual one at the driver.

## Index row

An MMIO register base is a physical address reached through a mapping, and it is a bare `u64` in
`gic.rs::initialize`, jh7110_clock_and_reset, jh7110_entropy, pci_configuration_space and
device_tree_blob's `Region::start`. Follows milestone 200. Open: whether such an address is a
`PhysicalMemoryAddress` or its own kind, and whether drivers take the mapped base as a typed virtual
address.
