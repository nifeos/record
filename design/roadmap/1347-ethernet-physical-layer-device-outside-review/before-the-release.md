# P1 and P2: before the first release

An appendix to [the milestone](../1347-ethernet-physical-layer-device-outside-review.md), whose item
form, effort scale and doors this follows.

## P1: before 0.1.0

1. The package ships repository files, and the manifest lacks its documentation link.
   `cargo package --list --allow-dirty` names 55 files: the crate's sources, licenses and
   falsification patch alongside `.cargo/`, `.githooks/`, `.github/` (including
   `repository-settings.toml`), `.gitignore`, `Cargo.lock`, `Cargo.toml.orig`, `CODEOWNERS`,
   `CONTRIBUTING.md`, `SECURITY.md`, `_typos.toml`, `deny.toml`, `docs/` and `rustfmt.toml`. The
   manifest sets neither an `include` list nor a `documentation` key. Commit `d36cb0d` dropped
   the key while docs.rs has no page. Add an `include` list for `/src/**`, `/falsifications/**`,
   `/README.md`, `/CHANGELOG.md`, `/LICENSE-APACHE` and `/LICENSE-MIT`; Cargo then still adds
   `Cargo.toml.orig`, `Cargo.lock` and `.cargo_vcs_info.json`. The
   `documentation = "https://docs.rs/ethernet_physical_layer_device"` line belongs to the release
   commit of [item 6](#p2-at-the-release), where docs.rs gets a page. XS. Two-way.

2. The crate page and public items lack examples. The documentation page in `src/lib.rs` holds
   the introduction and the BSD notice, not an example. The README's three Rust programs run only
   as doctests through `ReadmeExamples` under `#[cfg(doctest)]`, so none appears on the crate page
   or on an item. Every public item lacks an `# Examples` heading. In all three README programs
   `PhysicalLayerDeviceBusAddress::new(0)` is tapped with `unwrap`, where a checked constructor
   invites `?` or a documented refusal. The docs name register constants without links, and
   `read_link` points to `Link::Down` twice without linking it. `ieee802_3_miim` 0.10.0 shows its
   README on the crate page and `eth-mdio-phy` 0.3.0 opens its page with a quick-start example.
   Fix: put the README, or a worked example and its BUGS, on the crate page. Add an `# Examples`
   section to `ManagementDataIo`, its four methods, `read_through_access_window`,
   `write_through_access_window`, `read_register`, `write_register`, `modify_register`,
   `physical_layer_device_id`, `is_link_up`, `restart_autonegotiation` and `read_link`. Give the
   four address constructors and each register type an example. Link the register constants and
   `Link::Down` where the docs name them. Where an example calls a checked constructor, use `?` in
   place of `unwrap`. S. Two-way.

## P2: before 0.1.0, after item 1

3. The template pin cannot read the repository settings file, and the weekly run is red. Weekly
   run [52105712427](https://github.com/partsfoundry/ethernet_physical_layer_device/actions/runs/52105712427)
   at `61760cb` failed `settings-drift` with a message that the repository is `unclassified`, and
   opened
   [partsfoundry/ethernet_physical_layer_device#24](https://github.com/partsfoundry/ethernet_physical_layer_device/issues/24).
   Pull request partsfoundry/ethernet_physical_layer_device#23 added
   `.github/repository-settings.toml` with `profile = "unpublished-crate"` at `2925135`, but the
   pinned script at v35 (`17ebcb54a2e5`) does not read that file and asks for a row in
   `settings/repository-settings.json`, so the next weekly run fails the same way. From v38,
   `script/check-settings` and `script/apply-settings` read the file. At v39
   (`f57aa19f78f243430f8034b437e03f6fffe7d1af`),
   `script/check-settings partsfoundry/ethernet_physical_layer_device` reports five differences:
   - `metadata.description`: the file says `IEEE 802.3 clause 22 registers, clause 45 register
     7.32 and link decode for Ethernet physical layer devices, proven with Kani`, and the
     repository has `IEEE 802.3 clause 22 registers, clause 45 autonegotiation reach and link
     decode for Ethernet physical layer devices, proven with Kani`;
   - ruleset `main: pull requests and the shared checks`: the required checks differ, missing
     `check / tests (32-bit)`;
   - ruleset `tags: only the release workflow makes one`: `conditions.ref_name.include` is
     `~ALL` in the file and `refs/tags/v*` in the repository;
   - required check `check / tests (32-bit)`: no job in the most recent run of workflow `check`
     reports it;
   - label `weekly-failure`: the repository color is `d93f0b` and the file says `0000ff`.
   Fix: bump the pins in all caller workflows to v39, let a `check` run go green or skipped for the
   new `tests (32-bit)` job, run `script/apply-settings partsfoundry/ethernet_physical_layer_device --crate ethernet_physical_layer_device`
   from a v39 checkout, and dispatch the weekly workflow. A green weekly run closes
   partsfoundry/ethernet_physical_layer_device#24. The v38 changelog records that order. S.
   Two-way.

4. Two scaffold files are ahead of the template pin, and the move to v39 changes six. The pin is
   v35 (`17ebcb54a2e5`), yet `.github/ISSUE_TEMPLATE/work.yml` carries the v36 or later dependency
   text and step 4 of `docs/stranger-test.md` carries the v36 or later finding rule. Against v39
   (`f57aa19f78f243430f8034b437e03f6fffe7d1af`),
   `python3 helpers/shared_copies.py check --repo . --template <v39 checkout>` reports six
   differences: `.githooks/commit-msg`, `.githooks/lane-owner` and
   `.github/pull_request_template.md` differ, `.github/ISSUE_TEMPLATE/escaped-defect.yml` is
   missing, `docs/stranger-test.md` differs, and `CONTRIBUTING.md` lacks the `## Git hooks`
   section. Those six are what adopting v39 changes, not drift from v35. Fix: with the pin at v39
   (item 3), run
   `python3 helpers/shared_copies.py sync --repo . --template <v39 checkout>` from a v39 checkout,
   keeping the repository's filled values (the README, the changelog, and the `Last run:` line and
   record of `docs/stranger-test.md`). XS. Two-way.

5. The manifest lacks the `no-std::no-alloc` category and an `unsafe_code = "forbid"` lint, and
   the repository has no fuzz target. The crate's README says it is `no_std` and contains no
   `unsafe` code; `unsafe_op_in_unsafe_fn = "warn"` holds nothing to that claim, and `src/lib.rs`
   sets `#![deny(unsafe_code)]` rather than forbidding it in the manifest. Its API decodes no bytes, so
   no fuzz target applies unless one drives a caller's decode, and the repository has a `fuzz.yml`
   caller workflow and no `fuzz/` directory. Fix: add the `no-std::no-alloc` category and
   `unsafe_code = "forbid"`, and either add a fuzz target or state in `CONTRIBUTING.md` why none
   applies. XS. Two-way.

## P2: at the release

6. The release commit of step 16 of
   [the crate move](../../../notes/crate-move.md#publication-and-consumption-by-version) carries
   the changes only it can make. Those are removing `publish = false` from `Cargo.toml` and
   `allow-unpublished: true` from `.github/workflows/ci.yml`, adding
   `documentation = "https://docs.rs/ethernet_physical_layer_device"` to `Cargo.toml`, the
   `cargo add` line in the README, and collapsing the pre-release changelog section under the
   `0.1.0` heading. The crates.io and docs.rs badges belong to step 20.
   [The publishing rule](../../../notes/first-publish.md) reads the `publish = false`, `cargo add`
   and changelog changes as the release's work. This review places the `documentation` key there
   too, because docs.rs has no page before the first publish. XS. Two-way.
