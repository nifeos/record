# Prior art: an appendix to milestone 200

An appendix of [milestone 200 (a virtual address and a physical address stop being the same
type)](../0200-address-kinds-are-types.md).

Read from source.

- The `x86_64` crate (`src/addr.rs`, 0.15.5): `VirtAddr(u64)` and `PhysAddr(u64)` with a private
  field, inside the whole crate. `new` panics on a non-canonical address, `try_new` refuses it,
  `new_truncate` sign-extends; `as_u64` is the way back, and there is no `From<u64>`. It has
  `Add<u64>`, `Sub<u64>`, a distance from `Sub<VirtAddr>`, `align_up`, `align_down`, `is_aligned`
  and pointer conversions on the virtual kind. The mapper takes the types (`Translate::translate`
  takes a `VirtAddr`, a `PhysFrame` takes a `PhysAddr`), and both types implement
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
