---
status: PARTIAL
raised: 2026-12-10
milestone_dependencies: 200
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1250. `memory_address_kinds`: what an outside maintainer would fix before its first release

Raised by the outside review of `partsfoundry/memory_address_kinds` at `72e04d5`, the head of its
`main` on 2027-01-01, under [nifeos/record#728](https://github.com/nifeos/record/issues/728), as
step 11a of [the crate move](../../notes/crate-move.md) (run the outside review). The review ran on
DeepSeek V4.1 Flash 1214 and stayed read-only on the crate repository.
What follows is work for the next lanes. An addendum of 2027-01-02 (UTC) reads the crate with the rulings of that day (items 8 to 10). At
`72e04d5`, `check` (run
[53101186603](https://github.com/partsfoundry/memory_address_kinds/actions/runs/53101186603)) and
`proofs` (run
[53101186576](https://github.com/partsfoundry/memory_address_kinds/actions/runs/53101186576)) are
green.

The baseline for this review is milestone 200 (a virtual address and a physical address stop being
the same type), [its block](0200-address-kinds-are-types.md), with its ratified names and its
decisions of 2026-11-30 (UTC), and not its verdict. The review reopens none of those: the three type names, the
crate's name, where the crate lives, the `repr(transparent)` wrapper over `u64` on every target, the
trait surface, and the published behavior of the checked methods. The review read the prior art at
source rather than from the brief's list, and it corrects the list where the source differs.

Reuse: the template `partsfoundry/crate-workflows` at v41
(`a17ba52b6c3e8173e6ef4c0b7d52807f0c43752b`), its `standalone.py`, `shared_copies.py`,
`compared_crates.py` and `falsify.py`, Kani 0.69.0, cargo-mutants, and the crate's own tests,
harnesses and patches. No new tool.

## Goal

A stranger who finds `memory_address_kinds` can tell in one screen what the three types are, why
there are three and not two, and what each leaves out on purpose. That stranger can build, test,
prove and falsify the crate from its README alone. No one-way name, layout or trait ships that a
later release must take back.

## What was checked, and how

- The review read the crate at `72e04d5`, the head of `main` on 2027-01-01. `check` run
  [53101186603](https://github.com/partsfoundry/memory_address_kinds/actions/runs/53101186603) and
  `proofs` run
  [53101186576](https://github.com/partsfoundry/memory_address_kinds/actions/runs/53101186576) are
  green there. The newest weekly run is
  [52343417232](https://github.com/partsfoundry/memory_address_kinds/actions/runs/52343417232),
  green at `1b3dacf` on 2026-12-28 (UTC); no weekly run has run at `72e04d5`.
- The review read every public item against its documentation and the standard library. `new` checks
  nothing, `get` returns the word, and `checked_add` and `checked_sub` answer `None` past either
  end. `is_multiple_of` matches `u64`, `checked_next_multiple_of` delegates to `u64`, and
  `checked_previous_multiple_of` answers `None` only for alignment zero. The derives, hexadecimal
  `Debug` and `kani::Arbitrary` match the README. The 12 unit tests cover all three kinds through
  one table of expectations, including the alignments between the proven ranges.
- The last full mutation run is
  [48403855958](https://github.com/partsfoundry/memory_address_kinds/actions/runs/48403855958),
  dispatched at `708ac40` on 2026-12-09 (UTC): 64 mutants, 46 caught, 18 unviable and 0 missed. The
  scheduled runs
  [49470603274](https://github.com/partsfoundry/memory_address_kinds/actions/runs/49470603274),
  [50864002020](https://github.com/partsfoundry/memory_address_kinds/actions/runs/50864002020) and
  [52366512888](https://github.com/partsfoundry/memory_address_kinds/actions/runs/52366512888) each
  recorded `deferred` and tested no mutant, outside the template's 08:00 to 13:00 UTC window. Since `708ac40`, `src/lib.rs` differs only by a doc comment (`a2f07a6`), and
  `Cargo.toml` and `falsifications/` are unchanged.
- On the source at `72e04d5`, `cargo test` passes 12 unit tests, 3 documentation tests and 2
  `compile_fail` documentation tests. `RUSTDOCFLAGS="-D warnings" cargo doc --no-deps` and
  `cargo clippy --all-targets -- -D warnings` are clean. The library builds for
  `x86_64-unknown-none`, `aarch64-unknown-none-softfloat` and `riscv64imac-unknown-none-elf`, and
  `cargo +1.85 test` passes.
- Kani 0.69.0 (CBMC 6.11.0) verifies all six harnesses: `Complete - 6 successfully verified
  harnesses, 0 failures, 6 total`. The proofs run installed kani-verifier 0.69.0 from the template's
  `.kani-version`, and its kani shard passed. The README still names 0.68.0 (item 1).
- The six falsification patches apply at their exact lines, and the proofs run's two falsify shards
  replay all six red at their own assertions. The template's `falsify.py --check --require-regions` and
  the proofs run's falsify plan report the six missing `Region:` lines (item 3).
- The template pin is v41 (`a17ba52b6c3e8173e6ef4c0b7d52807f0c43752b`). `shared_copies.py check`
  reports no difference, `standalone.py --manifest-dir . --allow-unpublished` passes,
  `compared_crates.py check` reports ok, and the naming helpers refuse none of the 165 names
  (`error_names` refuses none of 5). `abbreviations.py` and `readme_sections.py` (report only)
  report the item 4 findings.
- The review read the prior art at source on 2027-01-01 (UTC) at the versions in the table below;
  the crate's README comparison claims hold at them. The `docs/compared-crates.toml` rows are a
  reading of 2026-12-01, and the weekly compared-crates job is green.

Not run: anything on hardware. The crate holds no register access, no pointer and no driver, so no
hardware check applies. Not verified: the alignment answers for every
pair of 64-bit address and alignment, which the README says the proofs do not cover; the unit tests
check the alignments between the three proven ranges. Performance: not measured, because the types
are `repr(transparent)` wrappers over `u64` with no allocation and no dependency.

## The consumers

The review read the brief's consumers, each at the commit named below (the head of its `main` on 2027-01-01),
and counted its `.get()` calls on the address types in shipped code. The type holds at each public
boundary, and each consumer unwraps at once and works in bare `u64` inside, except where noted.

- `e1000e_ethernet` at `93333eb`: `DataPlane::try_new` unwraps
  `direct_memory_access_bus_address()` once and stores the base as `u64` (`src/data_plane.rs`). The
  flush path unwraps it twice more to compare with the device's base registers
  (`src/platform_controller_hub/flush.rs`). Three `.get()` calls in shipped code.
- `designware_ethernet_quality_of_service` at `a70fb92`: nine `.get()` calls on
  `direct_memory_access_bus_address()` at entry points in `src/bring_up.rs` (2), `src/data_plane.rs`
  (5) and `src/network_interface_controller.rs` (2), and the `u64` then passes on.
- `designware_mobile_storage` at `c08af98`: `InternalDirectMemoryAccess::new` and its error
  formatting unwrap the region's address (`src/internal_direct_memory_access.rs`), and `admit`
  converts it to `u32` at the entry because the IDMAC's descriptors are 32-bit. Three `.get()` calls
  in shipped code.
- `non_volatile_memory_express` at `bd3afc4`: 11 `.get()` calls in shipped code: 5 in
  `src/command.rs` build command and queue words, and 6 in `src/physical_region_page.rs` mask and
  align page addresses. The `physical_address` names are already with milestone 1058 (the outside
  review's findings land before its first release) and partsfoundry/non_volatile_memory_express#78.
- `extensible_host_controller_interface` at `4fb6aa4`: 14 `.get()` calls in shipped code, 7 in
  `src/ring.rs` and 7 in `src/transfer_request_block.rs`, at ring pointer arithmetic and TRB pointer
  fields.
- `moho_abi` at `aba5652`: `src/layout.rs` holds 30 `.get()` calls and
  `src/layout/verification.rs` 9. `Band` and `Window` keep their bounds typed and unwrap them to
  compare inside `const fn`, for example `Band::contains`, `Band::contains_range` and
  `Window::overlaps`, where the derived `Ord` cannot be used. Its system-call wrappers in
  `src/system_call.rs` unwrap once into the call words, because a call word is a `u64`.
- `nife` at `da6b9799d`: the system call entry wraps each `a0` and `words[0]` once in
  `kernel/src/system_call.rs` and `kernel/src/system_call/` (for example `address_space.rs`,
  `page_frame.rs` and `thread_control_block.rs`), and the handlers call `.get()` at reply words and
  page arithmetic (`address_space.rs` and `page_frame.rs`). The mapping core unwraps once in
  `phys_to_virt` and `virt_to_phys` on each architecture (`kernel/src/arch/aarch64/mmu.rs`,
  `kernel/src/arch/riscv64/mmu.rs` and `kernel/src/arch/x86_64/mmu/layout.rs`). Callers then call
  `.get()` at pointer and page-table-entry writes. The mmu modules hold 23 in aarch64, 24 in
  riscv64 and 21 in x86_64. The IOMMU files hold 22 in x86_64, 13 in aarch64 and 19 in riscv64, and
  `kernel/src/memory_region.rs` holds 3.

The verdict: the types protect every seam, since a caller cannot pass a `VirtualCpuAddress` where a
`VirtualDeviceAddress` is wanted, and the driver crates' public traits and constructors take the
types. Inside those consumers the addresses become `u64` again at the first line, so arithmetic can
still mix kinds silently. The exceptions are `moho_abi::layout`, which keeps its bounds typed and
unwraps only in `const fn` comparisons, and the system-call wrappers at the wire. That is item
6.

## Prior art

| where | shape | what a reader coming from it will miss here |
|---|---|---|
| OpenBSD `sys/sys/types.h`, `sys/arch/amd64/include/bus.h` | `vaddr_t` and `paddr_t` are `u_long` typedefs, and `bus_addr_t` is `u_long` beside them; `bus_dmamap_load(9)` fills `bus_dma_segment.ds_addr` | C converts between the three silently, so no type stops a physical address passed as a virtual one |
| NetBSD `sys/arch/amd64/include/types.h`, `sys/sys/bus.h`, `bus_dma(9)` | `paddr_t` is `unsigned long`, and `bus_addr_t` and `bus_dma_segment_t` name the device's view | the machine-independent DMA interface began here, and the three kinds differ by name alone |
| FreeBSD `sys/sys/types.h`, `sys/sys/bus_dma.h` | `vm_paddr_t` and `vm_offset_t` are integer typedefs, and `bus_addr_t ds_addr` is the device's view | the same silent conversion, with the device view separated only by name |
| Linux `include/linux/types.h`, `include/linux/compiler_types.h` | `phys_addr_t` and `dma_addr_t` are integer typedefs, and `__iomem` and `__user` are sparse annotations on pointers | the `sparse` checker separates address spaces at build time, and nothing stops a plain `dma_addr_t` passed as `phys_addr_t` |
| `x86_64` 0.16.0-rc.0, 6,761,189 downloads and 1,323,963 in 90 days, updated 2026-09-24 | `VirtAddr(u64)` and `PhysAddr(u64)` with a private field, `new` panics on non-canonical values and `try_new` refuses one, `Add<u64>` and `Sub<u64>` that panic on overflow, `Sub<VirtAddr>` as a distance, `align_up` and `align_down` for powers of two, pointer conversions and `kani::Arbitrary` | no device-view type; `new` panics on non-canonical values where this crate accepts every `u64`; `align_down` panics on a non-power-of-two, where this crate answers for any alignment; no `Default` |
| `memory_addresses` 0.4.0, 200,813 downloads and 30,660 in 90 days, updated 2026-05-08 | `VirtAddr` and `PhysAddr` over `u64` on three 64-bit targets and `usize` elsewhere, each architecture's canonical `new`, `From<usize>`, `Add` and `Sub` that unwrap on overflow, `Sub<T>` as a distance, bit operators, `checked_add` and `checked_sub` through `MemoryAddress`, no `Default` | no device-view type; `usize` on 32-bit targets; no alignment methods with an `Option` answer |
| `memory_addr` 0.5.0-alpha.const-addr-and-ranges.0, 191,155 downloads and 12,941 in 90 days, updated 2026-10-19 | `PhysAddr(usize)` and `VirtAddr(usize)` from one macro, `From<usize>`, `Into<usize>`, `Default`, `Add` and `Sub` that panic in debug, `checked_`, `wrapping_` and `overflowing_` methods, `checked_sub_addr` as a distance, alignment for powers of two, address ranges, nightly `const` | no device-view type; `Default` hands out address zero; `align_down` masks for a power of two; the alignment methods do not answer `Option` for an alignment of zero |
| `aarch64-paging` 0.12.3, 254,504 downloads and 18,014 in 90 days, updated 2026-10-22 | `VirtualAddress(pub usize)` and `PhysicalAddress(pub usize)` with a public field, `Default`, hexadecimal `Display`, `Add<usize>` and `Sub` | the field is public, so a caller builds one from any integer without a call; `Sub` panics on underflow; `usize`; a page-table crate, so a physical address may be an intermediate physical address under a hypervisor |
| Hafnium 2.16.0 at `dd855159` (`inc/hf/addr.h`) | opaque struct wrappers `paddr_t`, `ipaddr_t` and `vaddr_t`, with `pa_init`, `pa_addr`, `pa_add`, `pa_subtract`, `pa_difference` and the `va_` forms, and no operators | no operators, so every change of kind and every arithmetic step is a named call; it adds a fourth kind, the intermediate physical address `ipaddr_t`, which this crate leaves out |

Read from source at the files above. The strongest BSD model is NetBSD's `bus_dma(9)`, where the
machine-independent DMA interface began: `paddr_t` names the physical address and `bus_addr_t` the
address a device sees, and `bus_dmamap_load(9)` fills `ds_addr` from the mapping. OpenBSD and
FreeBSD carry descendants with the same split. All three are C typedefs, so the split is a naming
rule and the compiler enforces nothing; the mistake that this crate exists to stop compiles in each.
In its place they keep the device address under its own name and route every mapping through
`bus_dma(9)`, where `bus_dmamap_load(9)` produces it and an IOMMU translates it. The confusion has cost real defects: `notes/higher-half.md` records a test that
dereferenced a physical address and worked by accident under the identity map. Linux is the
cross-check: `phys_addr_t` and `dma_addr_t` are distinct names, and the `sparse` checker's `__iomem`
and `__user` annotations enforce address spaces for pointers at build time, not for the scalar
types. A kernel, hypervisor, bootloader or driver from another project would choose these types
over the strongest existing shape: none of the Rust crates has a device-view type, and none
answers alignment for a non-power-of-two with `Option`.

The four questions from the brief, answered:

1. `u64` on every target stays. Most of the Rust crates use `usize` (`memory_addr`,
   `aarch64-paging`, and `memory_addresses` on 32-bit targets), which truncates an address above
   4 GiB there. Page-table entries, device descriptors and IOMMU tables are 64-bit on 32-bit
   machines too. The cost is a cast at the pointer boundary.
2. The omissions stay. `memory_addr` has `From`, `Into`, `Default` and the operators;
   `memory_addresses` has `From<usize>` and the operators; `x86_64` has the operators and pointer
   conversions; `aarch64-paging` has a public field, `Default` and the operators. Each of those
   crates leaves a silent conversion or a panicking operator open. Hafnium, the strictest, wraps
   the addresses in structs with named calls, as this crate does. The README states the reason for
   each omission, and no consumer needed one undone.
3. `VirtualDeviceAddress` stays. `bus_dma(9)`'s `bus_addr_t` and Linux's `dma_addr_t` name the
   device's view without saying which view it is; `VirtualDeviceAddress` pairs with
   `VirtualCpuAddress` and says the kind. The crate's documentation names an I/O virtual address as
   the other sources' word and narrows its bus-address wording so it does not claim PCI BAR
   addresses (item 8); `#[doc(alias = "iova")]` finds it.
4. No fourth kind joins now. Hafnium's `ipaddr_t` is a guest's physical address under a hypervisor,
   and this project has no consumer for one. A new type is an addition, not a change to the three,
   so it can join when a consumer needs it.

## The items

Each item follows [the form of 1321's items](1321-jh7110-audio-output-outside-review.md#the-items),
its effort scale and its doors. The review raised no P0 item. Items 1 to 5, 8, 9 and 10 close
before 0.1.0, item 7 is the release commit's own, and item 6 before the publish. They are in
[the appendix](1250-memory-address-kinds-outside-review/before-the-release.md).

## Decisions

### Decision 1: the aligning-down method name

`checked_previous_multiple_of(alignment)` rounds an address down to the highest multiple of
`alignment` at or below it, and answers `None` only when `alignment` is zero. Milestone 200 built it
with the name provisional. The name pairs with `checked_next_multiple_of`, std's spelling, and
states that the alignment need not be a power of two. The prior art's `align_down` names require a
power of two and panic or wrap on any other alignment.

Ruled 2027-01-02 (UTC) on [nifeos/record#1129](https://github.com/nifeos/record/issues/1129#issuecomment-8300745224):
option A. The method keeps the name `checked_previous_multiple_of` on all three types, with the
`align_down` doc alias. The name is ratified and no longer provisional, and item 9 removes the
crate's provisional wording.

Door: one-way at publish. A caller names the method, so a rename breaks every caller after 0.1.0.

## Open decisions

None.

## Finding status

- Item 1 (P1), the README's Kani version and timings: Open.
- Item 2 (P1), the caller workflows lag the v41 scaffold: Open.
- Item 3 (P1), six falsification patches carry no `Region:` line: Open.
- Item 4 (P2), the manifest, accepted words, README section order and fuzz note: Open.
- Item 5 (P2), no checked address-difference method: Open.
- Item 6 (P2), the consumer seams unwrap at entry: Open.
- Item 7 (P2), the release commit's own changes: At the release. That commit, at step 16 of [the
  crate move](../../notes/crate-move.md#publication-and-consumption-by-version), removes `publish =
  false` and `allow-unpublished: true` and sets the version to `0.1.0`; the crates.io and docs.rs
  badges belong to step 20.
- Item 8 (P1), the MMIO and `VirtualDeviceAddress` documentation: Open.
- Item 9 (P1), the crate still calls the aligning-down method's name provisional: Open.
- Item 10 (P1), the four additions of [partsfoundry/memory_address_kinds#32](https://github.com/partsfoundry/memory_address_kinds/issues/32): Open.
- Decision 1 (P1), the aligning-down method name: Done, option A, ruled 2027-01-02 (UTC) on
  [nifeos/record#1129](https://github.com/nifeos/record/issues/1129#issuecomment-8300745224).

## Done when

- The review ran at a named commit of `partsfoundry/memory_address_kinds`, and its findings replaced
  the brief in this block, in the sibling form.
- Items 1 to 5, 8, 9 and 10 close before 0.1.0, item 7 in the release commit, and item 6 before
  the publish.
- Every finding reads Done, At the move, At the release or Will not fix.
- Decision 1 carries a ruling, and the crate carries what it changes.
- Condition 1 of the first-publish appendix reads met.

## BUGS

- The review compared the types, the proofs and the consumers' seams, not a device.
- The consumer counts and the crates.io figures are a point reading of 2027-01-01 (UTC) and will
  drift.
- The mutation figures are from a run at `708ac40`, the tag's commit, and the scheduled runs since
  recorded `deferred`; `src/lib.rs` differs only by a doc comment.

## Follow-on

- **Recorded.** The open findings are sub-issues of
  [nifeos/record#728](https://github.com/nifeos/record/issues/728): items 1 to 4 in
  partsfoundry/memory_address_kinds#33, items 8 and 9 in
  partsfoundry/memory_address_kinds#34, items 5 and 10 in
  partsfoundry/memory_address_kinds#32, item 7 in partsfoundry/memory_address_kinds#19, and
  Decision 1 in nifeos/record#1129. Item 6 is in nifeos/moho_abi#128, nifeos/nife#5620,
  partsfoundry/e1000e_ethernet#121, partsfoundry/designware_ethernet_quality_of_service#111,
  partsfoundry/designware_mobile_storage#116,
  partsfoundry/non_volatile_memory_express#116 and
  partsfoundry/extensible_host_controller_interface#92;
  nifeos/record#1136 reads the consumers the brief did not name.
- **Milestone 1194.** A ruling of 2027-01-02 (UTC) on
  [nifeos/nife#5564](https://github.com/nifeos/nife/issues/5564) makes a register address a
  `PhysicalMemoryAddress` and gives drivers a register-window type.
  [Milestone 1194 (MMIO register addresses stop being bare `u64`)](1194-typing-mmio-register-addresses.md)
  carries the work.
- **Milestone 1058.** The `physical_address` names that call a device's address a physical one stay
  with milestone 1058 (the outside review's findings land before its first release) and
  partsfoundry/non_volatile_memory_express#78; this review does not duplicate them.
- **Milestone 200.** The signatures that still take a `u64` stay with milestone 200's Follow-on and
  nifeos/nife#5565; item 6 is the other side of that work, in the consumers.

## First publish

Each condition of [the publishing rule](../../notes/first-publish.md), met or open, with its source:
[the first-publish appendix](0200-address-kinds-are-types/first-publish.md).

## Index row

An outside review of `memory_address_kinds` before its first release, with no P0 item. Six P1
items. The README names Kani 0.68.0, the caller workflows lag the v41 scaffold, and six
falsification patches carry no `Region:` line. The documentation puts MMIO register addresses out
of scope and calls `VirtualDeviceAddress` a bus address, the crate still calls the aligning-down
method's name provisional, and four additions of `partsfoundry/memory_address_kinds#32` are
unbuilt. Three P2 items follow: the manifest lacks `no-std::no-alloc` and `unsafe_code = "forbid"`,
the crate has no checked address-difference method, and the consumers unwrap at entry; the release
commit carries its own changes. Decision 1 was ruled option A on
[nifeos/record#1129](https://github.com/nifeos/record/issues/1129) on 2027-01-02 (UTC). The prior art is NetBSD's `bus_dma(9)`, with Linux and four
Rust crates as cross-checks; `u64`, the omissions and `VirtualDeviceAddress` stand. Condition 1 reads open, with items 1 to 6, 8, 9 and 10 Open, item 7
at the release and Decision 1 Done.
