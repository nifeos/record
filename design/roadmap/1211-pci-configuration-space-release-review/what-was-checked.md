# What the review read and ran

An appendix to [the milestone](../1211-pci-configuration-space-release-review.md).

## The crate

`partsfoundry/pci_configuration_space` at `911ec372099750ed0bff76ce71d4e23ca509e1db`, version
0.1.0, edition 2024, `rust-version` 1.88, no dependencies and no features. Read in full:
`Cargo.toml`, `README.md`, `CHANGELOG.md` and `src/lib.rs` up to its proof module. Read for their
shape only: the places `src/tests.rs` and the fuzz target call `read_bars`. Listed and not read:
the rest of `src/tests.rs`, the ten Kani harnesses, `fuzz/`, `falsifications/` and `docs/`. The
crate has no `examples/` directory.

## The commands

The commands below ran against a `git archive` export of `911ec372`, with rustc 1.100.1 on a
Linux x86_64 host and a build directory kept apart from the export.

- `cargo build` passes.
- `cargo test`: 41 unit tests and 2 doctests pass.
- `cargo +1.88 test`, the declared minimum: the same 41 and 2 pass.
- `RUSTDOCFLAGS="-D warnings" cargo doc --no-deps` passes.
- `cargo clippy --all-targets` passes with no warning.
- `cargo build --lib` passes for four more targets: `riscv64imac-unknown-none-elf`,
  `aarch64-unknown-none-softfloat`, `x86_64-unknown-none` and the 32-bit
  `i686-unknown-linux-gnu`.
- `cargo package --list --allow-dirty` lists 28 files (P1-6).
- `grep -c must_use src/lib.rs` and `grep -c non_exhaustive src/lib.rs` each print 0 (P1-3,
  P0-5).
- `grep -c '^pub const ' src/lib.rs` prints 41, and `grep -c '^pub const VIRTUAL_IO_'` prints 19
  (P0-10).
- `grep -n 'RefCell' src/tests.rs fuzz/fuzz_targets/*.rs` finds the fake wrapped at three calls of
  `read_bars` in the tests and once in the fuzz target (P0-2).
- The crate has no features, so there is no feature combination to build.

## The comparators read

The review downloaded the `.crate` file of each crate in the prior-art table, at the version the
table gives, and unpacked each apart from the others. The download and reverse-dependency
figures are the crates.io API's answers of 2026-12-01 (UTC) to a client named
`release-review-lane`. The searches were `pci`, `pci configuration` and `ecam`,
sorted by recent downloads.

- `pci_types` 0.10.1 (`src/lib.rs`, `src/capability/`): `PciAddress(u32)` with
  `new(segment, bus, device, function)`, four accessors, `Display` and `Ord`. The trait
  `ConfigRegionAccess` has `unsafe fn read(&self, address, offset: u16) -> u32` and `unsafe fn
  write`. `PciHeader` has `id`, `header_type`, `has_multiple_functions`, `revision_and_class`,
  `status`, `command` and `update_command`. `EndpointHeader` adds `capabilities`, `bar(slot,
  access) -> Option<Bar>` and `interrupt`. `Bar` is `Memory32`, `Memory64` or `Io`, the first two
  with `prefetchable`. `bar` writes all ones without touching the command register and takes the
  size as `1 << readback.trailing_zeros()`. `CapabilityIterator::next` is a `loop` with no hop
  count. `MsiCapability` has `set_enabled`, `set_message_info`, `multiple_message_capable` and
  `has_per_vector_masking`. The crate depends on `bit_field` and `bitflags`, and has no bus walk.
- `virtio-drivers` 0.13.0 (`src/transport/pci/bus.rs`): `PciRoot<C: ConfigurationAccess>` with
  `enumerate_bus(bus) -> BusDeviceIterator`, `capabilities(device_function) ->
  CapabilityIterator`, `bars -> Result<[Option<BarInfo>; 6], PciError>` and `bar_info`. The trait
  has `read_word(&self, device_function, register_offset: u8)`, `write_word(&mut self, ..)` and
  `unsafe fn unsafe_clone`. `bar_info` clears the two decode bits of the command word first, takes
  the size as the two's complement of the mask, and restores both. `BarInfo` is `Memory` or `IO`.
  `BusDeviceIterator` reads all 32 devices and 8 functions of one bus. `CapabilityIterator` stops
  at a next pointer below 64 or not a multiple of 4, and has no hop count. `DeviceFunction` has
  three public fields, `valid()`, `Display`, `Ord` and `Hash`. `DeviceFunctionInfo` has
  `vendor_id` and `device_id`.
- `pcics` 0.3.2, for its shape: `Header::try_from(&[u8])`, and `Capabilities` and
  `ExtendedCapabilities` as iterators over a captured slice (`README.md`, `src/header.rs`,
  `src/capabilities.rs`).
- `pci-driver` 0.1.4, the crate page alone: a `PciDevice` trait for user-space drivers on Linux.
- `tinypci` 0.1.0, `pci` 0.0.1, `pci-info` 0.4.0 and `pci-ids` 0.2.6: measured, not read.

## The systems outside Rust

- Linux v6.12, fetched from the tagged raw addresses. `drivers/pci/probe.c` (3,389 lines; SHA-256
  `d20821bf30b6444f2685c1bdd0adfe15b92d0543c0a6eaf9466bd18a7ecda3e0`): `__pci_read_base` clears
  `PCI_COMMAND_DECODE_ENABLE` before the probe unless `mmio_always_on`, and restores the command
  after. `drivers/pci/pci.c` (6,967 lines; SHA-256
  `396e4c43e38b44ae60322c7761a72db8fa9036128921c1b352545e381c1a875a`): the capability search
  counts down from `PCI_FIND_CAP_TTL`, which `drivers/pci/pci.h` defines as 48. `drivers/pci/irq.c`
  (SHA-256 `eb3d2e6dac3a44ad2eb0bc96a85c3f156e5d8b845dda478f5edb406d54653704`):
  `pci_swizzle_interrupt_pin` returns `(((pin - 1) + slot) % 4) + 1`. GPL; read for its interface
  shape only.
- OpenBSD, fetched from the `master` raw addresses. `sys/dev/pci/pci_map.c`, revision 1.33 (408
  lines; SHA-256 `21b68e1db1699ffe2646975801391e05ebd6742a3aa1e6ddcbb9614b23de9829`):
  `obsd_pci_mem_find` clears `PCI_COMMAND_MEM_ENABLE`, probes and restores. `sys/dev/pci/pci.c`,
  revision 1.132 (1,752 lines; SHA-256
  `ae40d5e5cd709fdb00840ac0d89afdf7ffa61fd1589be205c318fb95623dc422`): `pci_get_capability` stops
  at an offset below `0x40` or not a multiple of 4.

## The benchmark

A scratch crate depending on the export by path, on `pci_types = "=0.10.1"` and on
`virtio-drivers = "=0.13.0"` with no default features. Built with `cargo build --release` and run
three times. The host is an Intel Xeon Platinum 8160 at 2.10 GHz.

The input is one array for bus 0: 256 functions of 64 dwords, where an absent function reads all
ones. Four single-function endpoints sit at devices 1, 2, 3 and 31, each with a capability list of
three entries that ends in MSI-X. Each side reads that array through its own access, a closure, a
`ConfigRegionAccess` or a `ConfigurationAccess`. Each row starts at 64 repeats and doubles until a
pass lasts 50 ms. It then runs seven passes and reports the lowest divided by the repeats, with
`black_box` on the array and on each result.

- List the functions: `walk(1, ..)` summing each vendor, device and class; `PciRoot::enumerate_bus(0)`
  summing the same three; and for `pci_types`, a loop over 32 devices the review wrote with
  `PciHeader::id`, `has_multiple_functions` and `revision_and_class`.
- Find MSI-X: `msix_capability` reading the table size and both offsets;
  `EndpointHeader::capabilities` until `PciCapability::MsiX`, reading the same three; and
  `PciRoot::capabilities(..).find(|c| c.id == 0x11)`, which decodes no field.

## What was not run

- No benchmark on a device or under a hypervisor: the figures measure decode and dispatch.
- Kani, mutation testing, the two fuzz targets and the falsification patches were not run.
- `drivers/pci/bus.c` of Linux was not read: the fetch failed, and the block cites nothing
  from it.
- `tinypci`, `pci`, `pci-info` and `pci-ids` were not read.
- The review did not read `docs/` or the crate's pull requests.
