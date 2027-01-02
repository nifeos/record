# P1 and P2: before the first release

An appendix to [the milestone](../1250-memory-address-kinds-outside-review.md), whose item form,
effort scale and doors this follows.

## P1: before 0.1.0

1. The README names Kani 0.68.0, and CI now uses 0.69.0. At `72e04d5`, the README's "Running the
   proofs" section tells a reader to install `kani-verifier --version 0.68.0` and says CI uses
   0.68.0. The template pin is v41 (`a17ba52b6c3e8173e6ef4c0b7d52807f0c43752b`), whose
   `.kani-version` is `0.69.0`, and proofs run
   [53101186576](https://github.com/partsfoundry/memory_address_kinds/actions/runs/53101186576)
   installed kani-verifier 0.69.0 and verified all six harnesses. The timings beside the version,
   about four minutes on 80 cores with the slowest harness near three minutes, came from the
   2026-12-08 stranger run with 0.68.0. Fix: name 0.69.0 in both sentences, re-measure plain
   `cargo kani` on 0.69.0, and update the timings if they differ. The 2026-12-08 run record stays as
   it is, since it records that run. S. Two-way.

2. The caller workflows lag the v41 scaffold. The pins are v41, yet the caller workflows differ from
   `scaffold/caller-workflows/` in v41. `arm.yml` triggers on `[opened, reopened, synchronize]`
   without `ready_for_review` and carries older comments. `label.yml` triggers on `[opened, reopened,
   synchronize]` without `edited` and lacks the `if: github.event.action != 'edited' ||
   github.event.changes.base` guard. `stale-pull-requests.yml` is absent, `weekly.yml` and `fuzz.yml`
   carry older comments, and `proofs.yml` lacks `require-falsification-regions: true`, which item 3
   sets. `ci.yml`'s `targets` and `allow-unpublished: true`, and `mutation.yml`'s cron, are
   crate-specific and stay. Fix: copy the v41 scaffold caller workflows for `arm.yml`, `label.yml`,
   `weekly.yml`, `fuzz.yml` and the new `stale-pull-requests.yml`, with the v41 pin
   `a17ba52b6c3e8173e6ef4c0b7d52807f0c43752b`, and keep the crate's `ci.yml`, `mutation.yml`,
   `hold.yml`, `release.yml` and `ruled.yml`. XS. Two-way.

3. Six falsification patches carry no `Region:` line. At `72e04d5`,
   `python3 helpers/falsify.py --check --require-regions` from a crate-workflows v41 checkout reports
   that each of the six patches under `falsifications/` carries no `Region:` line, so its hunks are
   held to line numbers. The proofs run's falsify plan logs the same six warnings. Fix: from a
   crate-workflows v41 checkout, run `python3 helpers/falsify.py --record <harness>` for each of the
   six harnesses: `verification::checked_add_is_the_exact_sum`,
   `verification::checked_sub_is_the_exact_difference`,
   `verification::alignment_methods_never_panic`,
   `verification::alignment_methods_are_exact_for_powers_of_two`,
   `verification::alignment_methods_are_exact_near_zero` and
   `verification::alignment_methods_are_exact_near_the_top`. The command writes each patch's hunk
   headers and `Region:` line from the source. Then set `require-falsification-regions: true` under
   the `with:` of `proofs` in `.github/workflows/proofs.yml`, and confirm the falsify replays still
   turn all six harnesses red. XS. Two-way.

8. The crate documentation puts MMIO register addresses out of scope and calls
   `VirtualDeviceAddress` a bus address. At `72e04d5`, `src/lib.rs` says register addresses of
   memory-mapped input and output are out of scope, and the README's "What it leaves out" list has
   the same bullet. A ruling of 2027-01-02 (UTC) on
   [nifeos/nife#5564](https://github.com/nifeos/nife/issues/5564) holds that the machine has one
   physical address space and that a register address is a `PhysicalMemoryAddress`. A
   [note of the same day](https://github.com/nifeos/record/issues/728#issuecomment-8301134761) asks
   for narrower `VirtualDeviceAddress` wording that does not claim PCI BAR addresses. At
   `72e04d5`, `src/lib.rs` and the README say some sources call it an I/O virtual address or a bus
   address. Fix: state in `src/lib.rs` and the README that a register address is a
   `PhysicalMemoryAddress` and remove the out-of-scope text, and narrow the wording of
   `VirtualDeviceAddress` in both so that it does not call a PCI BAR address a
   `VirtualDeviceAddress`. Keep the `bus_address` doc alias, `bus_dma(9)`'s word for the device's
   view. XS. Two-way.

9. The crate still calls `checked_previous_multiple_of` provisional. At `72e04d5`, `src/lib.rs`
   marks the method "The name is provisional." on all three types, and the README says it in the
   method list and in its BUGS section. A ruling of 2027-01-02 (UTC) on
   [nifeos/record#1129](https://github.com/nifeos/record/issues/1129#issuecomment-8300745224)
   ratifies the name and the `align_down` doc alias, so the method is no longer provisional. Fix:
   remove "The name is provisional." from the three method docs and the README's method list, and
   remove the provisional-name bullet from the README's BUGS section. XS. Two-way.

10. The four additions ruled into 0.1.0 under
    [partsfoundry/memory_address_kinds#32](https://github.com/partsfoundry/memory_address_kinds/issues/32)
    are unbuilt: `strict_add` (name provisional), `checked_distance_from` (name provisional), a
    comparison that works in a `const` (name open) and `core::fmt::LowerHex`. A ruling of
    2027-01-02 (UTC) puts them in 0.1.0, and the review's addendum reads them. `strict_add` takes
    the spelling and meaning of the standard library's method of that name, which is unstable at
    the crate's 1.85 minimum Rust version and through 1.90. The crate computes the answer itself
    and panics on overflow in every build. `checked_distance_from` carries item 5 and
    answers a byte distance from another address of the same kind. The `const` comparison serves
    `moho_abi::layout`'s comparisons in item 6, where a `const fn` cannot call the derived `Ord`. `LowerHex` prints the bare word in hexadecimal as `u64` does, while `Debug` keeps
    the type name. Fix: build the four as partsfoundry/memory_address_kinds#32 asks, with tests, a proof where the crate proves its
    neighbors, documentation of the behavior at the edges, and the three names ratified before
    0.1.0. S. Two-way.

## P2: before 0.1.0

4. The manifest, accepted words, README section order and fuzz note. `Cargo.toml` carries
   `categories = ["no-std", "embedded", "os", "memory-management"]` and no `no-std::no-alloc`
   category. Its `[lints.rust]` sets `unsafe_op_in_unsafe_fn = "warn"` and no `unsafe_code =
   "forbid"`, and `src/lib.rs` carries no `#![forbid(unsafe_code)]`, though the README says the crate
   contains no `unsafe` code. `abbreviations.py` reports that `formatter` and `hasher` are not
   words, and `.github/accepted-words` has no entry for either. The README's `## Documentation`
   section follows `## How it differs from other address crates`, where the template's
   `readme_sections.py` (report only) places it after `## What is proven` and before `## BUGS`. The
   repository has a `fuzz.yml` caller and no `fuzz/` directory, and `CONTRIBUTING.md` does not say
   why none applies. Fix: add `no-std::no-alloc` to `categories` and `unsafe_code = "forbid"` under
   `[lints.rust]`, add the lines `formatter  core::fmt::Formatter spells it so` and
   `hasher  core::hash::Hasher spells it so` to `.github/accepted-words`, move `## Documentation` after
   `## What is proven` and before `## BUGS`, and state in `CONTRIBUTING.md` why no fuzz target
   applies, or add one. The API decodes no bytes, and the proofs and unit tests cover its methods.
   XS. Two-way.

5. The types have no checked address-difference method. Each type has `checked_add(bytes)` and
   `checked_sub(bytes)` by a byte count, and no method subtracts one address of the same kind from
   another. Every prior art source offers one: `x86_64`'s `Sub<VirtAddr> for VirtAddr -> u64`,
   `memory_addresses`'s `Sub<T> for T -> RAW`, `memory_addr`'s `checked_sub_addr`,
   `aarch64-paging`'s `Sub -> usize`, and Hafnium's `pa_difference`. In this project,
   `moho_abi::layout` calls `.get()` 46 times in `src/layout.rs` and 14 in `src/layout/verification.rs`,
   many for comparisons and arithmetic between two addresses, and the nife mapping core and system
   call handlers unwrap at page arithmetic (item 6). Fix: add a checked address-difference method on
   each type that takes another address of the same kind and answers `Option<u64>`, `None` when the
   other is above the receiver. A ruling of 2027-01-02 (UTC) puts the method in 0.1.0 under
   [partsfoundry/memory_address_kinds#32](https://github.com/partsfoundry/memory_address_kinds/issues/32),
   with the provisional name `checked_distance_from`; the names round under condition 2 of
   [the first-publish appendix](../0200-address-kinds-are-types/first-publish.md) ratifies it. S.
   Two-way.

## P2: before the publish

6. The consumer seams unwrap at entry. The public boundaries take the types, and each consumer
   calls `.get()` at its first line and passes `u64` on, so inside it a virtual address and a
   physical one are again the same type. The counts are in [The consumers](../1250-memory-address-kinds-outside-review.md#the-consumers):
   `e1000e_ethernet` 3, `designware_ethernet_quality_of_service` 9, `designware_mobile_storage` 3,
   `non_volatile_memory_express` 11, `extensible_host_controller_interface` 14, `moho_abi` 46 in
   `src/layout.rs` and 14 in `src/layout/verification.rs`, and nife's system call handlers and mapping
   core across the three architectures. Fix: in each consumer, keep the type through the arithmetic
   and comparisons, using `Ord`, `checked_add`, `checked_sub` and `is_multiple_of`, and call
   `.get()` only where a hardware register, a pointer or a device word needs a bare integer. In a
   `const fn`, `Ord`, `PartialEq` and the other derived traits cannot be called, so a comparison
   there still needs `.get()`; the `const` comparison of [partsfoundry/memory_address_kinds#32](https://github.com/partsfoundry/memory_address_kinds/issues/32)
   answers `moho_abi::layout`'s comparisons. In nife, start with `phys_to_virt` and `virt_to_phys`
   and the system call handlers' page arithmetic. In the driver crates, start with each
   `DirectMemoryAccessRegion` consumer's descriptor-address arithmetic. M across nife, `moho_abi`
   and the five driver crates, S per crate. Two-way. The brief did not name `page_tables`,
   `page_frames`, `memory_region_heap`, `user_mode_runtime`, `ext4`, `caretaker_start_conventions`,
   `display`, `display-terminal`, the reference USB host controller of `universal_serial_bus_host` or
   the crates of nife outside `kernel/src`, which also take the crate. The review read none of them,
   and [nifeos/record#1136](https://github.com/nifeos/record/issues/1136) reads them.

## P2: at the release

7. The release commit of step 16 of
   [the crate move](../../../notes/crate-move.md#publication-and-consumption-by-version) carries
   the changes only it can make. Those are removing `publish = false` from `Cargo.toml` and
   `allow-unpublished: true` from `.github/workflows/ci.yml`, setting the version to `0.1.0`, adding
   `documentation = "https://docs.rs/memory_address_kinds"` to `Cargo.toml`, the `cargo add
   memory_address_kinds` line in the README, and collapsing the pre-release changelog section under
   the `0.1.0` heading with its date. The crates.io and docs.rs badges belong to step 20.
   [The publishing rule](../../../notes/first-publish.md) treats those changes as the release's own
   work. The review also puts the `documentation` key there, since docs.rs has no page until the
   first publish. XS. Two-way.
