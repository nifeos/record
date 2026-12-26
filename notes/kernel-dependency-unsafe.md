# The unsafe code in the crates the kernel links

*Name: provisional, minted 2026-10-25 (UTC) by maintainer/kernel-dependency-unsafe-listing.*

§46 (thin primitives or whole subsystems; we write everything in between) gives the kernel a bar
that a third-party crate must clear before the kernel links it. Its condition 4 asks for the crate's
`unsafe`: where each hand-written block sits, what checks it upstream or here, and whether a claim
in nife rests on it. The kernel links registry and git-sourced crates; this note is their listing.
It gives every crate that holds `unsafe` sites and those that hold none. It gives
`test_and_set_lock` a section of its own, because the kernel's largest ordering claim rests on it.

No register crate is in the kernel. aarch64's system registers are one `asm!` accessor each in
`kernel/src/arch/aarch64/instructions.rs`, and its device registers are volatile accesses at named
offsets in `kernel/src/drivers/`, as on riscv64 and x86_64. Those sites are the kernel's own: each
sits under a `SAFETY` comment that `clippy::undocumented_unsafe_blocks` requires, and the unsafe
census in [unsafe-obligations.md](unsafe-obligations.md) counts them.

The locations live in `kernel-dependency-unsafe/sites.tsv`
(`nifeos/nife:notes/kernel-dependency-unsafe/sites.tsv`), one row per site, which
`helpers/kernel_dependency_unsafe.py` writes from the exact source `Cargo.lock` pins. `script/lint` regenerates it and fails when the two differ,
so a bump that moves a site, or a new crate in the graph, fails until the table is rewritten and
this note is reread.

## Which crates

`cargo tree -e normal -p kernel --target <t>`, keeping the packages whose `cargo metadata` `source`
is not `None` (registry and git crates; a local path crate is nife's own and not listed):

| Target | Registry crates | Git crates |
|---|---|---|
| `aarch64-unknown-none-softfloat` | `device_tree_blob`, `generational_table`, `jh7110_clock_and_reset`, `jh7110_pci_express`, `pci_configuration_space`, `static_elf` | `byte_glob`, `capability_table`, `caretaker_start_conventions`, `designware_ethernet_quality_of_service`, `designware_mobile_storage`, `domain_name_stub_resolver`, `e1000e_ethernet`, `ethernet_link_state`, `ethernet_physical_layer_device`, `extensible_host_controller_interface`, `glyph_atlas`, `inter_process_communication`, `intrusive_queue`, `jh7110_audio_output`, `jh7110_entropy`, `master_boot_record`, `measured_boot`, `memory_address_kinds`, `moho_abi`, `nifefs`, `non_volatile_memory_express`, `page_frames`, `page_tables`, `sha256_digest`, `test_and_set_lock` |
| `riscv64imac-unknown-none-elf` | the six above | the 25 above, plus `jh7110_watchdog` |
| `x86_64-unknown-none` | the six above, plus `uuid` | the 25 above, plus `globally_unique_id_partition_table` |

There are 34 in all. All are on all three targets except `uuid` and
`globally_unique_id_partition_table` (x86_64) and `jh7110_watchdog` (riscv64). `uuid` arrives on
x86_64 through `boot_slot` and `globally_unique_id_partition_table`, with no procedural macro or
build script. `device_tree_blob` is direct and arrives through `machine_discovery` too.

Of the eight git crates with rows, `designware_ethernet_quality_of_service` arrives through
`driver_process_contract` and `machine_discovery`; the other seven are direct.

Twenty-four have no `unsafe` rows: registry `generational_table`,
`jh7110_clock_and_reset`, `jh7110_pci_express`, `pci_configuration_space` and `static_elf`; git `byte_glob`, `capability_table`,
`caretaker_start_conventions`, `domain_name_stub_resolver`, `ethernet_link_state`,
`ethernet_physical_layer_device`, `extensible_host_controller_interface`, `globally_unique_id_partition_table`, `glyph_atlas`, `jh7110_audio_output`,
`jh7110_entropy`, `jh7110_watchdog`, `master_boot_record`, `measured_boot`, `memory_address_kinds`,
`nifefs`, `non_volatile_memory_express`, `page_frames` and `sha256_digest`. Each
either forbids `unsafe` or has no `unsafe` token in its shipped source.

`--all-features` adds `file_system_fixture` (git) and `minicov` 0.3.9 (registry), which the table
does not list.

## How a site is counted

Every `unsafe` keyword in shipped source is one site; shipped source is every `.rs` outside
`tests/`, `benches/`, `examples/` and `build.rs`. Each site is a block, an `unsafe fn`, an
`unsafe impl`, an `unsafe trait`, an `unsafe extern` block, or `other` (`moho_abi`'s eight
`#[unsafe(...)]` attributes in four `macro_rules!` bodies). Every `asm!` is a site of its own. A
site inside a `macro_rules!` body carries the macro's name, and each invocation outside is an
`expansion` row, because the bar counts generated unsafe code as the crate's own. The `test` column
marks a site inside a `#[cfg(test)]` module, declared inline or as `mod x;` in its own file.

`#[cfg(kani)]`, `#[cfg(all(test, loom))]` and `#[cfg(any(test, feature = "simulator"))]` code stays
unmarked, so the first column counts it. `Compiled` removes it by hand: the kernel's features and
target leave the site in. `Reached` means a call the kernel makes leads to it, read from the
kernel's call sites. No proof checks a pointer promise: the `SAFETY` comment at each
implementation or call site carries it, and `Upstream` names the proof of the logic.

## The counts

| Crate | Hand-written sites outside tests | Compiled into the kernel | Reached by the kernel | Expansions (reached) | In test modules |
|---|---|---|---|---|---|
| `designware_ethernet_quality_of_service` 0.1.0-pre.8 | 2: 2 traits | 2 | 0 | 0 (0) | 5 |
| `designware_mobile_storage` 0.1.0-pre.10 | 6: 1 trait, 5 impls | 2 | 1 | 0 (0) | 0 |
| `device_tree_blob` 0.2.0 | 5: 3 blocks, 2 `unsafe fn` | 5 | 5 | 0 (0) | 0 |
| `e1000e_ethernet` 0.1.0-pre.9 | 4: 1 trait, 3 impls | 1 | 1 | 0 (0) | 2 |
| `inter_process_communication` 0.1.0 | 39: 31 blocks, 5 fns, 3 impls and traits | 8 | 8 | 0 (0) | 12 |
| `intrusive_queue` 0.1.0-pre.2 | 56: 42 blocks, 8 fns, 4 `Send`/`Sync`, 2 impls and traits | 27 | 25 | 0 (0) | 22 |
| `moho_abi` 0.1.0-pre.2 | 36: 12 blocks, 10 fns, 6 `Send`/`Sync`, 8 in macro bodies | 33 | 4 | 0 (0) | 17 |
| `page_tables` 0.1.0 | 16: 13 blocks, 3 fns | 16 | 15 | 0 (0) | 9 |
| `uuid` 1.29.3 | 23: 19 blocks, 2 in macro bodies, 2 fns | 13 | 0 | 6 (0) | 2 |

`helpers/kernel_dependency_unsafe.py --summary` prints the first, fifth and sixth columns.

## test_and_set_lock, the kernel's lock

`InterruptSafeMutualExclusionLock` in `kernel/src/sync.rs` wraps `test_and_set_lock::SpinLock`, and
a handful of statics in `kernel/src/user/fs_service/two_dirs.rs` and `system_tests/` use it
directly. It is a git crate, `partsfoundry/test_and_set_lock`, pinned by `rev`; its sites are here,
not in the counts table, because the claim below rests on them. The kernel calls `new`, `lock`,
`try_lock` and `force_unlock`, and uses the guard's `Deref`, `DerefMut` and `Drop`.

The `unsafe` in its `src/lib.rs`, all compiled into the kernel and all reached:

| Site | What it relies on | What checks it |
|---|---|---|
| `unsafe impl<T: Send> Sync for SpinLock<T>` | one guard at a time reaches the data, so sharing the lock moves a `T` between threads and never shares it | the loom models |
| `SpinLockGuard`'s `Deref::deref` block, `&*read(&self.lock.data)` | the guard exists only after the Acquire compare-exchange won, and the flag stays set until its drop's Release store | the loom models |
| `SpinLockGuard`'s `DerefMut::deref_mut` block | the same, and `&mut self` makes the borrow unique | the loom models |
| `unsafe fn force_unlock` | its caller's promise, on the panic path, that no guard is live or that a torn critical section is acceptable | nothing; outside the models by construction |

A `PhantomData<&mut T>` field makes the guard `Send` and `Sync` only when `T` is.

What checks it: `script/interleaving-check`, which CI runs as the required `interleavings` job.
Under `--cfg loom` the flag and data cell are loom's, so the model fails any two accesses without
a happens-before edge. Five models:

- `two_takers_are_exclusive_and_ordered`: two threads each take the lock and increment the data.
  Every interleaving, no preemption bound.
- `three_takers_are_exclusive_and_ordered`: three threads, with every execution that preempts a
  running thread at most once. The bound is in
  [interleaving/what-was-modeled.md](interleaving/what-was-modeled.md).
- `try_lock_refuses_while_another_guard_holds`: a held lock refuses `try_lock`, and a refusal
  changes nothing.
- `a_release_publishes_what_the_holder_wrote_before_it`: a write before the release is visible to
  the next holder, the edge the kernel's IPC rendezvous uses.
- `a_relaxed_release_publishes_nothing`: the same model with the release store passed `Relaxed`;
  it passes only when loom reports the causality violation.

Weakening the guard's release store to `Relaxed`, or the lock's compare-exchange to `Relaxed` on
success, fails the first four models.

The claim that rests on it: [memory-ordering.md](memory-ordering.md), "Where this kernel's
ordering actually lives": most of the kernel's happens-before edges come from this lock's Acquire
compare-exchange and Release store, and §9 (locking) and §11 (per-CPU run queues) lean on them.
The guard's `deref` and `deref_mut` blocks turn that ordering into a `&mut T` with no data race.
Loom proves it in the C11 model; it is not a proof about aarch64 or riscv64 silicon
([interleaving.md](interleaving.md)).

## device_tree_blob 0.2.0

Every target, with no features. All five sites are in `src/pointer.rs`: the two `unsafe fn`s,
`DeviceTreeBlob::from_pointer` and `from_pointer_with_options`, and three blocks. `from_pointer`
holds one, its call to `from_pointer_with_options` with the default options. The other two are
`core::slice::from_raw_parts` calls in `from_pointer_with_options`: the first reads the magic and
`totalsize`; the second builds the whole blob's slice once the magic matches and `totalsize` is
within the options' cap, and hands it to the safe `from_bytes_with_options`. The kernel reaches all
five: it calls `from_pointer` in `kernel/src/boot.rs` and the aarch64 and riscv64 arch modules, on
the direct-map address of the firmware's blob, each under a `SAFETY` comment.

What checks it upstream: `tests/hostile.rs` calls `from_pointer` on a wrong magic, an 8-byte buffer,
a `totalsize` one past the ceiling and one at it, and a 1.5 MiB tree, and
`from_pointer_with_options` on each side of a caller's cap. The template builds the tests for Miri
on every pull request and runs `cargo +nightly miri test` weekly over them. The crate's Kani
harnesses cover the header checks `from_bytes` makes and the pointer read's size cap, not the two
reads.

The claim that rests on it: None beyond each call's `SAFETY` comment, that the pointer names the
whole blob for as long as the kernel reads it.

## uuid 1.29.3

x86_64 only, with default features off and none enabled
(`crates/globally_unique_id_partition_table/Cargo.toml`).
The kernel calls `boot_slot::cmdline::parse` and `boot_slot::medium::is_nvme`, and `boot_slot`
calls the partition table crate's `crc` module. No call from the kernel reaches a `Uuid` method,
so the kernel reaches none of the 23 sites.

The partition table crate's shipped code calls only the `const` constructors and accessors
(`from_bytes`, `from_fields`, `nil`, `into_bytes`), which hold no `unsafe`. Its derived `Debug`
would format a `Uuid` through a transmute expansion, and the kernel never formats one.

The sites fall in four groups. The text encoders in `src/fmt.rs`: `encode_simple_uninit`,
`encode_hyphenated_uninit`, `encode_braced_uninit` and `encode_urn_uninit` each call the
`unsafe fn assume_init_ascii_mut`, whose body holds two blocks; `write_bytes` is a
`copy_nonoverlapping`, and `slice_as_uninit_mut` casts to `MaybeUninit`. Two
transmute macros in `src/macros.rs`, `unsafe_transmute_ref!` and `unsafe_transmute!`, which the
crate invokes in `Builder::from_bytes_ref`, in `Uuid`'s `as_hyphenated`, `as_simple`, `as_urn` and
`as_braced`, and in `encode_braced_uninit`. `NonNilUuid::new_unchecked` in `src/non_nil.rs`.
And the ten `NonNilUuid` constructors beside it (`new_v1`, `now_v1`, `new_v3`, `new_v4`, `new_v5`,
`new_v6`, `now_v6`, `new_v7`, `now_v7`, `new_v8`), one block each calling `new_unchecked` on a
`Uuid` whose version bits are set. Each sits behind its version's feature (`v1` to `v8`, some also
`std` and `rng`), none of which the kernel enables, so it compiles none of the ten.
The text parser holds no `unsafe`.

What checks it upstream: The release commit `4643e607` carries `.github/workflows/ci.yml`; its
`miri` job runs `cargo miri test --lib --all-features` on x86_64 and big-endian s390x with no
`uuid_unstable` flag, so Miri exercises the plain-transmute macros the kernel compiles. The OS
matrix's `--cfg uuid_unstable` makes `zerocopy` check those layouts at compile time. The `fuzz` job
runs an AFL canary over the parser (`fuzz/parse`), which has no `unsafe`. `SECURITY.md` and GitHub's private reporting are both on.

The claim that rests on it: None; `partsfoundry/globally_unique_id_partition_table`'s harness
`a_guid_survives_the_on_disk_layout` proves `from_disk` and `to_disk` inverse through safe code.

## designware_ethernet_quality_of_service 0.1.0-pre.8

All targets, no features. The two production rows are the `unsafe trait` declarations in
`src/data_plane.rs`. `DirectMemoryAccessRegion` promises the bus address, memory valid for the
region's length, no other accessor, and a mapping that outlives the value, every access volatile.
`SizedDirectMemoryAccessRegion`'s `REGION_BYTES` extends that over the whole region. The
`src/simulator.rs` and `src/tests.rs` rows are `#[cfg(test)]`, so five of the seven are not
compiled. The kernel implements neither trait; the EL0 components do
(`components/src/designware_ethernet_control.rs`, `designware_ethernet_transport.rs`). Upstream:
six falsified Kani harnesses; host tests; private reporting; no fuzz target is checked in; the
weekly workflow is not opted in (crash inputs would be public).

## designware_mobile_storage 0.1.0-pre.10

All targets, no features. Production is `DirectMemoryAccessRegion` in
`src/internal_direct_memory_access.rs`, with the same four promises plus `barrier` ordering the
controller's accesses, and its `unsafe impl` for the uninhabited `NoDirectMemoryAccess`.
`src/simulator.rs` is `cfg(any(test, feature = "simulator"))`, `src/exported_simulator.rs` is
`feature = "simulator"`, `src/proofs.rs` is `cfg(kani)` and `src/tests.rs` holds no `unsafe`, so
four of the six rows are not compiled. The kernel implements the trait for `Region`
(`kernel/src/designware_mobile_storage.rs`) and reaches its methods from `storage_bench_steps.rs`.
Upstream: 23 Kani harnesses, each falsified, host tests, a fuzz target run by hand, and private
reporting.

## e1000e_ethernet 0.1.0-pre.9

All targets, no features. Production is `DirectMemoryAccessRegion` in `src/data_plane.rs`, with
the four promises above. `src/tests.rs` and `src/platform_controller_hub/tests.rs` are `cfg(test)`;
`src/proofs.rs`, `src/receive_proofs.rs` and `src/ring_proofs.rs` are `cfg(kani)`, so the three
`unsafe impl` rows there are proof-only. The kernel implements the trait at `kernel/src/e1000e.rs`
and drives it from `kernel/src/e1000e.rs`, `e1000e_interrupt_probe.rs` and `e1000e_link_watch.rs`.
Upstream: ten falsified Kani harnesses, host tests, three fuzz targets run by hand, and
private reporting.

## inter_process_communication 0.1.0

All targets, no features. Production is `src/rendezvous.rs`. It holds `unsafe trait Arrival` with
its `unsafe fn arrival` (the node's arrival word), `unsafe fn remove_receiver_unchecked` (the victim
is on this queue now), and the blocks in `queue_to_take`, `queue_sender`,
`sender_no_longer_needs_slot` and `remove_receiver_unchecked`. Each follows the token rule that a
node sits on one queue and outlives it. `src/tests.rs` is `cfg(test)`, `src/test_node.rs` is
`cfg(any(test, kani))`, and `src/verification.rs` and the inline `verification` modules are
`cfg(kani)`, so 31 of the 39 rows outside test modules are test- or proof-only. The kernel
implements `Arrival` for `Thread` (`kernel/src/thread.rs`) and reaches the rest through
`sched/rendezvous.rs`, `notification.rs`, `address_wait.rs`, `timer.rs`, `ipc_tables.rs` and
`preemption.rs`. Upstream: 22 Kani harnesses, each falsified, host tests, and no fuzz target is
checked in; the weekly workflow is not opted in (crash inputs would be public).

## intrusive_queue 0.1.0-pre.2

All targets, no features. Production is `src/lib.rs`: `Node` with its `unsafe fn link`, the
`Unqueued::new` mint, the link accessors, `push_back`, `append`, `pop_front`, `remove`,
`extract_if`, `remove_unchecked`, `Iter::next`, and the four `Send`/`Sync` impls. The token rule is
mint once, outlive the queue, sit on one queue. `mod test_support` is `cfg(any(test, kani))`,
`mod verification` is `cfg(kani)` and `mod tests` is `cfg(test)`, so 29 of the 56 rows outside test
modules are not compiled. The kernel reaches 25, from `cpu.rs`, `sched/switch_decision.rs`,
`placement.rs`, `suspension.rs`, `waking.rs`, `spawning.rs`, `switch.rs`, `thread_table.rs` and
`thread.rs`, `inbox.iter()` in `sched/stall_report.rs`, and `append`, `remove` and `remove_unchecked`
through `inter_process_communication`; it does not call `extract_if`, whose two blocks are the two
unreached production rows. Upstream: six Kani harnesses, each falsified; weekly Miri under Stacked
Borrows, with Tree Borrows run by hand (`MIRIFLAGS=-Zmiri-tree-borrows`); a differential fuzz target
run by hand; and private reporting.

## moho_abi 0.1.0-pre.2

All targets, no features. Production is the page constructors and readers in `clock.rs`,
`counter_frequency.rs`, `current_cpu.rs`, `environment.rs`, `machine_statistics.rs` and
`program_argument.rs`. Each `unsafe fn new` names a mapped, aligned frame of `WORDS` words that
stays mapped for the value's life, with the block that reads it. The `Send`/`Sync` impls say the
page is immutable or atomic. `publish` adds one exclusively written page for the call, and
`atomic_word` an index below `PAGE_WORDS`. The eight `other` rows are the `#[unsafe(...)]`
attributes in four `macro_rules!` bodies in `src/lib.rs`: two in `carry_interfaces`, four in
`carry`, one in `carry_subtree_grants` and one in `carry_owner_grants`. No kernel code invokes any
of the four. Programs in nife invoke the first three, and nothing there invokes
`carry_owner_grants`. Test files are `cfg(test)`, `verification.rs` files are `cfg(kani)`, and
`clock/interleavings.rs` is `cfg(all(test, loom))`. It reaches four: `publish` and its block from
the context switch, and `ClockPage::new` with its `word` block in
`kernel/src/user/clock_service.rs`. Its machine-statistics writer uses only `build_header` and
`word`; the other readers are EL0 code. Upstream: 105 Kani harnesses, falsified; loom models for
`clock`; fuzz targets run by hand; and private reporting.

## page_tables 0.1.0

All three targets, no features, a direct git crate pinned by `rev` (`nifeos/nife#5054`). Production
is `src/mapper.rs`, `src/domain.rs`, `src/next_mapped.rs` and
`src/translation_lookaside_buffer_flush.rs`. `Mapper::new` and `build_identity_domain` are the
`unsafe fn` entry points; `fresh_table`, `map`, `map_block`, `unmap`, `unlink_table`, `translate`,
`walk`, `next_mapped` and domain builder dereference table pointers through
`physical_to_pointer`; `assume_no_stale_entry` discharges a TLB obligation without invalidating.
Nine test-module blocks sit in `src/domain.rs`, `src/geometry_tests.rs`, `src/next_mapped.rs`.
All 16 compile into the kernel; 15 are reached from `kernel/src/iommu.rs` and MMU modules.
Upstream: 40 falsified Kani harnesses, its `proofs` workflow, host tests, Miri, five hand-replayed
patches.

## The claims, and where each unproven one is tracked

No claim here rests on a git crate's `unsafe`; a `SAFETY` comment at each kernel DMA-region impl
carries its obligations, not a proof.

| Claim | The `unsafe` it rests on | What proves it | Where the gap is tracked |
|---|---|---|---|
| A kernel lock gives exclusion and a happens-before edge | `test_and_set_lock`: the guard's `deref` and `deref_mut`, and the lock's `Sync` impl | loom, two and three threads, with a falsification | nothing to track |
| A partition GUID survives the on-disk layout | none | Kani, over safe code | nothing to track |

## Keeping it current

The listing changes with a bump, and `script/lint` says so. A pull request that
moves a listed crate, or adds a crate to the kernel's graph:

1. fails `script/lint` with "sites.tsv is stale";
2. runs `python3 helpers/kernel_dependency_unsafe.py --write` and reads the table's diff;
3. rereads this note for each changed site: reached or not, checked by what, and whether a claim
   moved.

A pinned fact (`PINS`, empty today) fails after step 2, with the claim named.

## EXAMPLES

Three of its lines:

```
$ python3 helpers/kernel_dependency_unsafe.py --summary
designware_ethernet_quality_of_service 0.1.0-pre.8: 7 rows; 2 hand-written outside tests (trait 2); 0 macro expansions; 5 in test modules
device_tree_blob 0.2.0: 5 rows; 5 hand-written outside tests (block 3, fn 2); 0 macro expansions; 0 in test modules
page_tables 0.1.0: 25 rows; 16 hand-written outside tests (block 13, fn 3); 0 macro expansions; 9 in test modules
```

## BUGS

- A person reads the `compiled` and `reached` columns by hand; a kernel change that starts calling
  an unlisted method fails nothing, and the next bump's reread is the only catch.
- This note read the upstream checks at each release commit on 2026-10-26 (UTC); a project can drop
  Miri or a harness without a release.
- Expansions count where a crate invokes its own macro; the kernel invokes none of the listed
  crates' `unsafe`-holding macros. The `test` column knows `#[cfg(test)]` only, so proof-only and
  loom-only sites count as hand-written.
