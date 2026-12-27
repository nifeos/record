# What the review read and ran

An appendix to [the milestone](../1344-ethernet-link-state-release-review.md).

## The crate

`partsfoundry/ethernet_link_state` at commit `af1b09302ffd86e2f900746cea89743d9ae29cf0`, version
`0.1.0-pre.1`, edition 2024, `rust-version` 1.85, no features, no dependencies and
`publish = false`. Read in full: `Cargo.toml`, `README.md`, `CHANGELOG.md`, `src/lib.rs`,
`src/tests.rs`, `CONTRIBUTING.md`, `docs/compared-crates.toml`, `docs/stranger-test.md` and both
falsification patches under `falsifications/`. Read in part: `.github/workflows/ci.yml`,
`.github/workflows/proofs.yml`, `.github/workflows/weekly.yml` and `.githooks/lane-owner`. Listed
and not read: the other workflow files, `.github/` metadata, `SECURITY.md`, `deny.toml`,
`rustfmt.toml` and repository settings files. The review read the crate repository at
`origin/main`, which was at that commit on 2026-12-27 (UTC), and wrote nothing to it.

The crate at that commit carries the fixes for items 1 to 5 of
[milestone 1337 (`ethernet_link_state`: what an outside maintainer would fix before its first
release)](../1337-ethernet-link-state-outside-review.md). The commit includes the README virtio
mapping in `partsfoundry/ethernet_link_state#38`, the falsification regions in
`partsfoundry/ethernet_link_state#35`, and the template scaffold level with v35 in
`partsfoundry/ethernet_link_state#36`. It also includes the category and `unsafe_code = "forbid"` in
`partsfoundry/ethernet_link_state#37`, and the derived-trait tests in
`partsfoundry/ethernet_link_state#34`. Item 6 is the release commit's own.

## The commands

The commands ran in a scratch clone at the commit above, so the review wrote nothing to the crate
repository. The host runs x86_64 Linux on an Intel Xeon Platinum 8160 CPU with 80 logical processors, with
rustc 1.101.0 and cargo 1.101.0.

- `cargo test --quiet`: 12 host tests and 6 doctests pass.
- `cargo clippy --all-targets --quiet -- -D warnings`: exit 0.
- `RUSTDOCFLAGS="-D warnings" cargo doc --no-deps --quiet`: exit 0.
- `cargo package --list --allow-dirty`: 48 files, including `.github/`, `.githooks/`, `.gitignore`,
  `CODEOWNERS`, `CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `docs/`,
  `rustfmt.toml` and `Cargo.toml.orig` (P1-1).
- `grep -c '#\[kani::proof\]' src/lib.rs`: 2. `ls falsifications | wc -l`: 2.
- `git rev-parse HEAD` and `git ls-remote origin refs/heads/main`: `af1b09302ffd86e2f900746cea89743d9ae29cf0`.
- The crate's `check` run 52073490153 and `proofs` run 52073490196 passed at that commit on
  2026-12-27 (UTC).

Not run: Kani, mutation testing, fuzzing, the three bare-metal builds, `cargo +1.85` and anything on
a board. The `mdio` crate was measured and not read.

## The comparators read

Figures for the comparators came from the crates.io API on 2026-12-27 (UTC), through
`/api/v1/crates/<name>` and `/api/v1/crates/<name>/reverse_dependencies`. The searches were `ethernet link`, `link state`,
`link speed duplex`, `ethernet phy` and `mdio phy`.

- `embassy-net-driver` 0.2.0, read in full: `src/lib.rs`, `README.md` and `Cargo.toml`. It is
  `#![no_std]` and defines the `Driver` trait of the Embassy network stack, with `receive`,
  `transmit`, `link_state(&mut self, cx: &mut Context) -> LinkState`, `capabilities` and
  `hardware_address`. `LinkState` is an enum of `Down` and `Up` with no speed or duplex, and derives
  `PartialEq`, `Eq`, `Clone` and `Copy`, with an optional `defmt` feature. The trait's tokens use a
  caller `Context` and waker; the crate has no link state report apart from the trait.
- `xarxa-driver` 0.2.0, read in part: `src/lib.rs`, `README.md` and `Cargo.toml`. It is
  `#![no_std]` off tests and defines the `Driver` trait of the `xarxa` stack, whose `link_state`
  defaults to `LinkState::Up`. `LinkState` is an enum of `Down` and `Up` with no speed or duplex,
  and derives `Debug`, `Eq`, `PartialEq`, `Copy` and `Clone`. It declares `async`, `defmt` and
  `packetmeta-*` features and depends on `document-features` 0.2.11 and optional `defmt` 1.
- `ieee802_3_miim` 0.10.0, read in part: `src/lib.rs`, `src/link_state.rs`,
  `src/registers/basic.rs`, `README.md` and `Cargo.toml`. It is `#![no_std]` and defines
  `LinkState { speed: LinkSpeed, duplex: Duplex }` with public fields, a closed `LinkSpeed` of
  `Mbps10`, `Mbps100` and `Mbps1000`, a closed `Duplex` of `Half` and `Full`, and a
  `GetLinkStateProcess` state machine over the `Miim` registers with `LinkStateError` of five
  causes. It depends on `bitbybit` 2.0.1 and `arbitrary-int` 2.1.1, with optional `defmt` 1.
- `eth-mdio-phy` 0.3.0, read in part: `src/lib.rs`, `src/types.rs`, `src/phy.rs` and `Cargo.toml`.
  It is `#![no_std]` and defines `MdioBus`, `PhyDriver` and `LinkState { up: bool, speed: Speed,
  duplex: Duplex }` with public fields. `Speed` is a non-exhaustive enum of `_10M` and `_100M`, and
  `Duplex` a non-exhaustive enum of `Half` and `Full`; when `up` is false the speed and duplex are
  unspecified. It has optional `defmt` 1 and no other dependency.
- `mdio` 0.1.2, measured and not read.
- `smoltcp` 0.14.0, read in part: `src/phy/mod.rs`. Its `Device` trait and `DeviceCapabilities`
  name the medium, with `Medium::Ethernet` among others, and have no link state type or method.

## The comparison on the axes

1. Misuse made unrepresentable: `Link` is a non-exhaustive enum of `Down` and `Up(Up)`, so a down
   link cannot carry a speed or duplex. `Up` has private fields for `speed` and `duplex`, each an
   `Option`, with `const fn new`, `speed` and `duplex`; `Duplex` is a non-exhaustive enum of `Half`
   and `Full`; `MegabitsPerSecond` has a private `u32` with `const fn new` and `get`; the manifest
   sets `unsafe_code = "forbid"`. `ieee802_3_miim` and `eth-mdio-phy` expose `LinkState` fields to
   callers, and `eth-mdio-phy` leaves speed and duplex meaningful only when `up` is true.
   `ieee802_3_miim` and `eth-mdio-phy` close their speed enums to 10, 100 and 1000, or to 10 and
   100, megabits per second. `embassy-net-driver` and `xarxa-driver` offer only `Down` and `Up`.
2. Errors: the crate has no error type and no fallible public function. `Option` in `Up` marks
   an unknown speed or duplex, and `Link::Down` marks no carrier; neither is a failure a caller
   matches. `ieee802_3_miim` has `LinkStateError` with five causes and `eth-mdio-phy` has
   `PhyError<E>` over a bus error. `embassy-net-driver`'s transmit token has no error.
   `xarxa-driver`'s `transmit` answers `Result<(), DriverBuf>`, and it has `NotSupported` under its
   async feature. None of those errors belongs to the report this crate carries.
3. `no_std` and `alloc`: the crate is `#![no_std]`, uses no allocator, declares no feature and has
   no dependency. `cfg(kani)` adds no dependency, since Kani supplies the `kani` crate, and the
   tests use the standard library only under `cfg(test)`. `embassy-net-driver` and `xarxa-driver`
   are `no_std`; `xarxa-driver` needs `document-features` 0.2.11 for its docs and declares
   `async`, `defmt` and `packetmeta-*` features. `ieee802_3_miim` and `eth-mdio-phy` are `no_std`
   and depend on `bitbybit` and `arbitrary-int`, or on nothing at runtime. No comparator has a
   feature that changes a link state signature.
4. Borrowing against owning: every type is plain data that derives `Copy`, constructors take
   values by copy or reference-free arguments, and accessors return copies. Nothing borrows a
   buffer, allocates, or returns a reference that outlives an input. `LinkState` in the four
   link-state comparators is also a copy value; `smoltcp`'s device interface instead moves packet
   buffers through receive and transmit tokens.
5. Iteration: not applicable. The crate holds no collection and exposes no iterator; the four
   link-state comparators expose no iterator either.
6. Ecosystem traits: `Link`, `Up`, `MegabitsPerSecond` and `Duplex` all derive `Debug`, `Clone`,
   `Copy`, `PartialEq`, `Eq` and `Hash`; `MegabitsPerSecond` also derives `PartialOrd` and `Ord`;
   all four are `Send` and `Sync`; and each implements `kani::Arbitrary` under `cfg(kani)`. No
   conversion exists between `MegabitsPerSecond` and `u32` (P2-1), and `MegabitsPerSecond` has no
   `Display` (P2-2). `embassy-net-driver`'s
   `LinkState` derives no `Debug` or `Hash`; `xarxa-driver`'s derives `Debug` and no `Hash`;
   `ieee802_3_miim`'s derives `PartialOrd` and `Ord` and no `Hash`; `eth-mdio-phy`'s derives
   `Debug`, `Clone`, `Copy`, `PartialEq` and `Eq` and no `Hash`. All four comparators offer an
   optional `defmt` feature (P2-4). No integration crate applies.
7. The API Guidelines checklist: [the table](api-guidelines.md) marks all 54 items, with 24 met,
   3 not met and 27 not applicable.
8. Documentation shape: the README gives the contract, two examples, the two harnesses with their
   bounds, the build, test, target, Kani, falsification and minimum-Rust commands, BUGS and the
   license. A `#[cfg(doctest)]` item runs the README examples as doctests, and `cargo doc` runs
   clean with warnings denied. The crate page in `src/lib.rs` has two worked examples; `Up` and
   `MegabitsPerSecond` have one each; `Link`, `Duplex` and the five methods have none (P1-2).
   `cargo package --list` ships repository files (P1-1). The README comparison names three crates
   and omits `xarxa-driver` and `eth-mdio-phy` (P2-3). `eth-mdio-phy` 0.3.0 gives a quick-start
   example on its crate page; `embassy-net-driver` 0.2.0 and `xarxa-driver` 0.2.0 give none on
   their link state types; `ieee802_3_miim` 0.10.0 has a README guide and an example binary.
9. Measured performance: not run. The interface does not shape performance, because each
   operation moves a `Copy` value of two `Option` fields or a `u32`, allocates nothing, loops on
   nothing and does no I/O; a driver's decode lies outside the crate.
