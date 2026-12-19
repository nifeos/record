---
status: BUILT
raised: 2026-12-18
built: 2026-12-19
delivered_by: nifeos/nife#5067, nifeos/file_system_fixture#3
promoted_from: file-system-fixture-outside-review
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1329. `file_system_fixture`: what an outside maintainer would fix before its move

A read-only outside review of `file_system_fixture`, as a stranger meets it in
`nifeos/file_system_fixture` at `afb94ba` and in `crates/file_system_fixture` at nife `d008b80`,
before the crate leaves nife under [nifeos/nife#5035](https://github.com/nifeos/nife/issues/5035).
It starts from milestone 1091 (`file_system_fixture`: what an outside maintainer would fix before
it leaves) and its
[review package](../../notes/crate-reviews/filesystem-fixture.md), and reconciles them with
this move. The architect ruled both decisions on 2026-12-18 (UTC), option A, on
[nifeos/nife#5067](https://github.com/nifeos/nife/pull/5067). The crate moved to its own
repository, `nifeos/file_system_fixture`, with `publish = false`, no tag and no publish; it sits
off journey 5 and never publishes. Decision 1 of milestone 1091, the shared repository with
`file_system_contract`, no longer stands: the contract folded into `moho_abi`. The repository
fixes landed in [nifeos/file_system_fixture#3](https://github.com/nifeos/file_system_fixture/pull/3)
at `nifeos/file_system_fixture@634582b522`, and nifeos/nife#5067 pins that commit and deletes the
in-tree copy.

Reuse: crate-workflows `v34` (`cc7b36fa1475`), `script/crate-review-packet`,
`script/crate-move --dry-run`, `script/check-settings`, the crate's host tests and its repository's
45 tracked files. No new tool.

## Goal

A stranger who opens `nifeos/file_system_fixture` can tell in one screen what the crate holds,
build it for the host and the three bare-metal targets, and run its example and tests from the
README alone. The repository's `check` and `proofs` runs are green for the crate's own reasons and
CI builds the three targets. No path into nife remains outside the kept `Name:` blocks. The nife
move pins one landed commit of the repository, deletes the in-tree copy and leaves the workspace
building. Nothing tags or publishes.

## What was checked, and how

| check | result |
|---|---|
| `cargo test --locked` in `nifeos/file_system_fixture` at `634582b522` | 25 unit tests, 1 integration test and 1 doctest pass (24 unit tests at `afb94ba`) |
| `check` and `proofs` runs on `nifeos/file_system_fixture` `main` at `afb94ba` | every required job succeeds; the package lists the jobs |
| `python3 helpers/standalone.py --manifest-dir . --allow-unpublished` (v34) | exit 0 |
| `python3 helpers/name_block.py check --manifest Cargo.toml src/lib.rs` | 279 blocks read, every one well formed |
| `script/check-settings nifeos/file_system_fixture` (v34) | exit 0, matches the template |
| `script/crate-review-packet file_system_fixture` at nife `d008b80` | the packet's counts in the package: 12 tracked files and 2,635 lines of `src`, no `unsafe` site and no harness, ten dependent manifests, and one milestone citation and one path dependency in nife's copy |
| `script/crate-move --dry-run --no-build` with v34 | the nife copy reports 7 findings (nife-copy text and the path dependency); the scaffold sets the three bare-metal targets, while the existing repository's `ci.yml` leaves `targets:` empty |
| recorded mutation census and triage at nife `d008b80` | 2026-12-07: 293 tested, 267 caught, 1 missed, 0 timeout, 25 unviable; two equivalent mutants, `image::check_listing` and `operations::file_name` |

[The package](../../notes/crate-reviews/filesystem-fixture.md) holds the full account. Not run:
Kani, the stranger test, a local mutation run, `cargo-semver-checks`, the publish rehearsal and the
QEMU system tests. No check needs real hardware.

## Prior art

The crate never publishes, so no crates.io comparison applies. The shared-fixture families
(xfstests, pjdfstest, wasi-testsuite, `tokio-test`, `wasmtime-test-util`) are in
[milestone 1091's appendix](1091-filesystem-fixture-outside-review/prior-art.md). This crate
offers vocabulary and a staging harness, while the programs that drive the witnesses live in the
stack that uses it.

## Finding status

- P0-1, nife links the crate by path and three callers use the old names: Done, nifeos/nife#5067.
- P0-2, an operations module doc names a path into nife: Done, nifeos/file_system_fixture#3.
- P1-3, the README and description misstate the dependencies, the kernel link and the contents: Done, nifeos/file_system_fixture#3.
- P1-4, the README omits the `rustup target add` commands: Done, nifeos/file_system_fixture#3.
- P1-5, the CI caller builds no bare-metal target: Done, nifeos/file_system_fixture#3.
- P1-6, the repository carries no mutation exemptions: Done, nifeos/file_system_fixture#3.
- P2-7, `docs/benchmarks.md` omits the operations benchmark: Done, nifeos/file_system_fixture#3.
- P2-8, `operations::file_name` names `f` as its prefix and hangs under one mutant: Done, nifeos/file_system_fixture#3.
- Decision 1, the names added or renamed since 2026-11-22: Done, option A, 2026-12-18 (UTC), nifeos/nife#5067.
- Decision 2, the package clearance, repository approval and reconciliation of milestone 1091: Done, option A, 2026-12-18 (UTC), nifeos/nife#5067.

## The items

A door is two-way unless it says one-way. Effort: XS is under an hour, S half a day, M a day or
two.

### P0: blocks the move

1. **nife still links `crates/file_system_fixture` by path, and three callers use the old names.**
   Finding: nine manifests at nife `main` link the in-tree crate by path, listed in the package,
   and `tools/ext4_oracle` links it too while nifeos/nife#5030 is open. The workspace still lists
   `crates/file_system_fixture`. Three callers use names the repository renamed at `8eb03877`:
   `fixtures/src/fs_test_client/file_attacker.rs` and
   `system_tests/src/user/filesystem_tests.rs` use `escape::SECOND_FILE`, and
   `crates/program_table/tests/grant_plan_agreement.rs` uses `tree::MANY_SECOND_BATCH`. Tooling
   rows and baselines also keep the crate in the tree.
   Evidence: `git grep -n file_system_fixture -- '*Cargo.toml'`; the
   `script/crate-move --dry-run` follow-up list; the package's dependents section.
   Change: after the fixes below land on `nifeos/file_system_fixture`'s `main` with `check` and
   `proofs` green, pin that landed commit by `rev` in the nine manifests (keeping `optional = true`
   on `kernel`). Follow the two renames in the three callers, delete `crates/file_system_fixture`,
   remove its workspace member, and update the lockfiles with cargo. Regenerate
   `helpers/trust_boundary_crates.tsv`, delete the crate's row in
   `helpers/template_report_baseline.txt`, and keep the row `file_system_fixture 183 14 0 19` in
   `.cargo/mutants-baseline.txt`: the file equals the underlying 2026-10-19 census row for row
   (`script/mutation-census --check-baseline`), so deleting it breaks that gate. Remove
   `file_system_fixture` from `packages/fixtures.package.toml` with its comment, and read every
   other file the dry run lists. If `tools/ext4_oracle` is still in the tree, stop and report that
   the move waits on nifeos/nife#5030.
   Door: two-way. Effort: M.
2. **The operations module doc names a path into nife.**
   Finding: the `operations` module doc in `src/lib.rs` names `bench/host/linux_fs_operations.rs`,
   a file a stranger cannot open from the crate repository. The template's `standalone.py` checks
   `design/`, `notes/`, `script/`, `helpers/` and `briefs/` paths, so it does not catch `bench/`.
   Evidence: the `operations` module doc in repository `src/lib.rs`; `helpers/standalone.py`.
   Change: replace the parenthetical with words ("a host program that runs the same phases") and
   check that no other tree path remains outside `Name:` blocks.
   Door: two-way. Effort: XS.

### P1: before the move

3. **README and description misstate the dependencies, the kernel link and the contents.**
   Finding: the README says "Its one dependency is `moho_abi::file_system`", while the manifest
   has two: `moho_abi` and `caretaker_start_conventions`. The README also says "the kernel and the
   initial program do not depend on it", while the kernel's optional `bench` feature links it
   (`kernel/Cargo.toml` and `kernel/src/bench/filesystem.rs`). "What it holds" omits the
   `operations` and `ext4_leg` modules, and `Cargo.toml`'s `description` names only the walk and
   throughput benchmarks. The README sentence about "the partitioner and the filesystem maker"
   writing its disk layout is stale: the `blank` layout is `moho_abi::blank_disk`.
   Evidence: repository `README.md` and `Cargo.toml`; nife `kernel/Cargo.toml` and
   `kernel/src/bench/filesystem.rs`.
   Change: name both dependencies and what each supplies. Say the kernel's default build and the
   initial program do not link it, while the kernel's optional `bench` feature compiles it in for
   the filesystem benchmarks. Add `operations` and `ext4_leg` and the operations benchmark to the
   intro and "What it holds". Name the host image builder that stages its files, and say the
   partitioner and filesystem maker take the blank layout from `moho_abi::blank_disk`. Update
   `Cargo.toml`'s `description` to include the operations benchmark and run
   `script/apply-settings nifeos/file_system_fixture` so the repository description matches.
   Door: two-way. Effort: S.
4. **The README omits the commands to install the bare-metal targets.**
   Finding: "Building and testing" runs `cargo build --lib --target x86_64-unknown-none` and names
   the other two targets in a comment. A stranger on stock Rust needs the `rustup target add`
   command first, which the README omits. The template's stranger-test instructions require it.
   Evidence: repository `README.md` "Building and testing"; `docs/stranger-test.md` item 2.
   Change: add the three `rustup target add` arguments and the three build commands.
   Door: two-way. Effort: XS.
5. **The CI caller builds no bare-metal target.**
   Finding: the `targets:` input in `.github/workflows/ci.yml` is empty, while the crate is
   `no_std` and the README and the template's three-target build name three bare-metal targets.
   `script/crate-move`'s scaffold sets `aarch64-unknown-none-softfloat
   riscv64imac-unknown-none-elf x86_64-unknown-none`; the existing repository does not.
   Evidence: repository `.github/workflows/ci.yml`; template scaffold and `script/crate-move`
   output; `script/crate-standalone` step 4.
   Change: set `targets: aarch64-unknown-none-softfloat riscv64imac-unknown-none-elf
   x86_64-unknown-none`, then get the next `check` run green.
   Door: two-way. Effort: XS.
6. **The repository carries no mutation exemptions.**
   Finding: `.github/mutants-exempts` holds only its header. The census and triage ledger list two
   equivalent sites. `image::check_listing` carries `replace / with *`, which the census missed.
   The 2026-12-09 triage records `operations::file_name` with `replace -= with /=`; the loop never
   ends, so cargo-mutants reports a timeout, which the template judges as a survivor. The
   template's `mutants_gate.py` fails the weekly `mutation` run for an unexempted MissedMutant or
   Timeout.
   Evidence: repository `.github/mutants-exempts`;
   `notes/project-metrics/mutation-census.csv` latest row; `notes/project-metrics/mutation-triage.csv`;
   template `helpers/mutants_gate.py`.
   Change: rewrite `operations::file_name` to write the four decimal digits without the decrement
   loop (four assignments), so the hang mutant disappears. Add the exemption for
   `image::check_listing` in the template's form, `src/lib.rs: replace / with * in
   image::check_listing # <the triage reason>`, and the carried census row as a comment. Confirm
   with a `cargo mutants` run over the two functions or the first weekly run.
   Door: two-way. Effort: S.

### P2: later

7. **`docs/benchmarks.md` omits the operations benchmark.**
   Finding: the page opens "Two benchmarks read this crate: the throughput benchmark (`throughput`)
   and the walk pricing (`walk`)", while `operations` defines a third benchmark's phases, counts
   and file names.
   Evidence: the opening of repository `docs/benchmarks.md`; `src/lib.rs` `operations` module.
   Change: say three benchmarks and add a short `## Operations` section naming its phases, its 256
   files, 16 listings and 16 durable writes, and pointing to the module docs.
   Door: two-way. Effort: XS.
8. **`operations::file_name` names `f` as its prefix and hangs under one mutant.**
   Finding: the doc says "The name of file number `index`: `f` and its four decimal digits", but
   the function writes `prefix` and then the digits; the decrement loop's `replace -= with /=`
   mutant never terminates (P1-6).
   Evidence: `operations::file_name` in repository `src/lib.rs`.
   Change: say "`prefix` and the four decimal digits of `index`"; the loop rewrite in P1-6 closes
   the mutant.
   Door: two-way. Effort: XS.

## Decisions

### Decision 1: the public names added or renamed since 2026-11-22

The 2026-11-22 ruling (nifeos/nife#4009) ratified the crate name, the identity pair (now in
`moho_abi::blank_disk`) and the item names then in the crate. The package's Names section lists the
modules and constant added since and the two renames that follow the template's `ordinals` gate
(`escape::SECOND_FILE` to `UNGRANTED_FILE`, `tree::MANY_SECOND_BATCH` to `MANY_SHORT_BATCH`), with
the three callers that use the old names.

Ruled 2026-12-18 (UTC), option A, on nifeos/nife#5067: the six names are ratified as built:
`image`, `ext4_leg`, `operations`, `LINK_NAME`, `escape::UNGRANTED_FILE` and
`tree::MANY_SHORT_BATCH`. The `Name:` blocks stay provisional, since a lane never writes
`ratified`, and no rename lands. The crate as moved at `634582b522` carries these names.

- A. Ratify them as built, including the two renames, so the move lane updates the three callers.
  (Recommended)
- B. Ratify the newer names and give different names for `UNGRANTED_FILE` or `MANY_SHORT_BATCH`;
  the move lane applies them in the repository and its callers before the pin.
- C. Hold the clearance until the names change.

Door: two-way (unpublished, no tag; every pinner is a nifeos repository). Effort: S.

### Decision 2: the review package, the repository and milestone 1091

The repository `nifeos/file_system_fixture` stands at `afb94ba` on template v34
(`cc7b36fa1475`), matches the template's settings, and carries `publish = false` with no tag; its
`check` and `proofs` runs pass there. The package `notes/crate-reviews/filesystem-fixture.md`
gives the crate, API, names, dependencies, checks and remaining findings. Milestone 1091 assumed a
shared repository with a contract that has since folded into `moho_abi`; nifeos/nife#5035 sends
this crate to its own repository. Because it never tags or publishes, item 11's stranger run is
not owed.

Ruled 2026-12-18 (UTC), option A, on nifeos/nife#5067: the package is cleared and
`nifeos/file_system_fixture` is approved with `publish = false`, no tag and no publish. The record
marks 1091's Decision 1 and Decision 3 replaced and its item 11 Will not fix, and turns 1091
BUILT. The repository stands at `634582b522`, pinned by nifeos/nife#5067.

- A. Clear the package and approve the repository with `publish = false`, no tag and no publish;
  the record marks 1091's Decision 1 and Decision 3 replaced and its item 11 Will not fix, and
  turns 1091 BUILT. (Recommended)
- B. Hold the clearance; the crate stays in nife and this move waits.

Door: two-way (unpublished, no tag). Effort: S.

## Done when

Every finding reads Done, the two decisions are ruled, and the repository fixes and the nife side
have landed: `nifeos/file_system_fixture#3` at `634582b522` with `check` and `proofs` green, and
`nifeos/nife#5067` pinning that commit in the nine manifests, deleting
`crates/file_system_fixture`, and updating the workspace, callers, package, trust-boundary table,
template baseline, lockfiles and every remaining reference. The `.cargo/mutants-baseline.txt` row
`file_system_fixture 183 14 0 19` stays because the file equals the underlying 2026-10-19 census
row for row (`script/mutation-census --check-baseline`). Nothing tags or publishes.

## BUGS

- The review did not run Kani, a mutation run, the stranger test or the QEMU system tests; the
  mutation figures come from nife's weekly census and triage.
- `nifeos/ext4` pins the crate at `d7c5e44`, earlier than the repository's v34 commit; it compiles
  and uses neither renamed name, and bumping that repository's pin is outside this move.
- `docs/stranger-test.md` records `Last run: none`. No tag and no publish means no stranger run is
  due for this crate.

## Follow-on

- **Done.** Every finding landed in [nifeos/file_system_fixture#3](https://github.com/nifeos/file_system_fixture/pull/3)
  and [nifeos/nife#5067](https://github.com/nifeos/nife/pull/5067). The crate stands at
  `nifeos/file_system_fixture@634582b522`, with `check` and `proofs` green, and it never publishes.

## Index row

`file_system_fixture` is test data for a filesystem stack: 2,635 lines of library and tests,
`no_std`, no `unsafe`, no proofs, 25 unit tests, 1 integration test and 1 doctest at `634582b522`,
and two dependencies (`moho_abi` and `caretaker_start_conventions`). It moves from nife to
`nifeos/file_system_fixture` under nifeos/nife#5035, with `publish = false`, no tag and no publish.
The repository stands at `634582b522` with template v34 and green `check` and `proofs` runs. The
architect ruled both decisions on 2026-12-18 (UTC), option A: the six names are ratified as built
and the `Name:` blocks stay provisional, and the package and repository are cleared. nifeos/nife#5067
pins the crate and deletes the in-tree copy.
