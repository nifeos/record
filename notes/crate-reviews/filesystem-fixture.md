# Review package: `file_system_fixture`

*Name: provisional, minted by lane lane/5035-file-system-fixture-move. The `file_system_fixture`
package of [crate-reviews.md](../crate-reviews.md).*

The architect reads this to clear the crate for its move to its own repository,
`nifeos/file_system_fixture`, under [nifeos/nife#5035](https://github.com/nifeos/nife/issues/5035):
`publish = false`, no tag and no publish. The crate sits off journey 5 and never publishes.
The architect cleared this package and approved the repository on 2026-12-18 (UTC), option A, on
[nifeos/nife#5067](https://github.com/nifeos/nife/pull/5067): `publish = false`, no tag and no
publish, and the six names listed under Names are ratified as built with the `Name:` blocks left
provisional. The repository fixes landed in
[nifeos/file_system_fixture#3](https://github.com/nifeos/file_system_fixture/pull/3), merged at
`634582b522e61a68efb17a979697e648a90ce2d8` with template `v34`
(`cc7b36fa1475ada66bbf95bf7e0572dcb845952a`). Its `check` and `proofs` runs are green there, and
nifeos/nife#5067 pins that commit and deletes the in-tree copy. Its outside review is
[milestone 1329 (`file_system_fixture`: what an outside maintainer would fix before its move)](../../design/roadmap/1329-file-system-fixture-outside-review.md).
Milestone 1091 (`file_system_fixture`: what an outside maintainer would fix before it leaves) is
the earlier review, and its package and findings are the starting point here. This package
reconciles them with the move: `file_system_contract` folded into `moho_abi` as `moho_abi::block`
and `moho_abi::file_system` (nifeos/nife#4563), and the 2026-12-17 ruling in nifeos/nife#5035 sends
the fixture to `nifeos/file_system_fixture` with `publish = false`, no tag and no publish. The
shared repository that Decision 1 chose no longer stands.

## In one paragraph

Test data for a filesystem stack: the names and contents of the files a test image ships, the
verdict words and bitmaps of the witnesses that probe it, and the shapes of the walk, throughput
and file-operations benchmarks. It also carries a host harness that stages an image and reads a
staged image back, naming the first entry that differs. The image
builder, the in-guest client, the filesystem server's tests and the system tests read the same
constants, so a disagreement is a compile error or a failed compare rather than a failed boot. It
is `no_std`, has no `unsafe` and no proofs, and has two dependencies: `moho_abi` for the
`file_system` module, and `caretaker_start_conventions` for the grant limit names must fit. At
`634582b522` its library holds 1,985 lines and its tests 656. The repository tracks 45 files
including the template scaffold. The crate has 14 public modules, 25 host unit tests, 1 integration
test and 1 doctest at `634582b522` (24 unit tests at `afb94ba`).

## Identity

| item | value |
|---|---|
| crate | `file_system_fixture`; the name was ratified 2026-11-22 (UTC) in nifeos/nife#4009, and the crate never publishes |
| identity values | none in the crate. The `blank` interface's `INTERFACE_ID` 16 at `VERSION` 1 folded into `moho_abi::blank_disk` (nifeos/nife#4560) |
| version | `0.1.0`; no tag |
| edition, `rust-version` | 2024, 1.88 |
| license | `MIT OR Apache-2.0`, both texts at the crate root; nothing adapted |
| `publish` | `false`; the repository carries no tag and publishes nothing |
| `repository` | `https://github.com/nifeos/file_system_fixture` |
| dependencies | `moho_abi = { version = "0.1.0-pre.2", git = "https://github.com/nifeos/moho_abi", rev = "45c95bc7cbb8afb28e9792c7b3fe5f0edf5f03e3" }`; `caretaker_start_conventions = { version = "0.1.0", git = "https://github.com/nifeos/caretaker_start_conventions", rev = "e996e929c10f0b9cbace9336c08d597f28ebc2ec" }` |
| `unsafe` | none; the crate has no `unsafe` site |
| harnesses | none; no falsification patch |
| mutation census | 2026-12-07: 293 tested, 267 caught, 1 missed, 0 timeout, 25 unviable. The missed mutant and the timeout in nife's triage ledger are equivalent |
| size | nife crate 12 tracked files, 2,635 lines of `src` (1,979 in `src/lib.rs`, 656 in `src/tests.rs`); repository 45 tracked files |
| tests | 25 host unit tests, 1 integration test (`tests/host_directory.rs`) and 1 doctest (the README example) at `634582b522` (24 host unit tests at `afb94ba`) |

## Who in nife depends on it

Ten manifests linked the crate by path at nife `main` `d008b80`; nifeos/nife#5067 pins it by `rev`
at `634582b522`. The manifests are `components`, `kernel` (optional
under the `bench` feature), `redoxfs_server`, `std_exerciser`, `system_tests`, `xtask`,
`crates/walk_pricing`, `crates/program_table` (dev-dependencies), `fixtures`, and
`tools/ext4_oracle`, which leaves with the ext4 move in nifeos/nife#5030. The issue's nine
consumers are the first nine. `nifeos/ext4` already pins the crate at `d7c5e443` (the `v33` root
commit); it uses neither of the two names the repository renamed.

Three nife callers used the two old names and followed the rename in nifeos/nife#5067:
`fixtures/src/fs_test_client/file_attacker.rs` and
`system_tests/src/user/filesystem_tests.rs` used `escape::SECOND_FILE`, and
`crates/program_table/tests/grant_plan_agreement.rs` used `tree::MANY_SECOND_BATCH`.

Tooling rows and shared lists named the crate: `packages/fixtures.package.toml` (`interfaces`),
`helpers/trust_boundary_crates.tsv`, `helpers/template_report_baseline.txt` (row
`file_system_fixture abbreviations 51`), `.cargo/mutants-baseline.txt`, the workspace `members`
list and every lockfile that resolved it. The move dropped those rows and updated the lockfiles,
except `.cargo/mutants-baseline.txt`, which keeps the row `file_system_fixture 183 14 0 19`: that
file equals the underlying 2026-10-19 census row for row, so
`script/mutation-census --check-baseline` refuses its removal. The project-metrics mutation census
row is historical and stays.

## What was run

| check | result |
|---|---|
| `cargo test --locked` in `nifeos/file_system_fixture` at `634582b522` | 25 unit tests, 1 integration test and 1 doctest pass (24 unit tests at `afb94ba`) |
| `check` and `proofs` runs on `nifeos/file_system_fixture` `main` at `afb94ba` | every required job succeeds (lag, standalone, coverage, fmt, miri build, clippy, tests, supply-chain, kani, falsify) |
| `python3 helpers/standalone.py --manifest-dir . --allow-unpublished` (crate-workflows v34) | exit 0 |
| `python3 helpers/name_block.py check --manifest Cargo.toml src/lib.rs` | 279 blocks read, every one well formed |
| `script/check-settings nifeos/file_system_fixture` (v34) | exit 0, matches the template |
| `script/crate-review-packet file_system_fixture` at nife `d008b80` | 12 tracked files, 2,635 lines of `src`, 0 `unsafe`, 0 harnesses, 10 dependent manifests, 1 milestone citation and 1 path dependency in nife's copy |
| `script/crate-move --dry-run --no-build` with v34 | the nife copy reports 7 findings (nife-copy text and the path dependency); the scaffold it stages sets the three bare-metal targets, while the existing repository's `ci.yml` leaves `targets:` empty |

Not run: Kani (no harnesses), the stranger test (no tag), a local mutation run (the weekly census
gives it), `cargo-semver-checks`, the publish rehearsal, and the QEMU system tests that read the
fixture back. No check needs real hardware.

## Public API

| group | items |
|---|---|
| crate root | `MOTD_NAME`, `LINK_NAME`, `MOTD`, `SCRATCH_NAME`, `SCRATCH_PLACEHOLDER`, `WRITE_PATTERN`, `SUCCESS`, `VERDICT`, `THROUGHPUT_NAME`; the shared-frame witness: `SHARED_VICTIM_NAME`, `SHARED_USURPER_NAME`, `SHARED_VICTIM_BODY`, `SHARED_USURPER_BODY`, `SHARED_SUBSTITUTED`, `SHARED_ISOLATED`, `SHARED_UNEXPECTED` |
| `throughput` | `UNIT_BYTES`, `TOTAL_BYTES`, `BLOCKS`, `WARMUP_TRANSFERS`, `SEQUENTIAL_WRITE`, `SEQUENTIAL_READ`, `RANDOM_READ`, `RANDOM_WRITE`, `RECORD_READ`, `RECORD_BYTES`, `PAYLOAD_FILL`, `PHASES`, `ROLE`; `name` |
| `operations` | `FILES`, `LISTINGS`, `SYNCS`, `SYNC_BYTES`, `DIRECTORY_NAME`, `SYNC_FILE_NAME`, `ROLE`, `PHASES`, `CREATE`, `STATUS`, `LIST`, `RENAME`, `REMOVE`, `DURABLE_WRITE`; `file_name`, `BEFORE`, `AFTER`, `name` |
| `tree` | the fixed tree: `SUB`, `INNER`, `INNER_BODY`, `DEEPER`, `LEAF`, `LEAF_BODY`, `OTHER`, `SECRET`, `SECRET_BODY`, `ABSOLUTE_INNER`, `ABSOLUTE_SECRET`, `MADE`, `MADE_BODY`, `MADE_DIRECTORY`, `MOVED`, the `NAVIGATION_*` family, `REDIRECTION*`, `RMTREE`, `RM_*`, `GLOBSET`, `GLOB_*`, `GLOBMANY`, `MANY_*` including `MANY_FIRST_BATCH` and `MANY_SHORT_BATCH`, `ROOT_ENTRIES` |
| `walk` | `ROOT`, `CHAIN`, `LEVEL`, `DEPTH`, `LEVEL_FILE`, `WIDE`, `WIDE_FILES`, `NARROW`, `BYTE_REGION`, `BYTE_REGION_FILES`, `SMALL_BODY`, `sized_byte`, `wide_name`, the `WALK_*` totals, `RG_*`, `MATCH_PATH_BYTES`, `rg_match_path` |
| witness modules | `escape` (`UNGRANTED_FILE`, `WROTE`, `TRUNCATED`, `CREATED`, `FORGED_HANDLE`, `GRANTED_READ_FAILED`, `WROTE_ATTRIBUTE`, `GRANTED_ATTRIBUTES_FAILED`, `ALL`); `directory_escape`, `endpoint_boundary`, `mounted_tree`, `navigation`, `globbing` and `attributes`, each with its bits and `ALL`; `attributes` adds `EXPECTED`, `PROBE`, `PROBE_MOVED`, `NAME`, `VALUE` and `KIND` |
| `crash` | `NAME`, `INITIAL`, `A`, `B`, `CUT`, `SAW_A`, `SAW_B`, `SAW_NEITHER` |
| `ext4_leg` | `STOP_ON_SEND`, `MOUNT_REFUSED`, `UNMOUNTED`, `UNMOUNT_FAILED` |
| `image` | `Body` (`Bytes`, `Sized`; `len`, `is_empty`, `byte`, `fill`), `Kind` (`Directory`, `File`), `Entry` (`index`, `path`, `kind`), `ENTRIES`, `DIRECTORY_SLOTS`, `for_each`, `Reader` (`list`, `read`), `Mismatch` (`Failed`, `Unexpected`, `Repeated`, `Missing`, `Short`, `Long`, `Differs`), `verify` |

No type from another crate appears in a public signature; the crate uses `moho_abi`'s constants in
its values and doc links, and `caretaker_start_conventions` in its tests and example. No item
holds a lock or runs in interrupt context. A stranger meets three limits. Much of the crate
describes the QEMU test runs of its first stack. `image::verify` checks names and bytes, not
permissions or timestamps, and lets the root hold names the plan does not. The programs that drive
the witnesses live in the stack that uses the crate.

## Proofs and falsification patches

There are none: no Kani harness, no falsification patch. The crate's 25 unit tests at `634582b522` check the
witness bits for overlap and that each `ALL` names every bit its module declares, check the walk
totals against the shape, check `rg_match_path` and `wide_name` bounds, and check the plan against
`image::verify`. The integration test stages and damages a host directory. The recorded mutation
census has one missed mutant, `image::check_listing`'s `replace / with *`, and the triage ledger
records one equivalent timeout, `operations::file_name`'s `replace -= with /=`; see finding P1-6.

## Names

`python3 helpers/name_release.py --draft file_system_fixture` lists 261 names: `tests` is the
standing module name (ratified 2026-11-20 (UTC)), and 260 names carry `Name:` blocks that read
`provisional`, including the crate name. The `Name:` blocks stay, as nifeos/nife#5035 rules, and a
lane never writes `ratified`. The source carries 279 `Name:` blocks, and the template's
`name_block.py` reads every one as well formed. The manifest's old `# Name:` note is not a block
the template's grammar recognizes (it reads `//!` and `///` blocks) and it named the architect, so
the v34 adoption removed it to keep `check / standalone` green.

The architect ratified the crate name, the identity pair (`INTERFACE_ID` 16 at `VERSION` 1, now in
`moho_abi::blank_disk`) and the item names then in the crate on 2026-11-22 (UTC) in
nifeos/nife#4009. Since that ruling the crate gained the `image`, `ext4_leg` and `operations`
modules and the `LINK_NAME` constant with their items. The repository's v34 adoption renamed
`escape::SECOND_FILE` to `escape::UNGRANTED_FILE` and `tree::MANY_SECOND_BATCH` to
`tree::MANY_SHORT_BATCH` (commit `8eb03877`), after the template's `ordinals` gate refused
`second` at ceiling 0. Ruled 2026-12-18 (UTC), option A, on nifeos/nife#5067: the six names are
ratified as built (`image`, `ext4_leg`, `operations`, `LINK_NAME`, `escape::UNGRANTED_FILE` and
`tree::MANY_SHORT_BATCH`). The `Name:` blocks stay provisional, since a lane never writes
`ratified`, and no rename lands. The crate as moved at `634582b522` carries these names, and
nifeos/nife#5067 follows the two renames in the three caller files above.

## License

`MIT OR Apache-2.0`. Both texts are at the crate root, and the crate adapts no source.

## What blocked the move

| item | outcome |
|---|---|
| The review package clearance and the repository approval (Decision 2). | Cleared and approved 2026-12-18 (UTC), option A, on nifeos/nife#5067: `publish = false`, no tag and no publish. |
| The public names added or renamed since 2026-11-22 (Decision 1). | Ruled 2026-12-18 (UTC), option A, on nifeos/nife#5067: the six names are ratified as built, the `Name:` blocks stay provisional, and no rename lands. |
| The repository fixes: the README, description and `docs/benchmarks.md`; the source path into nife and the `file_name` rewrite; the CI targets; the mutation exemptions. | Done in nifeos/file_system_fixture#3, merged at `634582b522`. |
| The nife side: pin the landed commit by `rev` in the nine manifests, update the three callers, delete `crates/file_system_fixture`, and update the workspace, packages, trust-boundary table, template baseline, mutation baseline and lockfiles. | Done in nifeos/nife#5067, merged at `7563088152`; the `.cargo/mutants-baseline.txt` row stays as noted above. |

`nifeos/ext4`'s pin at `d7c5e443` compiles and uses neither renamed constant; bumping that
repository's pin is outside this move.

## Decisions for the architect

### Decision 1: the names added or renamed since 2026-11-22

The 2026-11-22 ruling (nifeos/nife#4009) ratified the crate name, the identity pair and the item
names then in the crate. Since then the crate gained `image`, `ext4_leg` and `operations` and
`LINK_NAME` with their items, and commit `8eb03877` renamed `escape::SECOND_FILE` to
`escape::UNGRANTED_FILE` and `tree::MANY_SECOND_BATCH` to `tree::MANY_SHORT_BATCH` because the
template's `ordinals` gate refuses `second` at ceiling 0. Nife's copy held the old names, and
three caller files used them; nifeos/nife#5067 moved the crate and followed the renames.
`nifeos/ext4` pins the crate at `d7c5e443` and uses neither old name.

Ruled 2026-12-18 (UTC), option A, on nifeos/nife#5067: the six names are ratified as built, the
`Name:` blocks stay provisional, and no rename lands.

- A. Ratify the names as built, including the two renames, and let the move lane follow them in the
  three callers. (Recommended)
- B. Ratify the newer names and rename `UNGRANTED_FILE` or `MANY_SHORT_BATCH` to names you give;
  the move lane applies the names in the repository and the callers before the pin.
- C. Hold the clearance until the names are settled.

Door: two-way before any tag; every pinner is a nifeos repository. Effort: S.

### Decision 2: the package, the repository and milestone 1091

`nifeos/file_system_fixture` exists at `afb94ba` with template v34, settings that match the
template, `publish = false`, no tag and no publish, and `check` and `proofs` green. This package
lists the crate, its API, its names, its dependencies, the checks run and the remaining findings.
Milestone 1091 was written when the crate was to share a repository with `file_system_contract`;
that contract folded into `moho_abi`, and nifeos/nife#5035 sends the fixture to its own repository.
Its item 11, a stranger run before a tag, is not owed because the crate never tags or publishes.

Ruled 2026-12-18 (UTC), option A, on nifeos/nife#5067: the package is cleared and
`nifeos/file_system_fixture` is approved with `publish = false`, no tag and no publish. The
repository stands at `634582b522`, and nifeos/nife#5067 pins it.

- A. Clear the package, approve `nifeos/file_system_fixture` with `publish = false`, no tag and no
  publish, and let the record mark 1091's Decision 1 and Decision 3 replaced and item 11 Will not
  fix, with 1091 BUILT. (Recommended)
- B. Hold the clearance; the crate stays in nife and this move waits.

Door: two-way (unpublished, no tag). Effort: S.

## Recommendation

Cleared and moved: the architect cleared this package, approved `nifeos/file_system_fixture` with
`publish = false`, no tag and no publish, and ratified the six names as built on 2026-12-18 (UTC),
option A, on nifeos/nife#5067. The repository fixes landed in nifeos/file_system_fixture#3 at
`634582b522`, with `check` and `proofs` green. nifeos/nife#5067 pins that commit by `rev` in the
nine nife manifests, deletes `crates/file_system_fixture`, updates the callers and the tooling
rows, and runs the nife gates. Nothing tags or publishes.
