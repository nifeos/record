---
status: BUILT
raised: 2026-12-21
built: 2026-12-22
delivered_by: nifeos/nife#5141
promoted_from: measured-boot-outside-review
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1331. `measured_boot`: what an outside maintainer would fix before its move

Raised 2026-12-21 (UTC) by lane lane/5032-measured-boot-move, which wrote the review package as the
issue asks. The rulings of 2026-12-17 (UTC) on [nifeos/nife#5032](https://github.com/nifeos/nife/issues/5032)
send `crates/measured_boot` out of nife to its own `nifeos/measured_boot` repository, with
`publish = false`, no tag and no publish. The issue asks for an outside review, journey 5 style,
before the crate moves, so this review reads the crate the way a maintainer who has never seen
nife would, and lists what the move lane fixes on the way. `needs_person: no` is deliberate: the
clearance was an architect's `Ruling:` line and the lane created the repository, so nobody had to
sit at a machine or an account. The architect ruled on 2026-12-21 (UTC), and
[nifeos/nife#5141](https://github.com/nifeos/nife/pull/5141) merged on 2026-12-22 (UTC) as
`fb39b6d3c425a6e7f602ad8f4d6338dd45f45080`, pinning
`nifeos/measured_boot@e293f20b63aa200359acd54c3463339f4cee387f`, where
[nifeos/measured_boot#1](https://github.com/nifeos/measured_boot/pull/1) carries the fixes.

Reuse: crate-workflows `v35` (`17ebcb54a2e5`), `script/crate-review-packet`,
`script/crate-standalone --no-kani`, `script/crate-move --dry-run`, the crate's host tests and the
template's `standalone.py`. No new tool.

## Goal

A stranger who opens `nifeos/measured_boot` can tell in one screen what the crate holds, build it
for the host and the three bare-metal targets, and run its example and tests from the README alone.
The repository's `check` and `proofs` runs are green for the crate's own reasons, and CI builds the
three targets. No path into nife remains outside the kept `Name:` blocks and the lines marked
`// wire literal`. The nife pull request pins the repository's landed commit, removes
`crates/measured_boot`, and the workspace still builds. Nothing tags or publishes.

## What was checked, and how

| check | result |
|---|---|
| `cargo test -p measured_boot` at nife `2d1137bc76` | 11 host tests and 4 doctests pass |
| `script/crate-review-packet measured_boot` | 3 tracked files, 722 source lines in one file, 0 `unsafe` sites, 0 harnesses and 0 patches; dependencies `sha256_digest` at `95efbda68290138951840835a3cc15c2398d3d4b` and `static_elf` at `f71cf3405824b9a0a0942b8b34ca79a1c5f6a432`; 14 dependent packages and 16 manifest rows |
| `script/crate-standalone --no-kani measured_boot` | exit 1, 9 failures: an inherited `license`, no `rust-version`, inherited workspace lints, no README, no `LICENSE-MIT`, no `LICENSE-APACHE`, 9 milestone citations, 2 section citations and 7 nife tree paths. The host and the three bare-metal targets build on stable |
| `python3 helpers/name_release.py --draft measured_boot` | 24 names: one ratified crate name, 12 provisional blocks and 11 names with no block |
| `script/crate-move --dry-run --no-build --template <v35 checkout> --template-rev v35 --into <scratch> measured_boot` | stages v35 and reports 17 findings: no README; inherited `license` and `lints`; no `rust-version`; standalone 10 lines; prose caps 3; passive voice 7; acronyms 4; ordinals 2; README badge row 9; typos 105; citations 9 milestone, 2 section, 7 tree path, 4 outside the crate and 1 scaffold path; nife mentioned on 18 lines; naming gates pass; the rewrite strips `Name:` blocks and writes `partsfoundry`; no fuzz target |

[The package](../../notes/crate-reviews/measured-boot.md) holds the full account, with the public API
and the names. Not run, and so not claimed: Kani, the stranger test, a local mutation run, coverage,
`cargo-semver-checks` and the publish rehearsal. No check needs real hardware.

## Prior art

The crate never publishes, so no crates.io comparison applies. The design record for measured boot
is [notes/trusted-init/measured-boot.md](../../notes/trusted-init/measured-boot.md), and this review
does not reopen it. The SHA-256 hasher and the `sha256:<hex>` text form are a separate crate with
its own package; this crate takes them by pin and re-exports them, so a reader who wants the
algorithm's prior art goes there. `static_elf` owns the ELF parser the verdict calls. What remains
here is the trust root, the manifest and the loader word grammar that nife's programs agree on, and
none of those has a crates.io counterpart to compare against.

## Finding status

- P0-1, the manifest and the files do not stand alone: Done, nifeos/nife#5141.
- P0-2, the crate has no README and no design words of its own: Done, nifeos/nife#5141.
- P0-3, shipped text cites nife and other nife programs: Done, nifeos/nife#5141.
- P0-4, the template's prose gates fail at ceiling 0: Done, nifeos/nife#5141.
- P0-5, the move tooling assumes partsfoundry and strips `Name:` blocks: Done,
  nifeos/nife#5141.
- P0-6, the template settings carry no row for `nifeos/measured_boot`: Done in
  partsfoundry/crate-workflows#430, as [the package](../../notes/crate-reviews/measured-boot.md)
  records.
- P1-7, the error types lack the library error convention: Done, nifeos/nife#5141.
- P2-8, no fuzz target exists and none is applicable: Done, nifeos/nife#5141.
- P2-9, no Kani harness remains: Done, nifeos/nife#5141.

## The items

A door is two-way unless it says one-way. Effort: XS is under an hour, S half a day, M a day or two.

### P0: blocks the move

1. **The manifest and the files do not stand alone.**
   Finding: `script/crate-standalone --no-kani` fails 9 checks, because the manifest inherits a
   `license` and a lint table from a workspace that the crate leaves behind, and because a copied
   crate carries no README and no license text.
   Evidence: the standalone row above, and the packet's References back into nife table.
   Change: write every key literally, with `rust-version = "1.88"`, the description, repository,
   readme, keywords, categories and docs.rs targets. Put `publish = false` behind a one-sentence
   comment that names no nife file, write the rust and clippy lint tables in full, copy
   `LICENSE-MIT` and `LICENSE-APACHE` from nife's root, and add `#![forbid(unsafe_code)]`.
   Door: two-way. Effort: S.
2. **The crate has no README and no design words of its own.**
   Finding: the packet's README row reads none, and the only account of the manifest format lives in
   nife's record, which a stranger cannot open from the crate repository.
   Evidence: the packet; `src/loader_digests.md`, whose links point into nife.
   Change: write `README.md` in the template's section order, with the four badges, compiling
   examples of `verify`, `manifest_entries` and `loader_digests`, and a section that says what the
   tests prove and what they do not. Add the `rustup target add` command and the three target
   builds, a `BUGS` section and the minimum Rust version. Keep `src/loader_digests.md` as the
   module note and rewrite it in the crate's own words. Leave `docs/stranger-test.md` at
   `Last run: none`.
   Door: two-way. Effort: M.
3. **Shipped text cites nife and other nife programs.**
   Finding: 18 lines mention nife. Nine cite a milestone and 2 a decision section, 7 name a tree
   path, 4 name a path outside the crate and 1 names a scaffold path. The template's gate also
   finds 4 acronyms used before their expansion and 2 test locals named for their position.
   Evidence: the crate-move row above; the staged tree under `<scratch>`.
   Change: rewrite the root docs, the item docs, the doctests, the tests and the module note with no
   nife path, milestone, decision, record citation, architect name outside the kept blocks, or other
   nife crate or program name. Keep all 13 `Name:` blocks: twelve verbatim, and the crate-root block
   with `block 63` in place of the nife milestone number it carries today. Mark the two constant
   lines whose bytes must say
   `nife` with `// wire literal`, and let the tests use `PROGENITOR_KEY` and `BASE_KEY` instead.
   Expand every acronym at first use.
   Door: two-way. Effort: S.
4. **The template's prose gates fail at ceiling 0.**
   Finding: prose caps report 3 lines, passive voice 7, acronyms 4, ordinal names 2, README badges
   9, and typos 105.
   Evidence: the crate-move row above.
   Change: write the prose and the README so that every one of those gates reports no finding. Add
   `extend-ignore-re = ["(?m)^.*// wire literal$"]` to `_typos.toml`, with the comment the other
   crates carry, and add no accepted word without a reason. Never relax a gate.
   Door: two-way. Effort: S.
5. **The move tooling assumes partsfoundry and strips `Name:` blocks.**
   Finding: v35 `script/crate-move` writes the organization as partsfoundry in `Cargo.toml`, the
   README badges, `CODEOWNERS` and `deny.toml`, and its rewrite removes every `Name:` block.
   Evidence: the staged tree the dry run leaves at `<scratch>`.
   Change: after staging, set the repository and the badges to `github.com/nifeos/measured_boot`,
   `CODEOWNERS` to `@nifeos/crate-maintainers` and `deny.toml` to
   `github = ["nifeos", "partsfoundry"]`, since both dependencies come from partsfoundry. Restore the
   13 blocks, and keep the workflow callers on `partsfoundry/crate-workflows` at v35.
   Door: two-way. Effort: S.
6. **The template settings lack a row for `nifeos/measured_boot`.**
   Finding: `script/apply-settings` at v35 refuses a repository its `kinds` table does not classify,
   and the new repository has no row.
   Evidence: `settings/repository-settings.json` at v35; the refusal of an unclassified repository.
   Change: add `"nifeos/measured_boot": "unpublished-crate",` to that table between
   `nifeos/inter_process_communication` and `nifeos/memory_region_heap`, through a draft pull request
   in `partsfoundry/crate-workflows`. The repository's settings check keeps refusing the new
   repository as unclassified until a tag carries the row, and the `check` and `proofs` runs the pin
   depends on are unaffected; the follow-up issue records that.
   Door: two-way. Effort: XS.

### P1: before the move

7. **The error types lack the library error convention.**
   Finding: `VerifyError`, `loader_digests::Refusal` and `BadLine` implement neither `Display` nor
   `core::error::Error`; neither enum is `#[non_exhaustive]`, and `BadLine` is a public error struct
   with public fields and no attribute.
   Evidence: the packet's impl rows for the two enums; `src/lib.rs`.
   Change: implement `Display` with lower-case messages and no closing period, and implement
   `core::error::Error` on all three, with `BadLine::source` returning its `DigestTextError` (`why`)
   and `Refusal::Malformed` returning its `DigestTextError`. Each wrapped error stays out of its
   `Display` message and comes back from `source`, as decision 329's rule 3 says. Mark `VerifyError`,
   `Refusal` and `BadLine` `#[non_exhaustive]`, add `# Errors` sections to `verify`, `verify_digest`,
   `verify_in_manifest`, `manifest_entries` and `loader_digests::parse`, and add host tests for the
   messages and the source. The kernel then needs a wildcard arm in each of its three matches in
   `kernel/src/trust.rs`: both `VerifyError` arms refuse and report like `Mismatch`, and the
   `Refusal` arm prints the refusal through the new `Display` before it halts. `BadLine`'s fields
   are only read outside the crate, so its attribute and traits break no caller. Keep
   `Refusal::Malformed`'s shape and the provisional `Refusal` name; it departs from decision 329's
   rule 5 (data in tuple variants) and rule 10 (the name), both recorded under BUGS. Marking the two
   enums `#[non_exhaustive]` breaks their exhaustive matches, which the move absorbs; the template
   does not flag it automatically because `cargo-semver-checks` has no earlier release to compare
   against.
   Door: two-way. Effort: S.

### P2: later

8. No fuzz target exists and none is applicable.
   Finding: the crate has no fuzz target. Its parsers are two small text readers, and the strict
   digest parser behind them belongs to `sha256_digest`, which carries its own proofs.
   Evidence: the packet's harnesses section.
   Change: say in the README that there is no fuzz target and why.
   Door: two-way. Effort: XS.
9. No Kani harness remains.
   Finding: nifeos/nife#5065 moved the two harnesses and their falsification patches to
   `sha256_digest`, with the code they proved, so nothing here has a proof.
   Evidence: the packet reports 0 harnesses and 0 patches.
   Change: record in the package and the README that no proof harness exists, and add none in this
   move.
   Door: two-way. Effort: XS.

## Decisions

### Decision 1: the clearance, the repository and the landed commit

The architect cleared the review package on 2026-12-21 (UTC) on
[nifeos/nife#5141](https://github.com/nifeos/nife/pull/5141), ruling "A": the repository
`nifeos/measured_boot` is approved with `publish = false`, no tag and no publish, every provisional
name stays provisional through the move, and every `Name:` block stays. The repository stands at
[`e293f20b63aa200359acd54c3463339f4cee387f`](https://github.com/nifeos/measured_boot/commit/e293f20b63aa200359acd54c3463339f4cee387f),
which merged [nifeos/measured_boot#1](https://github.com/nifeos/measured_boot/pull/1) onto the root
commit `0cad67c1a097636919626195f9471c546a944f56`, written from crate-workflows `v35`
(`17ebcb54a2e5`) with the shared error convention applied to its three error types. Its `check` and
`proofs` runs pass on `main`, and
[partsfoundry/crate-workflows#430](https://github.com/partsfoundry/crate-workflows/pull/430) adds
the settings row that classifies the repository as an unpublished crate.
[nifeos/nife#5141](https://github.com/nifeos/nife/pull/5141) pins that commit in nife's 16 manifest
rows and deletes `crates/measured_boot`.

Door: two-way (unpublished, no tag, and every pinner is nifeos/nife). Effort: done.

## Done when

Every finding reads Done and the architect has ruled. `nifeos/measured_boot` stands at one landed
commit with `check` and `proofs` green. [nifeos/nife#5141](https://github.com/nifeos/nife/pull/5141)
pins that commit in the 16 manifest rows, deletes `crates/measured_boot`, and updates the workspace,
the package file, the trust-boundary table, the template-report baseline, the module-block and
prose-cap baselines, the mutation ledger and the five lockfiles. The `.cargo/mutants-baseline.txt`
row `measured_boot 148 5 4 10` stays, because the file equals the underlying 2026-10-19 census row
for row and `script/mutation-census --check-baseline` refuses its removal. `crates/externalization-list.txt`
has no `measured_boot` row and stays as it is. Nothing tags or publishes.

## BUGS

- The review ran no Kani, no mutation run and no stranger test. The mutation figures come from nife's
  weekly census and triage.
- The three mutation triage rows for `measured_boot` named functions that left in
  nifeos/nife#5065, so the move deleted them; `mutation_ledger.py orphans` refuses a stranded row.
  The survivor-class file held no `measured_boot` row, and the historical metrics stay.
- `docs/stranger-test.md` records `Last run: none`. No tag and no publish means no stranger run is
  due for this crate.
- The crate's manifest carries `rust-version = "1.88"`, so `script/crate-standalone` checks the
  floor.
- P1-7 departs from decision 329's rules 5 and 10 and breaks the exhaustive matches on two enums;
  [the package](../../notes/crate-reviews/measured-boot.md) records both under BUGS.

## Follow-on

- **Done.** Every finding landed in [nifeos/measured_boot#1](https://github.com/nifeos/measured_boot/pull/1)
  and [nifeos/nife#5141](https://github.com/nifeos/nife/pull/5141), except P0-6, which
  [partsfoundry/crate-workflows#430](https://github.com/partsfoundry/crate-workflows/pull/430)
  carries. The crate stands at `nifeos/measured_boot@e293f20b63aa200359acd54c3463339f4cee387f` with
  `check` and `proofs` green, and it never publishes.
- **Recorded.** Until a crate-workflows tag carries the measured_boot settings row and the callers
  move to it, the repository's weekly settings check refuses it as unclassified (`check-settings`
  exits 2). P0-6 above says so. The `check` and `proofs` runs the pin depends on are unaffected.

## Index row

`measured_boot` is the trust root, the measurement manifest, the boot verdict and the loader digest
words of measured boot: 722 lines of library, `no_std`, no `unsafe`, no proofs, 11 host tests and 4
doctests, and two dependencies (`sha256_digest` and `static_elf`). It moves from nife to
`nifeos/measured_boot` under nifeos/nife#5032, with `publish = false`, no tag and no publish. The
repository stands at `e293f20b63aa200359acd54c3463339f4cee387f` with crate-workflows v35 and green
`check` and `proofs` runs, and nifeos/nife#5141 pins it and deletes the in-tree copy.
