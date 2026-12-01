---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: 1203
decision_dependencies: 332
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1204. The mediated virtio tests move to the IOMMU or retire

*(The number, title and slug are provisional.)*

Raised 2026-12-01 (UTC) by lane `lane/virtio-off-kernel-mediation`. It is step 10 of [journey 7](../journeys/07-every-virtual-io-driver-confined-by-an-iommu.md),
the step that moves each confinement test onto the IOMMU, which orders the work of §332 (whether the virtio drivers leave kernel mediation).

Reuse: the IOMMU fault tests that already drive the NVMe, xHCI and `e1000e` drivers, and the direct
escape test that milestone 1062 (the device control planes leave the kernel) step 7 adds. No outside
code applies.

## Why it stands on its own

Many of nife's tests assert a refusal that only the mediated grant makes: a descriptor outside the
region, a write to the read-only shadow, an attacker role that aims the disk at kernel memory. Once
the runners attach no mediated device, those tests either fail or prove nothing. Each one checks
either a confinement property the IOMMU now carries, or a property of the kernel's check alone. A
lane rewrites the first kind against the IOMMU and retires the second. Doing this first keeps every
confinement test alive when milestone 1205 (the `VirtualIo` object kind leaves the kernel and
`moho_abi`) removes the code.

## The work, in order

Counts are at nife main 7a5013d41.

1. `kernel/src/virtual_io/tests.rs` (855 lines, 22 tests). The two virtio-mmio enumeration tests
   move beside the enumeration, which stays until milestone 1064 (PCI enumeration leaves the
   kernel). The test
   `the_iommu_faults_a_dma_that_escapes_the_domain` is rewritten to drive a direct function. The
   rest test the shadow ring and the check, and retire with them.
2. `system_tests/src/user/riscv64_virtual_io_tests.rs` (874 lines) and
   `system_tests/src/user/block_driver_tests.rs` (233 lines). Each test that asserts a mediated
   refusal becomes an IOMMU fault on a direct function, or retires with a line saying why.
3. The attacker roles 8 and 13 in `components/src/block_driver.rs`, `run_attack` and
   `run_attack_indirect` (about 80 lines), and the starters `start_attacker` and
   `start_attacker_indirect` in `kernel/src/user/virtual_io_service.rs`. The attacks become direct:
   the driver writes the escaping address into its own ring, and the test watches the IOMMU fault.
4. The four `kernel/falsifications/virtual_io.tests.*` patches and the two
   `system_tests/falsifications/user.riscv64_virtual_io_tests.*` patches follow the tests they
   falsify.
5. The `kani-reach.yml` entry `direct_memory_access_validator:4` goes, since the kernel no longer
   reaches the crate. Its seven harnesses keep proving the crate itself, which stays in the tree
   (§23 (multi-queue DMA confinement)).

Effort: M, a guess. A lane reads about 2,000 test lines, and expects fewer than half to survive in
some form.

## Done when

1. Every test that asserted a mediated refusal now asserts an IOMMU fault on a direct function, or
   has gone, and the pull request lists which and why.
2. A direct escape test runs on each of aarch64, riscv64 and x86_64.
3. No gate depends on the `VirtualIo` object, so milestone 1205 can remove it without touching a
   test.

## Index row

Many tests assert refusals that only the kernel's per-request check makes. Once no runner attaches
a mediated device, each becomes an IOMMU fault test on a direct driver or retires, so every
confinement test survives when the check leaves.
