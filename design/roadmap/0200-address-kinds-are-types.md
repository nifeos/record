---
status: NOT-STARTED
raised: 2026-08-31
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 200. A virtual address and a physical address stop being the same type

The question *"what is wrong with the tree-wide refactor"* has no answer on merit, so the refactor
is a milestone.

**In brief.** Physical and virtual addresses are bare `u64` in every repository that handles them:
nife's kernel and its in-tree crates, the system call crate nifeos/moho_abi, and the partsfoundry
crates that hand a device an address to read or write. Nothing stops code passing one where it means
the other, and the mistake compiles, runs, and passes tests wherever the two happen to be equal.
calef has ratified the three names, and ruled on 2026-11-30 where the types live, what they carry and
how far they reach. *Decisions* below states each.

## The motivating defect, which is recorded rather than hypothetical

`notes/higher-half.md` has it. A test dereferenced the device tree's **physical** address, and the
identity map made it work by accident:

> That's a test dereferencing the device tree's **physical** address. Before, the identity map
> made it work by accident. Now, a low address does not exist, and the mistake faults on the
> spot with the offending address printed.
>
> -- notes/higher-half.md

The same note names the general shape and its consequence: *"an identity map that lingers is an
identity map that hides physical/virtual confusion, right up until userspace shows up and the
confusion becomes a security hole."*

**That is the whole case.** The mistake compiled, ran, passed, and was caught by an accident of the
address space going away rather than by anything asking. A type asks.

This is also the shape DECISIONS §134 (a harness carries a machine-replayable falsification record)
and milestone 191 (did the proofs catch the bugs?) circle. No proof stood where it could see the
defect, and no harness reaches the code; a type prevents it by making it unsayable. AGENTS.md's
ladder puts that at rung one, above a gate and far above a comment.

## The names, ratified 2026-08-31

| type | what it is |
|---|---|
| `VirtualCpuAddress` | virtual, as the CPU sees it |
| `VirtualDeviceAddress` | virtual, as a device sees it: the IOVA the IOMMU translates |
| `PhysicalMemoryAddress` | the one physical reality both translate into |

Two virtual views, one physical fact. The asymmetry says something rather than being untidy:
physical takes no view qualifier because there is only one physical address space, shared by the CPU
and by devices after translation. `notes/iommu.md`'s identity-mapped domain is that statement made
concrete, since `IOVA == PA` there.

Refusals, kept because they are the half a future proposer needs:

- `VirtualAddress` / `PhysicalAddress`, the terms of art, recommended twice by the maintainer and
  declined twice. They carry the recognition that the protected class of §39 (a component is named
  for what it is) exists to preserve, and calef preferred explicitness. calef spent the recognition
  deliberately, and this bullet exists so that the choice does not look inevitable.
- `PhysicalCpuAddress`, incoherent: it asserts a non-CPU physical address exists. It also would
  not have compiled, since `script/lint` runs clippy at `-D warnings` and `upper_case_acronyms`
  rejects `CPU` in a type name.
- `VirtualMemoryAddress`, because an IOVA is a memory address too, so "Memory" fails to
  disambiguate the one kind that needed it.
- `DeviceMemoryAddress`, which parses as *an address of device memory*, meaning MMIO, and hides
  that an IOVA is virtual at all.
- `IoVirtualAddress`, only because it breaks the whose-view parallel and spends an abbreviation.

## The blast radius, measured

Counted on nife `ceec545`, nifeos/moho_abi `c403217` and each partsfoundry repository's `main`. A
function counts when it takes a `u64` or `usize` parameter whose name denotes an address (`va`,
`pa`, `virtual_address`, `physical_address`, `bus_address`, `base`, `root` and their compounds). It
also counts when its own name denotes one and it returns one. A field or a constant counts by the
same test on its name. The count leaves out test and proof files. A name the test misses (`entry`,
`start`, `user_stack_pointer`) is not counted, so the nife rows are a floor. The moho_abi and
partsfoundry rows come from reading the code by hand.

| where | functions (public) | parameters | fields (public) | constants (public) | Kani harnesses in the files |
|---|---|---|---|---|---|
| nife `kernel/src` | 263 (77) | 264 | 44 (18) | 84 (15) | 25 |
| of which `kernel/src/arch` | 148 (44) | 153 | 11 (1) | 31 (7) | |
| of which `kernel/src/user` | 25 (13) | 20 | 17 (14) | 44 (7) | |
| nife `crates/page_tables` | 51 (16) | 47 | 3 (1) | 1 | 38 |
| nife `crates/page_frames` | 5 (5) | 4 | 1 | 0 | 9 |
| nife `crates/memory_regions` | 3 (3) | 2 | 2 | 0 | 17 |
| nife `crates/memory_region_heap` | 7 (3) | 6 | 1 | 1 (1) | 3 |
| nife `crates/direct_memory_access_validator` | 5 (3) | 6 | 1 (1) | 1 | 7 |
| nife `crates/user_mode_runtime` and `uefi_loader` | 12 (6) | 12 | 2 (1) | 1 | |
| the rest of nife (`components`, the contract crates) | 82 (22) | 73 | 42 (24) | 169 (55) | |
| nifeos/moho_abi | 7 (7) | 9 | 0 | 0 | 0 |
| nifeos/moho_abi, `moho_abi::layout` (folded in from partsfoundry/address_space_layout, moho_abi#18) | 5 (5) | 5 | 4 | 6 (6) | 11 |
| partsfoundry/non_volatile_memory_express | 6 (6) | 7 | 0 | 0 | 19 |
| partsfoundry/extensible_host_controller_interface | 4 (4) | 3 | 2 | 0 | 13 |
| partsfoundry/e1000e, designware_ethernet, designware_mobile_storage | one trait method each, the region's address as the device sees it, plus 9 private functions | | 3 | 3 | 38 |
| partsfoundry/clock_contract, counter_frequency_contract, environment_contract, program_argument_contract | one constructor each (4), from the page's virtual address | 4 | 0 | 2 (2) | |
| partsfoundry/file_system_contract, grant_contract | 0 | 0 | 0 | 2 (2) | |
| partsfoundry/static_elf | 0 public | 1 | 2 (2), the segment's `p_vaddr` and `p_paddr` | 0 | 9 |
| partsfoundry/jh7110_clock_and_reset, jh7110_entropy, pci_configuration_space, device_tree_blob | 1 (`Region::new`) | 1 | 5 (5), MMIO bases and the device tree's `Region::start` | 2 (2), MMIO bases | |
| every other partsfoundry crate | 0 | 0 | 0 | 0 | |

nife names 239 Kani harnesses in all, 99 of them in the files above.

Who a change breaks. No partsfoundry crate and not moho_abi is on crates.io, and every one carries
`publish = false`. Tags are pre-releases: moho_abi `v0.1.0-pre.1`; non_volatile_memory_express,
extensible_host_controller_interface and e1000e up to `v0.1.0-pre.5`; designware_mobile_storage
`pre.4`; designware_ethernet and counter_frequency_contract `pre.2`; jh7110_clock_and_reset `pre.1`;
jh7110_entropy `v0.3.0-pre.2`. The rest carry no tag. Every consumer is a pin: nife pins each by
commit, grant_contract and grant_plan pin program_argument_contract, and subtree_scope pins
file_system_contract. A type change breaks only those, and each moves when its pin moves.

`VirtualDeviceAddress` has consumers now. Three driver crates expose the address they hand a device
as a trait method (`bus_address`, `direct_memory_access_bus_address`), and
non_volatile_memory_express and extensible_host_controller_interface take the same address under a
`physical_address` name. Under `kernel/src/iommu.rs`'s identity domain the two are equal, which is
the assumption the type makes visible; under milestone 143 (silicon IOMMU) they differ, and the
`physical_address` spelling becomes wrong.

## Where the types stop

System call arguments are `u64` by ABI, so the wrappers cannot cross the system call boundary as
values. moho_abi's Rust functions can take them, because the word on the wire is the same: the
conversion is the wrapper's own, and nothing moves in the numbers, so moho_abi's `VERSION` stays
where it is. On the kernel side the conversion belongs at the entry point, once, where a reader can
see the untyped word becoming a typed address and check the claim the conversion makes. Everything
above that line takes the types; nothing below it can.

Translation is not the types' business. Only a mapping knows which physical address a virtual one
reaches, so `phys_to_virt` and `virt_to_phys` stay in each `arch/*/mmu.rs` and in `page_tables`,
taking one kind and returning the other.

## The plan

Each step lands in the repository that owns the code, through that repository's queue, and the
repository that pins it moves in a separate pull request citing the landed commit. No step adds a
wrapper that its own mapping or device signatures do not take.

1. The types crate `memory_address_kinds` lands in partsfoundry/memory_address_kinds and takes a
   pre-release tag (decisions 1 to 3 say where it lives, its name and what it carries). It derives `kani::Arbitrary` under `cfg(kani)`, which needs no dependency
   because Kani supplies the crate, so a converted harness writes `kani::any::<VirtualCpuAddress>()`.
2. In parallel, each upstream crate takes the types and tags a pre-release. moho_abi moves in one
   breaking crate release (decision 4), and `moho_abi::layout`, which folded into moho_abi in
   moho_abi#18, takes the types in the same release, so that the layout's addresses take them with
   the rest. The four page contracts and the two contracts with a
   page address follow, and so do the five driver crates, at the address they hand a device
   (decision 5).
3. nife, first pull request: `page_tables`, `page_frames`, `memory_regions`, `memory_region_heap`
   and `direct_memory_access_validator` take the types, and `kernel/src/arch/*/mmu.rs`,
   `kernel/src/iommu.rs` and the region code follow. This is the mapping core, and it needs only
   step 1.
4. nife, second pull request: bump the moho_abi pin, convert at the system call entry, and type
   `kernel/src/user`, `user_mode_runtime` and `components`.
5. nife, third pull request: bump the pins of the step 2 crates and type the services that call
   them.
6. basalt bumps its nife pin to the commit step 5 lands.

Steps 3 to 5 run back to back while `kernel/src` is quiet. `kernel/src/user/tests.rs` is the merge
hotspot AGENTS.md names. The maintainer holds new lanes in `kernel/src` for the length of those
three pull requests, and each waits for the open ones there to land first.

## Kani

The newtype costs the prover nothing measurable. A probe crate states the `run_end_virtual_address`
property of milestone 193 (put `kernel/src` within reach of the prover) twice, once on bare
`u64` and once through a `repr(transparent)` `VirtualCpuAddress`, both in `u128` so neither harness
repeats its implementation back at itself. A second pair packs an Sv39 leaf entry from a
`PhysicalMemoryAddress` and takes a table index from a `VirtualCpuAddress`, the shape of
`page_tables`' format code. On Kani 0.68.0 with CBMC 6.11.0, all four verify: 0.179 s bare and
0.158 s typed for the run end, 0.114 s bare and 0.134 s typed for the entry and the index. The
difference is noise against `script/verify`'s minutes.

What the probe settles for whoever builds this:

- `kani::any()` needs no new shape. `VirtualCpuAddress::new(kani::any())` generates the raw
  `u64` symbolically and wraps it. The `Arbitrary` derivation in step 1 reads better across 99
  harnesses in nife and 90 in the partsfoundry crates the plan touches.
- No unwind or bound effects. The arithmetic is identical to the solver either way, which is what
  `repr(transparent)` promises about layout.

## Prior art

Read from source.

- The `x86_64` crate (`src/addr.rs`, 0.15.5): `VirtAddr(u64)` and `PhysAddr(u64)` with a private
  field, inside the whole crate. `new` panics on a non-canonical address, `try_new` refuses it,
  `new_truncate` sign-extends; `as_u64` is the way back, and there is no `From<u64>`. It has
  `Add<u64>`, `Sub<u64>`, a distance from `Sub<VirtAddr>`, `align_up`, `align_down`, `is_aligned`
  and pointer conversions on the virtual kind. The mapper takes the types (`Translate::translate`
  takes a `VirtAddr`, a `PhysFrame` is built from a `PhysAddr`), and both types implement
  `kani::Arbitrary` under `cfg(kani)`. There is no device-address type.
- `memory_addr` from ArceOS (0.4.1): one macro mints `PhysAddr(usize)` and `VirtAddr(usize)`, in a
  small crate of its own. `from_usize` and `From<usize>` construct with no check; `MemoryAddr`
  gives alignment and the `checked_`, `wrapping_` and `overflowing_` arithmetic, and `AddrRange`
  gives ranges. No device-address type and no Kani.
- Redox (`rmm`, in the kernel tree): `PhysicalAddress(usize)` and `VirtualAddress(usize)`, `new`
  and `data`, one inherent `add` that can overflow, and nothing else. `Mapper::map_phys` takes both.
- rust-sel4 (`crates/sel4`): no address types; `frame_map` takes `vaddr: usize`, and an untyped's
  physical address is a `usize`. A device region is a flag on the untyped, not a type.
- Theseus (`kernel/memory_structs`, not published): `VirtualAddress(usize)` and
  `PhysicalAddress(usize)`, `new` refusing a non-canonical value and `new_canonical` forcing one,
  saturating arithmetic. The mapper takes them and the page size is a type parameter on `Page` and
  `Frame`.
- Hubris (`sys/abi`): one `Addr(usize)` for a task's address crossing the system call boundary,
  with `checked_byte_add` only. The kernel's region descriptors are plain `usize`.

Where nife differs. No one of them has a device-view type, so `VirtualDeviceAddress` has no model
to copy. Most use `usize`; nife's ABI word, its page-table entries and its device descriptors are
64 bits on every ISA it targets, so a `u64` inner keeps a host test build from truncating a physical
address. The canonical check those crates make at construction depends on the paging mode (Sv39 or
Sv48, four or five levels), so here it stays in `page_tables`' format code, where `is_in_half`
already makes it.

## Reuse

This milestone considered taking `x86_64`'s types and refused them: they are one ISA's, with that
ISA's canonical rule built into the constructor, inside a crate nothing else here needs. It refused
`memory_addr` too: `usize` inside, `From<usize>` making the conversion silent, no device view, and
the names §39 declined above.

## Decisions

Ruled by calef on 2026-11-30, in this order, since each later one assumes the earlier.

1. **Where the types live.** A new crate with no dependencies, in its own partsfoundry repository,
   `partsfoundry/memory_address_kinds`, which now exists. nife, moho_abi and the driver crates pin
   it. More than one repository uses it, which passes the test of §151 (the goal of the repository
   split is independent release and third-party programs) for a repository of its own, and
   partsfoundry holds the reusable parts. Inside moho_abi, a driver crate would depend on one
   kernel's system call crate to name a physical address. A copy per crate makes two
   `PhysicalMemoryAddress` types that do not unify, so every seam unwraps, which is the failure the
   first BUGS entry names. The cost: moho_abi's public API carries the crate's types, so a breaking
   release of the crate is a breaking release of moho_abi.
2. **The crate's name.** `memory_address_kinds`. Considered: `address_kinds`, after this
   milestone's title; `memory_address`, which reads as ArceOS's `memory_addr`; `typed_address`,
   which names the mechanism rather than the thing; `machine_address`, which says nothing about
   kinds.
3. **What the types carry.** The restrictive set, since an addition later is compatible and a
   removal is not. Each type is `repr(transparent)` over `u64`. It has `const fn new(u64)`,
   unchecked, and `const fn get(self) -> u64`, std's `NonZeroU64` spelling. It has `checked_add`
   and `checked_sub` by a byte count, and for alignment `is_multiple_of` and
   `checked_next_multiple_of`, std's spellings, plus an aligning-down method whose name is
   provisional. It derives `Copy`, `Eq`, `Ord` and `Hash`, prints `Debug` in hexadecimal, and
   implements `kani::Arbitrary` under `cfg(kani)`. It has no `From` or `Into` in either direction,
   because `.into()` is the silent conversion this milestone removes. It has no operators, since
   `+` wraps in a release build; no conversion between kinds; no pointer conversion; no `Default`.
   The crate's documentation explains why each omission is deliberate, so that a request to add
   one meets the reason.
4. **moho_abi's functions take the types.** Seven wrappers take nine addresses as `u64` (`map`,
   `map_into`, `unmap`, `address_wait`, `address_wake`, and `configure`'s entry, stack pointer and
   thread pointer), and `list` answers one. All of them take the types, in one breaking crate
   release of moho_abi, with its `VERSION` unchanged because no number moves. This is door D10 of
   milestone 1153 (`address_space_layout`'s release review), ruled the same day.
5. **The partsfoundry driver crates take the types.** Wherever a driver hands a device an address,
   that address is a `VirtualDeviceAddress`: in the three `DirectMemoryAccessRegion` traits (e1000e,
   designware_ethernet, designware_mobile_storage) and in the queue, ring and data addresses of
   non_volatile_memory_express and extensible_host_controller_interface. Their `physical_address`
   names change, since the address is the device's view and not necessarily the physical one; the
   exact new names go to a names round. MMIO register bases stay `u64`, as BUGS says, and
   milestone 1194 takes them up. A stranger with their own address type writes one `new` call at
   the seam. None of these crates is on crates.io, so a change now breaks only nife's pins.

## BUGS

- A newtype protects only while the value stays wrapped. If every consumer immediately unwraps,
  the net protection is close to zero. The milestone is worth doing only if the mapping APIs *take*
  the types, and a version that adds wrappers without changing signatures should be rejected as
  worse than nothing, because it looks like a mechanism and is not one.
- It cannot stop a deliberate wrong unwrap, only the silent interchange.
- Nothing here types MMIO addresses, which `notes/unsafe-obligations.md` records
  `gic.rs::initialize` taking on trust, and which are physical addresses being used as virtual ones
  through a mapping. That is the next instance of the same problem and is not in scope; milestone
  1194 takes it up. The MMIO bases in jh7110_clock_and_reset, jh7110_entropy and
  pci_configuration_space, and the device tree's `Region::start`, stay `u64` for the same reason.
- The refactor touches the most delicate code in the project for a benefit that is invisible when
  it works. That is the honest cost, and it is why the sequencing constraint above is not optional.

## Index row

"What is wrong with the tree-wide refactor" has no answer on merit. Physical and virtual addresses
are bare `u64` across nife's kernel and in-tree crates, nifeos/moho_abi and the partsfoundry crates
that hand a device an address: at least 428 functions in nife, 7 in moho_abi and about 25 public
items in partsfoundry. The confusion is recorded rather than hypothetical: `notes/higher-half.md`
has a test dereferencing a physical address that the identity map made work by accident. Names
ratified: `VirtualCpuAddress`, `VirtualDeviceAddress`, `PhysicalMemoryAddress`. Decided 2026-11-30:
the types live in the new dependency-free crate `memory_address_kinds` in its own partsfoundry
repository, carry a restrictive set, and reach all of moho_abi's wrappers (one breaking release,
`VERSION` unchanged) and the driver crates' device-facing addresses. Kani is clear: the wrapper costs the prover nothing measurable.
