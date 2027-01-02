---
status: BUILT
raised: 2026-08-31
built: 2026-12-31
delivered_by: partsfoundry/designware_ethernet_quality_of_service#23, partsfoundry/designware_mobile_storage#104, partsfoundry/e1000e_ethernet#61, partsfoundry/extensible_host_controller_interface#79, partsfoundry/extensible_host_controller_interface#81, partsfoundry/non_volatile_memory_express#101, partsfoundry/page_frames#11, partsfoundry/page_tables#29, partsfoundry/page_tables#30, nifeos/basalt#409, nifeos/caretaker_start_conventions#8, nifeos/caretaker_start_conventions#20, nifeos/ext4#26, nifeos/file_system_fixture#9, nifeos/memory_region_heap#10, nifeos/memory_region_heap#11, nifeos/moho_abi#50, nifeos/moho_abi#100, nifeos/nife#4268, nifeos/nife#4712, nifeos/nife#5226, nifeos/nife#5227, nifeos/nife#5229, nifeos/nife#5235, nifeos/nife#5245, nifeos/nife#5249, nifeos/nife#5253, nifeos/nife#5276, nifeos/nife#5280, nifeos/nife#5299, nifeos/nife#5329, nifeos/nife#5337, nifeos/nife#5351, nifeos/nife#5408, nifeos/nife#5425, nifeos/nife#5427, nifeos/nife#5472, nifeos/nife#5498, nifeos/nife#5537, nifeos/nife#5538, nifeos/record#927, nifeos/subtree_scope#40, nifeos/user_mode_runtime#31
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 200. A virtual address and a physical address stop being the same type

The question *"what is wrong with the tree-wide refactor"* has no answer on merit, so the refactor
is a milestone.

**In brief.** Physical and virtual addresses were bare `u64` in every repository that handles them
when this milestone was raised. Those were nife's kernel and its in-tree crates, the system call
crate nifeos/moho_abi, and the partsfoundry crates that hand a device an address to read or write.
Nothing stopped code passing one where it meant the other, and the mistake compiled, ran, and passed
tests wherever the two happened to be equal. calef has ratified the three names, and ruled on
2026-11-30 where the types live, what they carry and how far they reach. *Decisions* below states
each.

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
  for what it is) exists to preserve, and the ruling preferred explicitness. The ruling spent the recognition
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
| nifeos/moho_abi, `moho_abi::layout` (folded in from address_space_layout, moho_abi#18) | 5 (5) | 5 | 4 | 6 (6) | 11 |
| partsfoundry/non_volatile_memory_express | 6 (6) | 7 | 0 | 0 | 19 |
| partsfoundry/extensible_host_controller_interface | 4 (4) | 3 | 2 | 0 | 13 |
| partsfoundry/e1000e_ethernet, designware_ethernet_quality_of_service, designware_mobile_storage | one trait method each, the region's address as the device sees it, plus 9 private functions | | 3 | 3 | 38 |
| clock_contract, counter_frequency_contract, environment_contract, program_argument_contract | one constructor each (4), from the page's virtual address | 4 | 0 | 2 (2) | |
| file_system_contract, grant_contract | 0 | 0 | 0 | 2 (2) | |
| partsfoundry/static_elf | 0 public | 1 | 2 (2), the segment's `p_vaddr` and `p_paddr` | 0 | 9 |
| partsfoundry/jh7110_clock_and_reset, jh7110_entropy, pci_configuration_space, device_tree_blob | 1 (`Region::new`) | 1 | 5 (5), MMIO bases and the device tree's `Region::start` | 2 (2), MMIO bases | |
| every other partsfoundry crate | 0 | 0 | 0 | 0 | |

nife names 239 Kani harnesses in all, 99 of them in the files above.

Who a change breaks. No one has published memory_address_kinds, so a type change breaks only the
crates that pin it. Every consumer reaches it through a pin: nife pins each crate by commit,
grant_contract and grant_plan pin program_argument_contract, and subtree_scope pins
file_system_contract. Each consumer moves when its pin moves.

`VirtualDeviceAddress` has consumers now. Three driver crates expose the address they hand a device
as a trait method, `direct_memory_access_bus_address`, and extensible_host_controller_interface
names its device addresses the same way. non_volatile_memory_express still calls them
`physical_address`; its names round is
[partsfoundry/non_volatile_memory_express#78](https://github.com/partsfoundry/non_volatile_memory_express/issues/78).
Under `kernel/src/iommu.rs`'s identity domain the two are equal, which is the assumption the type
makes visible; under milestone 143 (silicon IOMMU) they differ, and the `physical_address` spelling
becomes wrong.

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
3. nife, first pull request: `page_tables`, `page_frames` and `memory_region_heap` take the types in
   their own repositories first. nife then moves its pins to them, and
   `direct_memory_access_validator`, `kernel/src/arch/*/mmu.rs`, `kernel/src/iommu.rs` and the
   region code take the types. This is the mapping core, and it needs only step 1. `memory_regions`
   holds page numbers and no address, so it takes no type; `kernel/src/memory_region.rs` converts at
   its edge.
4. nife, second pull request: bump the moho_abi pin, convert at the system call entry, and type
   `kernel/src/user`, `user_mode_runtime` and `components`.
5. nife, third pull request: bump the pins of the step 2 crates and type the services that call
   them.
6. basalt bumps its nife pin to the commit step 5 lands.

Steps 3 to 5 run back to back while `kernel/src` is quiet. `system_tests/src/user.rs` is the
test-wiring hotspot nife's `maintainer` skill names. The maintainer holds new lanes in `kernel/src`
and in that file for the length of those three pull requests, and each waits for the open ones
there to land first.

## Follow-on

- **Done.** The pull requests in `delivered_by` typed the mapping calls, the physical addresses the
  kernel hands out, moho_abi's wrappers and the driver crates' device addresses. basalt's nife pin
  moved in [nifeos/basalt#409](https://github.com/nifeos/basalt/pull/409).
- **Proposed.** The signatures that steps 3 and 4 name and that still take a `u64`:
  `design/roadmap/proposals/the-address-signatures-milestone-200-left-take-the-types.md`.
  [nifeos/nife#5565](https://github.com/nifeos/nife/issues/5565) carries every one.
- **Milestone 1058.** The decision-5 names that call a device's address a physical one stay open for
  partsfoundry/non_volatile_memory_express: milestone 1058 (the outside review's findings land before
  its first release) waits on the names round,
  [partsfoundry/non_volatile_memory_express#78](https://github.com/partsfoundry/non_volatile_memory_express/issues/78).
  extensible_host_controller_interface's names landed in
  [partsfoundry/extensible_host_controller_interface#81](https://github.com/partsfoundry/extensible_host_controller_interface/pull/81)
  and nife's pin to it in [nifeos/nife#5276](https://github.com/nifeos/nife/pull/5276).
- **Milestone 1194.** MMIO register addresses stop being bare `u64`; the block is
  `design/roadmap/1194-typing-mmio-register-addresses.md`.

## Kani

The newtype costs the prover nothing measurable on the probe below. One proof is the exception:
`a_descriptor_mutated_after_validation_cannot_reach_the_device` in `direct_memory_access_validator`.
The type's own ordering makes it more than twice as slow, so the crate's `is_in_region` unwraps both
addresses before it compares them (`crates/direct_memory_access_validator/src/lib.rs`). The review
of [nifeos/nife#5226](https://github.com/nifeos/nife/pull/5226) at `eda308a` measured it at 263 s
with `u64` values and 295 s with the type's `checked_add` and a `u64` comparison. With `u64`
addition and the type's ordering it had no verdict when stopped at 1500 s.

A probe crate states the `run_end_virtual_address`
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
- No unwind or bound effects in the probe. The arithmetic there is identical to the solver either
  way, which is what `repr(transparent)` promises about layout.

## Prior art

No surveyed kernel or crate has a type for a device's view of memory, so `VirtualDeviceAddress` has
no model to copy. [The appendix](0200-address-kinds-are-types/prior-art.md) holds the survey.

## Reuse

This milestone refused `x86_64`'s types: they are one ISA's, with that ISA's canonical rule built
into the constructor. It refused `memory_addr` too: `usize` inside, a silent `From<usize>`, no
device view, and the names §39 declined above.

## Decisions

Ruled by calef on 2026-11-30, in this order, since each later one assumes the earlier.

1. **Where the types live.** A new crate with no dependencies, in its own partsfoundry repository,
   `partsfoundry/memory_address_kinds`, which now exists. nife, moho_abi and the driver crates pin
   it. More than one repository uses it, which passes the test of §151 (the goal of the repository
   split is independent release and third-party programs). Inside moho_abi, a driver crate would
   depend on one kernel's system call crate to name a physical address. A copy per crate makes two
   `PhysicalMemoryAddress` types that do not unify, so every seam unwraps. The cost: moho_abi's
   public API carries the crate's types, so a breaking release of the crate is a breaking release
   of moho_abi.
2. **The crate's name.** `memory_address_kinds`. It names the thing and its kinds.
   `memory_address` reads as ArceOS's `memory_addr`, `typed_address` names the mechanism, and
   `machine_address` says nothing about kinds.
3. **What the types carry.** The restrictive set, since an addition later is compatible and a
   removal is not. Each type is `repr(transparent)` over `u64`. It has `const fn new(u64)`,
   unchecked, and `const fn get(self) -> u64`, std's `NonZeroU64` spelling. It has `checked_add`
   and `checked_sub` by a byte count, and for alignment `is_multiple_of` and
   `checked_next_multiple_of`, std's spellings, plus an aligning-down method,
   `checked_previous_multiple_of` (name ratified 2027-01-02 UTC). It derives `Copy`, `Eq`, `Ord` and `Hash`, prints `Debug` in hexadecimal, and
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
   milestone 1194 (MMIO register addresses stop being bare `u64`) takes them up. None of these
   crates is on crates.io, so a change now breaks only nife's pins.

## BUGS

- A newtype protects only while the value stays wrapped. If every consumer immediately unwraps,
  the net protection is close to zero. The milestone is worth doing only if the mapping APIs *take*
  the types, and a version that adds wrappers without changing signatures should be rejected as
  worse than nothing, because it looks like a mechanism and is not one.
- It cannot stop a deliberate wrong unwrap, only the silent interchange.
- Nothing here types MMIO addresses, which `notes/unsafe-obligations.md` records
  `gic.rs::initialize` taking on trust, and which are physical addresses being used as virtual ones
  through a mapping. That is the next instance of the same problem and is not in scope; milestone
  1194 (MMIO register addresses stop being bare `u64`) takes it up, and its issue is
  [nifeos/nife#5564](https://github.com/nifeos/nife/issues/5564). The MMIO bases in
  jh7110_clock_and_reset, jh7110_entropy and pci_configuration_space stay `u64` for the same
  reason. `device_tree_blob` is out of scope for milestone 1194 and types its own addresses; its
  `Region::start` stays `u64` as the root address space's start.
- The refactor touches the most delicate code in the project for a benefit that is invisible when
  it works. That is the honest cost, and it is why the sequencing constraint above is not optional.

## First publish

[The appendix](0200-address-kinds-are-types/first-publish.md).

## Index row

"What is wrong with the tree-wide refactor" has no answer on merit. Physical and virtual addresses
were bare `u64` across nife's kernel and in-tree crates, nifeos/moho_abi and the partsfoundry crates
that hand a device an address: at least 428 functions in nife, 7 in moho_abi and about 25 public
items in partsfoundry. The confusion is recorded rather than hypothetical: `notes/higher-half.md`
has a test dereferencing a physical address that the identity map made work by accident. Names
ratified: `VirtualCpuAddress`, `VirtualDeviceAddress`, `PhysicalMemoryAddress`. Decided 2026-11-30:
the types live in the new dependency-free crate `memory_address_kinds` in its own partsfoundry
repository, carry a restrictive set, and reach all of moho_abi's wrappers (one breaking release,
`VERSION` unchanged) and the driver crates' device-facing addresses. Kani is clear except for one
proof in the validator crate, which compares unwrapped values because the type's ordering makes it
more than twice as slow.
