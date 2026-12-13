---
status: NOT-STARTED
raised: 2026-12-13
promoted_from: every-kernel-test-falsification-record-replays
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1325. Every kernel-test falsification record replays

Raised 2026-12-13 (UTC) by lane `lane/609-kernel-test-falsifications-to-zero`, from Q2 of
nifeos/record#609 (the shared build and lint engines leave nife), ruled A with two additions on
2026-12-13 (UTC). Accepted on 2026-12-13 (UTC) with option A for batch 18, and numbered 1325 at
promotion. Kernel `#[test_case]`, host-test and swish-check records stay in nife's own
engine, `script/falsifications`, with its `unfalsified` and `attested` states. Only the Kani
records move to the falsification engine in `partsfoundry/crate-workflows`. This milestone drives
the kernel-test debt those two states hold to zero. No milestone tracked it before.

Reuse: `script/falsifications`, which already finds every kernel-test record, replays a
`replayable` one with `cargo xtask test --arch <a> --test <name>`, and reads `Architecture:` and
`Environment:` from a patch's prose head. The weekly sweep in `.github/workflows/falsifications.yml`
runs it. §134 (a harness carries a machine-replayable falsification record) fixes the patch path and
the four states. A batch builds nothing new unless it names it below.

## The debt, measured

`script/falsifications` on nifeos/nife at `749b9fa215fb` (2026-12-13 UTC) lists 320 kernel-test
records: 200 `replayable`, 96 `unfalsified` and 24 `attested`. The 3 swish-check records and the 9
host-test records are all `replayable` already. The table prints the kernel-test figures as their own
sentence, apart from the Kani ratio, and the worklist below is that table's 120 non-replayable rows.

The 96 `unfalsified` records fall into five kinds, by what each record's prose says:

| kind | records | what the prose says |
|---|---|---|
| outside review passes | 50 | "Written by the eighth (22), ninth (18) or tenth (10) outsider pass's reviewer" |
| renamed | 12 | a rename (milestone 405 (the nine `INIT` roles, and the archive entry the kernel picks), the capability sweep, the `irq` spelling sweep) ran it green and broke nothing |
| nobody tried | 17 | nobody has broken the code it guards |
| defect already named | 8 | the prose names the edit that should turn it red, and no patch replays it |
| waits on a leg, a tool or the emulator | 9 | a replay needs `rg` in the archive, the ext4 leg, a budget of its own on a second core, or a device QEMU does not model |

The 50 are the records milestones 913, 914 and 936 (the eighth, ninth and tenth outsider passes
attack the confinement claim) left behind: their reviewers wrote each test and recorded no
falsification of it. The sentence that says so is in each record, so a search for
"outsider pass's reviewer" among the `unfalsified` rows finds exactly these 50.

The 24 `attested` records are hand falsifications with no patch that the sweep could apply:

| kind | records |
|---|---|
| riscv64 with the AIA interrupt controller (`NIFE_AIA=1`), one also on aarch64 with GICv3 and one also on x86_64 with VT-d | 9 |
| C programs linked against nife's C library (`speedtest1`, `ioping`, `hackbench`, the `fio` pieces) | 6 |
| a defect in a crate nife now takes from git (`static_elf`, the DNS resolver) | 3 |
| one known edit, never written as a patch | 6 |

## What done means for one record

A record is done when it is `replayable` under §134's rules as `script/falsifications` applies them:

- A patch at the conventional path, `<package>/falsifications/<module.path>.<test>.patch`, whose
  prose head names the defect, the legs it boots (`Architecture:`) and any runner variables it needs
  (`Environment:`).
- With the patch applied, `cargo xtask test --arch <a> --test <name>` selects that one test and
  fails, on every leg the patch names. That is the engine's own verdict, which refuses a run that
  selects more than one test, skips, or never reaches the runner.
- The record names the patch, keeps any part of its old prose that is still true (a second
  assertion that stays unfalsified, say), and `script/falsifications --check` passes.

An `unfalsified` record may instead close as `unfalsifiable`, under the rule already in force: a
written reason of at least the engine's floor saying which defects the lane looked for and why none of
them reaches the test's assertion. Two kinds of record may not take that state, apart from the exception for batch 18 stated below. A record whose
replay waits on a leg, a tool or the emulator is falsifiable, and the batch builds what it waits on.
An `attested` record was broken once by hand, so a defect exists, and the ruling asks for its patch;
batch 18 alone may close one as `unfalsifiable`, under "Batch 18, as ruled" below.

## Batches

Each batch is one lane and one pull request in nifeos/nife. Batches 1 to 8 are the 50 records from
outside review passes, and go first. After them the order is free, except that 16 to 18 come last
because each needs something built or decided before its patches can replay. Batch 15's patches
name the runner variables their rows set (`NIFE_RIPGREP_REQUIRED=1`, the ext4 leg's) in
`Environment:`, and its lane says in the pull request if the sweep must also build what those rows
build. Each batch groups records by the code their patches touch, so one lane reads one subsystem.

| batch | files under `system_tests/src/user/` unless named | records |
|---|---|---|
| 1. ELF segment refusals | `eighth_pass_elf_attack_tests.rs` (4), `ninth_pass_elf_tests.rs` (3) | 7 unfalsified |
| 2. The mapping gate and kernel addresses | `ninth_pass_mapping_tests.rs` (2), `tenth_pass_map_gate_tests.rs` (2), `eighth_pass_kernel_address_tests.rs` (1), `ninth_pass_el0_tests.rs` (1) | 6 unfalsified |
| 3. Capability slots and consumption | `eighth_pass_slot_lifecycle_tests.rs` (2), `ninth_pass_confinement_tests.rs` (4), `tenth_pass_consumption_tests.rs` (3) | 9 unfalsified |
| 4. Port ranges | `eighth_pass_port_boundary_tests.rs` (3), `ninth_pass_port_tests.rs` (4) | 7 unfalsified |
| 5. Revocation in flight | `eighth_pass_delegation_race_tests.rs` (2), `ninth_pass_revocation_tests.rs` (2), `tenth_pass_revocation_coverage_tests.rs` (1) | 5 unfalsified |
| 6. Supervision and domain scope | `eighth_pass_rendezvous_scope_tests.rs` (2), `ninth_pass_supervision_tests.rs` (1), `tenth_pass_domain_scope_tests.rs` (2) | 5 unfalsified |
| 7. Construction authority, endpoints and badges | `eighth_pass_spawn_audit_tests.rs` (2), `ninth_pass_authority_tests.rs` (1), `tenth_pass_authority_return_tests.rs` (1), `eighth_pass_endpoint_usurper_tests.rs` (1), `tenth_pass_session_usurper_tests.rs` (1), `net_confinement_tests.rs` (1) | 7 unfalsified |
| 8. Directory grants and shared pages | `eighth_pass_dir_escape_tests.rs` (2), `c_seam_tests.rs` (1), `compositor_tests.rs` (1) | 4 unfalsified |
| 9. The nine `INIT` roles, renamed by milestone 405 | `elf_child_builder_tests.rs` (5), `authority_tests.rs` (1), `cycle_counter_tests.rs` (1), `measured_boot_tests.rs` (1) | 8 unfalsified |
| 10. Other renames and the loader | `elf_loader_tests.rs` (2), `notification_tests.rs` (2), `receive_capability_attack_tests.rs` (1), `system_log_tests.rs` (1), `process_label_tests.rs` (1) | 7 unfalsified |
| 11. Defects already named | `report_watch_tests.rs` (4), `memory_grant_reclaim_tests.rs` (2), `disk_tests.rs` (1), `pmap_tests.rs` (1) | 8 unfalsified |
| 12. Virtual I/O drivers | `entropy_tests.rs` (2), `filesystem_tests.rs` (1), `network_tests.rs` (1), `riscv64_virtual_io_tests.rs` (3), `display_tests.rs` (1) | 8 unfalsified |
| 13. Interrupt routing under the AIA and GICv3 | `kernel/src/arch/riscv64/interrupt_controller.rs` (5), `kernel/src/drivers/aplic.rs` (1), `kernel/src/pci/tests.rs` (1), `kernel/src/sched/tests.rs` (2) | 8 attested, 1 unfalsified |
| 14. One known edit each | `measured_boot_tests.rs` (1), `non_volatile_memory_express_tests.rs` (1), `seventh_pass_delegation_tests.rs` (1), `system_log_tests.rs` (1), `supervision_tests.rs` (1), `every_core_tick_budget_tests.rs` (1), `pinned_tls_tests.rs` (1) | 4 attested, 3 unfalsified |
| 15. Programs and legs that only some CI rows build | `ripgrep_tests.rs` (3), `ripgrep_threads_tests.rs` (2), `ext4_server_tests.rs` (2) | 7 unfalsified |
| 16. Direct drivers behind an IOMMU | `block_driver_tests.rs` (3), `e1000e_tests.rs` (4) | 3 attested, 4 unfalsified |
| 17. C programs on nife's C library | `c_program_tests.rs` (3), `c_thread_tests.rs` (3) | 6 attested |
| 18. Defects in crates that left the tree | `elf_loader_tests.rs` (1), `network_tests.rs` (1), `riscv64_virtual_io_tests.rs` (1) | 3 attested |

The sums: 96 unfalsified and 24 attested, 120 records. A file appears in two batches where its
records differ in kind. The engine's table, not this one, is the list of record names, so a batch
reads its records from `script/falsifications` on the day it starts.

### What the last three batches need first

- Batch 16. `net_stack_gets_a_dhcp_lease_over_the_e1000e_nic_behind_the_iommu` fails by hanging,
  because `net_stack`'s DHCP loop has no bound, so the sweep's 30-minute limit reports no verdict.
  The DHCP wait gains a bound that ends in an assertion, and then the record's edit replays.
  `a_direct_driver_that_declines_access_platform_is_still_confined` goes red only on a device that
  accepts the feature set the driver declines, and QEMU refuses it. Its patch needs a defect that
  reaches the confinement assertion under QEMU, or the record states why none exists.
- Batch 17. Five of the six records need a program that basalt's package links at the nife commit
  basalt pins, so a patch to nife's C library never reaches the program the test runs. The replay
  first builds that program from source against the patched library. `cargo xtask test` already
  builds the `fio` record's program.
- Batch 18. Each record's defect was an edit to a crate that nife now takes from git, so a patch to
  nife's tree may not reach it. "Batch 18, as ruled" below holds the rule.

## The count does not rise

Nife lane `lane/609-kernel-test-inflow` (nifeos/nife#4856) is building the inflow half of the
same ruling. It extends milestone 749 (a new confinement test carries a falsification record) from confinement
tests to every new kernel test, and asks for a patch rather than a block. A new kernel test then
carries a replayable patch, and a rename keeps its patch. This milestone does not
wait for it. Without it the count can rise while the batches run, and a batch then reads the larger
worklist.

## Batch 18, as ruled

Ruled on 2026-12-13 (UTC), option A. Batch 18's three records have a defect that lives outside
nife's tree:

- `an_elf_that_asks_for_a_writable_executable_page_is_refused`, whose defect was a deletion in
  `static_elf`'s segment loop;
- `a_name_resolves_through_the_stack_and_a_real_one_when_the_host_answers`, twice (aarch64 and
  riscv64), whose defect was a patch to the DNS resolver crate.

A lane first looks for a defect in nife's own code that reaches each test's assertion, and writes
that patch if one exists. Where none does, the nife record closes as `unfalsifiable` within nife's
tree. Its reason names the crate's own replayable record for the same defect, in
`partsfoundry/static_elf` or `partsfoundry/domain_name_stub_resolver`, and the lane adds that record
to the crate if it is missing. No record stays `attested`, and the exit criterion below names no
exceptions.

## Done when

On nife's `main`, `script/falsifications` shows zero kernel-test records `unfalsified` and zero
`attested` with no exceptions, the swish-check and host-test records stay all `replayable`, and one weekly sweep run
replays every kernel-test record red.

## Index row

The kernel-test falsification records carry 120 claims nobody can replay: 96 never broken and 24
broken once by hand. Eighteen batches, the 50 records from outside review passes first, turn each
into a patch the weekly sweep replays red, so the confinement tests are shown to be able to fail.
