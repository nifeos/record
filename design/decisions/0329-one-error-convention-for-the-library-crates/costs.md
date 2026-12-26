# One error convention: what option A costs, crate by crate

The measured cost behind [option A of the error convention](../0329-one-error-convention-for-the-library-crates.md), read from each crate's `origin/main` on 2026-11-26 (UTC). A script made the counts, and a reading of the source settled what the script could not.

## What the crates do today

Of 51 types and 261 variants in 17 crates, 31 variants in 8 crates use positional fields. 17 types in 8 lack `core::error::Error`, and 16 also lack `Display`. 18 types in 11 lack `#[non_exhaustive]`, and no crate marks a variant. 18 names in 11 do not end in `Error`. Every type derives `Clone`, `Copy`, `PartialEq` and `Eq`, and 15 derive `Hash`. Wrapping takes four forms: `source` only (`file_allocation_table`, `domain_name_system`), both (`e1000e`), rendering only (`designware_mobile_storage`), and neither (`designware_ethernet`).

"D/E" counts types with `Display` and `core::error::Error`; "n_e" counts types marked `#[non_exhaustive]`; "positional" counts variants with data in tuple fields, less a tuple variant that only wraps another error.

| crate | types | variants | D/E | n_e | positional |
|---|---|---|---|---|---|
| `address_space_layout` | 1 | 2 | Display only | 0 | 0 |
| `block_roster_contract` | 2 | 5 | 2/2 | 1 | 0 |
| `capability_table` | 1 | 5 | 1/1 | 0 | 0 |
| `designware_ethernet` | 4 | 12 | 0/0 | 4 | 1 |
| `designware_mobile_storage` | 4 | 31 | 4/4 | 4 | 20 |
| `device_tree_blob` | 1 | 10 | 1/1 | 1 | 4 |
| `domain_name_system` | 2 | 19 | 2/2 | 1 | 1 |
| `e1000e` | 4 | 20 | 4/4 | 4 | 0 |
| `entropy_contract` | 3 | 2, and 2 unit structs | 2/3 | 1 | 0 |
| `environment_contract` | 1 | 3 | 1/1 | 0 | 0 |
| `file_allocation_table` | 15 | 87 | 15/15 | 15 | 2 |
| `grant_plan` | 5 | 51, and 2 unit structs | 0/0 | 0 | 1 |
| `interfaces_note` | 2 | 4, and a struct with public fields | 0/0 | 0 | 1 |
| `line_editor` | 1 | 3 | 0/0 | 0 | 1 |
| `non_volatile_memory_express` | 2 | 2 structs | 2/2 | 2 | 0 |
| `program_argument_contract` | 2 | 1, and a unit struct | 0/0 | 0 | 0 |
| `universal_serial_bus` | 1 | 6 | 0/0 | 0 | 0 |

## Types and variants changed

"name" gives a positional variant named fields, "mark" adds `#[non_exhaustive]`, "traits" adds `Display` and `core::error::Error`, and "rename" follows rule 10.

| crate | what changes | types | variants | renames |
|---|---|---|---|---|
| `address_space_layout` | `Error`; mark the enum and its two struct variants | 1 | 2 | 1 |
| `block_roster_contract` | `TooManyDevices` becomes a marked enum of its two causes (block 1158) | 1 | 2 | 1 |
| `capability_table` | mark the enum | 1 | 0 | 0 |
| `designware_ethernet` | traits on four; one `source`; name 1; mark 4 variants | 4 | 5 | 0 |
| `designware_mobile_storage` | name 20; stop rendering 7 wrappers (2 among the 20); two `source` | 4 | 25 | 1 |
| `device_tree_blob` | `Error` becomes a struct with a private `offset` and a `kind()`; name 4 | 1 | 4 | 0 |
| `domain_name_system` | name `ServerError`; `offset` on 8 `Error` variants; `ReplyError` stays exhaustive | 2 | 9 | 1 |
| `e1000e` | stop rendering in two wrapping variants | 1 | 2 | 0 |
| `entropy_contract` | traits on `Refusal`; mark two unit structs and `ShortReply` | 3 | 1 | 3 |
| `environment_contract` | mark the enum | 1 | 0 | 1 |
| `file_allocation_table` | name 2; mark 5 variants | 4 | 7 | 0 |
| `grant_plan` | traits and mark on five; name `NoSuchCapability`; mark `MemoryGrantOutOfRange` | 5 | 2 | 5 |
| `interfaces_note` | traits and mark on both; name `BadField` | 2 | 1 | 1 |
| `line_editor` | traits and mark; name `Layout` | 1 | 1 | 1 |
| `program_argument_contract` | traits and mark on both | 2 | 0 | 2 |
| `universal_serial_bus` | traits and mark; mark 3 variants; `at` becomes `offset` | 1 | 3 | 1 |

In all, 34 of the 51 types change in 16 crates and 64 variants change shape. Rule 6 takes the struct shape for `device_tree_blob`, where every refusal has a position. `domain_name_system::Error` and `universal_serial_bus::Refusal` take the per-variant field, since `Overflow`, `BadCharacter` and `NoBootKeyboard` have no position. `domain_name_system` gave `Error` and `Reject` their traits and a `source` at `8f6dd771da`, so its row asks for the shape only. The 18 renames are `ImagePlacement`, `TooManyDevices`, `Refusal` (six crates), `Reject`, `OperationOutOfRange`, `StepOutOfRange`, `Refused`, `PathRefusal`, `BindRefusal`, `NameSetFull`, `NoJobNamed`, `PushRefused` and `WrongPageLength`.

## New types under rule 1

Rule 1 reaches ten crates where a refusal has more than one cause and answers with `Option`, `bool` or a raw integer.

| crate | today | new types |
|---|---|---|
| `generational_table` | `insert` drops the value when full (block 1135) | 1 |
| `extensible_host_controller_interface` | `complete` answers `false` for two causes; `find_extended` answers `None` for four | 2 |
| `file_system_contract` | `extended_attribute::set` and `remove` return `Result<usize, i32>` | 1 |
| `boot_ladder` | `in_line` and `parse` answer `None` for no verdict and a damaged one (block 1154) | 1 |
| `grant_contract` | `ShortOptions::try_new` answers `None` for three broken rules | 1 |
| `jh7110_entropy` | `Pool::refill` answers `false` for every generator failure (block 1150) | 1 |
| `file_allocation_table` | both `fill_sector` builders answer `false` (block 1143) | 1 |
| `non_volatile_memory_express` | twelve functions answer `None`, some for three causes (block 1149) | 3 |
| `byte_sink_contract` | `unpack` answers `Message::Malformed` for four causes; `classify` folds two failures into `Sent` (block 1159) | 2 |
| `clock_contract` | `policy::decide` answers a raw `u64` holding one of four refusal codes (block 1160) | 1 |

That makes 14 new types in 10 crates, and rule 6 adds a fifteenth, `device_tree_blob`'s kind enum. Four crates need nothing: `byte_glob`, `counter_frequency_contract`, `intrusive_queue` and `terminal_contract` answer with predicates or a single-cause `Option`. `jh7110_clock_and_reset`, left out of the milestone 1129 (the combine review) census, has no error type of its own. Rule 1 reaches it anyway: `gmac0_transmit_parent` answers `TransmitParent::Refused` inside `Ok` for five causes, and `WindowLocation::from_regions` answers `None` for four.

## Tests and prior art

Rules 4 and 6 stop 112 test expressions in five crates from compiling, since code outside a crate cannot build a marked variant or a struct with private fields. `device_tree_blob`'s 72 change under any option that adds its offset; the other 40 become `matches!` with `{ .. }` or move into unit tests. The count is a pattern match over source lines, so it may be off by a few.

Sources, read 2026-11-26 (UTC): each crate's crates.io source, the standard library's `library/` source (nightly of 2026-11-22 and 2026-11-26), and `rust-lang/api-guidelines@97a0969cb0`. The standard library's `Error` documentation sets the message style and wrapping rule. `io::ErrorKind` is `#[non_exhaustive]` with 44 variants, `Utf8Error` keeps `valid_up_to` private behind an accessor, and `PoisonError<T>` returns its value through a stable `into_inner`. C-GOOD-ERR asks every error type to implement `Error`, `Send` and `Sync` and never `()`. `thiserror` 2.0.21 matches rule 5's shape, `nom` 8.0.0 carries location outside an exhaustive `ErrorKind`, and `dtoolkit` 0.5.0's `FdtParseError` is a `#[non_exhaustive]` struct with a private offset and a public kind. `fdt` 0.1.5 and `object` 0.41.0 give no location, and `object`'s error has no cause a caller can match. `arrayvec` 0.7.8's `CapacityError<T>` keeps the element private behind `element()`, where `heapless` 0.9.4 returns a bare `T`.

## Limits of the survey

A sample family under rules 2 to 10 compiled with rustc 1.100.0 under `no_std`; no crate did, and the counts are pattern matches. rustc refuses a caller's attempt to build a marked variant (E0639). The costs for the nine crates of lanes G, I and J of milestone 1129 rest on this survey alone, which predates their reviews. Rule 6's reach over eight `domain_name_system` variants is this file's reading; block 1136 did not ask for an offset. `file_system_contract`'s error numbers are wire values, and the contract-crate layout decision may shape the type that replaces them. Rule 8 was traced for 2 of 15 multi-entry enums, `universal_serial_bus::Refusal` and `grant_plan::Refusal`. Each keeps one enum, because its entry points' variant sets overlap, in `grant_plan` through a chain of shared variants. A stricter test, a split whenever an entry point cannot return a variant, would split both.
