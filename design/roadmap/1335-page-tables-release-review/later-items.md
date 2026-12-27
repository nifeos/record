# P1 and P2: before the first release, and what may follow

An appendix to [the milestone](../1335-page-tables-release-review.md).

## P1: before the first release

### P1-1. Common traits are missing

Verified in source (C-COMMON-TRAITS, C-DEBUG).
The six format marker types `Aarch64`, `Sv39`, `Sv39Mae`, `Ia32e`, `Vtd` and `AmdVi` derive no
trait. `Flags`, `Half`, `PageSize`, `MapError`, `WalkStep`, `WalkEnd`, `NextMapped`,
`DirectMemoryAccessRegion` and `TranslationLookasideBufferFlush` derive no `Hash`. `PageTable`
derives `Clone` alone and has no `Debug` or equality. `Walk` derives `Debug`, `Clone` and `Copy`,
and has no equality or `Hash`. `PageSize` has `Ord`; `Flags`, `Half` and the other value types do
not. `memory_address_kinds`' three address types derive `Clone`, `Copy`, `PartialEq`, `Eq`,
`PartialOrd`, `Ord` and `Hash`. Change: derive `Debug`, `Clone`, `Copy`, `PartialEq`, `Eq` and
`Hash` on the six format markers; derive `Hash` on the nine value types. Implement `Debug`,
`PartialEq`, `Eq` and `Hash` on `PageTable`, with a short `Debug` that does not print all 512
entries. Add `PartialEq`, `Eq` and `Hash` to `Walk`. Door: two-way, because the impls are
additive. Effort: S.

### P1-2. The crate page and most public items have no example

Verified in source (C-CRATE-DOC, C-EXAMPLE, C-QUESTION-MARK).
The crate page in `src/lib.rs` gives the overview and limits and has no example. Only `Flags`,
`is_user_page_virtual_address`, `Mapper::map`, `Mapper::unmap` and `Mapper::next_mapped` have an
`# Examples` section. The README example runs in the README alone, because `src/lib.rs` does not
include it. The README example and the source examples call `unwrap`; no example returns a `Result`
with `?`. `PageTable`, `PageFormat`'s methods, `PageSize`'s methods, `Mapper::new`, `map_block`,
`map_span`, `map_range`, `unlink_table`, `translate`, `walk`, the flush token's methods, the domain
functions, the six format types and the two format helper modules have no example.
Change: put a worked example on the crate page, add one to each public entry point a caller starts
from, and show `?` in an example that returns a `Result`. Door: two-way. Effort: M.

### P1-3. No fallible function has an `# Errors` section

Verified in source (C-FAILURE, §329 (one error convention for the library crates) rule 8).
Eight public functions return a `Result`: `Mapper::map`, `Mapper::map_block`, `Mapper::map_span`,
`Mapper::map_range`, `Mapper::unmap`, `Mapper::next_mapped`, `domain::grant_pages` and
`domain::build_identity_domain`. None has an `# Errors` section. Rule 8 of §329 asks each
fallible function's `# Errors` section to list the variants it returns. `aarch64-paging` documents
each refusal in its `# Errors` section, and the release review of 1334 found the same gap in
`jh7110_clock_and_reset` before that crate added them.
`PageFormat::index` and `AmdVi::table_entry` panic in a debug build for a `level` at or above `LEVELS`, with no `# Panics` section.
Change: add `# Errors` to each of the eight, listing the `MapError` variants it returns, and say
which input causes each. Add `# Panics` to `index` and `table_entry`. Door: two-way. Effort: S.

### P1-4. The package ships the repository's own files

Verified by a run (C-METADATA).
The manifest has no `include` list and no `documentation` key. The scratch clone's
`cargo package --list --allow-dirty` names 112 files, including `.github/`, `.githooks/`, `CONTRIBUTING.md`,
`SECURITY.md`, `deny.toml`, `_typos.toml` and `rustfmt.toml`. The release review of 1332 found the
same gap in `jh7110_watchdog`, and the release review of 1334 in `jh7110_clock_and_reset_devices`.
Change: add an `include` list of `/src/**`, `/tests/**`, `/docs/**`, `/falsifications/**`,
`/host-test-falsifications/**`, `/README.md`, `/CHANGELOG.md`, `/LICENSE-APACHE` and `/LICENSE-MIT`, and set
`documentation = "https://docs.rs/page_tables"`. Door: two-way. Effort: S.

## P2: may follow

### P2-1. Types from `memory_address_kinds` 0.1.0-pre.1 appear in signatures

Verified in source (C-STABLE).
`PhysicalMemoryAddress` is the type of every physical address in the interface, and
`VirtualCpuAddress` and `VirtualDeviceAddress` are the kinds `Mapper`, `NextMapped` and
`TranslationLookasideBufferFlush` take or return. `memory_address_kinds` is version 0.1.0-pre.1,
pinned by a git tag, and has no crates.io release. A breaking release of that crate changes this
crate's public interface, and this crate cannot publish until that crate does. The release reviews
of 1332 and 1334 kept the same item for their 0.x dependencies. Change: none before
`memory_address_kinds` reaches 1.0; the dependency is the shared crate of decision 1 of milestone
200, not a candidate for a fold. Door: two-way for this crate's interface, an addition or a
dependency update. Effort: L.

### P2-2. No Kani harness names `Sv39Mae` or the AMD-Vi leaf and directory entries

Verified in source.
The README's "What is proven" section says no harness names `Sv39Mae` or the AMD-Vi leaf and
directory entries yet. `Sv39Mae` adds bits 63:60 to every leaf and block, and `AmdVi` has separate
leaf, directory and device-table encodings. The leaf and directory reserved-bit checks for
`AmdVi` are host tests; the device-table entry has a harness. `Sv39` and `Vtd` each have a
reserved-bit harness over every address and flag combination. Change: add a `Sv39Mae` harness that
asserts its memory type is the one its input names and leaves the standard Sv39 bits alone. Add an
`AmdVi` harness that no leaf or directory sets a reserved bit, and add a falsification patch for
each.
Door: two-way, an addition. Effort: M.
