---
status: NOT-STARTED
promoted_from: the-contract-crates-leave-in-this-order
raised: 2026-11-01
milestone_dependencies: 755, 956
decision_dependencies: 151, 305
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1017. The contract crates leave in this order

Raised 2026-11-01 (UTC) by the lane `lane/contract-crates-move-order`. It answers in what order the
22 crates the first cut's programs link could leave this repository, and what policy makes
breaking change safe across repositories. Every new name is provisional.

Reuse: `cargo metadata`, git's rename detection, milestone 610's series, milestone 956's constants,
the crate template and basalt's gate.

Two directions from the architect, both dated 2026-11-01 (UTC), frame it:

- Crossing repositories is the goal of the split (§151 (the goal of the repository split is
  independent release)), not a cost to avoid, and the project should become good at changes that
  span two repositories. Contract crates should carry versions and may leave `nifeos/nife`, so others
  can write alternative implementations. Waiting for a crate to settle is not a criterion.
- Anything that leaves must not reference back into nife. So a crate leaves bottom-up in the
  dependency graph, before or with every program that links it, and nothing that has left depends
  on a path or a pin into nife.

Appendices: [measurements](1017-the-contract-crates-leave-in-this-order/measurements.md), [prior
art](1017-the-contract-crates-leave-in-this-order/prior-art.md) and [questions for the
architect](1017-the-contract-crates-leave-in-this-order/questions.md).

## What the measurements say

Measured at `nifeos/nife@a8b7524d7` with one script, reproduced in the measurements appendix.

- Through normal dependencies the 22 link no other nife crate. Fifteen are leaves, four sit one
  layer up and three sit two up.
- 39 crates that stay link at least one of the 22. `moho_abi` alone has 12, the kernel among them.
- In 30 days 348 focused commits touched the 22. 244 of them (70%) also changed code outside the
  22. Only 5 spanned two of the 22 and stayed inside them, so grouping them saves almost no
  crossings.
- Identity values (a `MAGIC`, a `VERSION`) changed five times in 90 days. Two reverts followed
  within a day, `current_cpu_contract` on 2026-10-21 and `program_argument_contract` on 2026-10-30, because
  basalt's published programs still compared the old value.
- The packages differ. `disk-tools` reaches 12 of the 22 and not `grant_plan`. `process-tools`
  reached 13 and `core-tools` 15, both through `grant_plan` (appendix re-measures). With the `INTERFACES` macro, whose note
  type is in the leaf `interfaces_note`, they reach 13, 14 and 16.

## What a crate references in nife that blocks its move

Each crate inherits `license` and `lints` from nife's workspace manifest; each move writes them as
literals. `system_tests` is a dev-dependency of most of them; that edge points from nife to the
crate, which the direction permits. All five references that blocked a move when measured are gone.
The last was a `capability_manifest_note` test that read nife's `fuzz/seeds/`; its seeds and fuzz
target left with the crate ([nifeos/nife#5076](https://github.com/nifeos/nife/pull/5076)).

Six more of the 22 have fuzz targets in nife's `fuzz/` workspace, which point from nife to the
crate and do not block.

## The order, and where each crate goes

The architect reads each crate's code by hand once, at its first publish (condition 4 of §247 (the
split begins with basalt holding nife, and `procps` moves first), ruled 2026-12-10 UTC). A crate also needs a tagged release whose commit carries its Cargo version, the baseline
for `cargo-semver-checks --baseline-rev`. A crate whose interface still breaks may leave, each
break a new tagged release.

The rule: a crate leaves when every crate it links (normal, build and dev) has left or leaves with
it, and no file in it names a nife path. Within a layer, the cheapest coordination goes first. Ruled 2026-11-01 (UTC): each
package leaves as soon as the shared crates it links have left, in the order `disk-tools`, `process-tools`,
`core-tools`, replacing milestone 756's single cut. A repository per package or per layer is
refused. The crates whose disposition is contribute (`globally_unique_id_partition_table`,
`byte_glob`, `domain_name_system`) move in this order too (ruled 2026-11-01 UTC); only the offer
waits.

Where a crate goes:

- `partsfoundry` holds only crates a stranger could use. A crate useful only to nife, or to its
  sibling capability monokernel (not yet named), stays in `nifeos` (ruled 2026-12-08 UTC). So
  `user_mode_runtime` leaves as `nifeos/user_mode_runtime`, interface 20 moves into `moho_abi`,
  and the `ext4` package (name ratified the same day) leaves as `nifeos/ext4`, with `ext4-oracle`.
- A contract crate leaves as a module of `nifeos/moho_abi` that keeps its own `INTERFACE_ID` and
  `VERSION`, since only Moho can use it (ruling 03b of milestone 1129 (the combine review),
  2026-12-01 UTC).
- `file_system_fixture` leaves as `nifeos/file_system_fixture` unpublished (nifeos/nife#5035).
  `boot_ladder` and `grant_plan` stay in nife unpublished by that ruling.
  `moho_partition_types` stays by decision 4 of milestone 1093 (`globally_unique_id_partition_table`:
  what an outside maintainer would fix).
- A milestone that produces a crate a stranger could use creates its `partsfoundry` repository from
  the crate template (`partsfoundry/crate-workflows`) under a provisional name; the crate lives
  there from its first commit. nife pins it; none goes in nife's `crates/`. Any other shared crate
  leaves the same way as a repository of its own (§316 (a program package leaves as one repository,
  with the crates only it uses)).
- The architect's approval comes at a crate's first publish, where its name is
  permanent; a repository can be renamed, a published name cannot (ruled 2026-12-10
  UTC).

| step | crates | where they stand |
|---|---|---|
| 0, the review pilot | `jh7110_entropy` | left, as its own repository |
| 1, the contract pilot | `block_roster_contract` | left, and folded into `moho_abi` |
| 2, leaves for `disk-tools` | `entropy_contract`, `clock_contract`, `counter_frequency_contract`, `file_system_contract`, `moho_abi`; then `socket_contract`; then `master_boot_record` and `globally_unique_id_partition_table` | the first five have left. `socket_contract` has folded into `moho_abi` as `moho_abi::socket` (nifeos/moho_abi#48). The two partition-table crates have left, as `partsfoundry/master_boot_record` (nifeos/nife#5056) and then `partsfoundry/globally_unique_id_partition_table` (nifeos/nife#5075) |
| 3 | `address_space_layout` and `interfaces_note`; then `current_cpu_contract`; then `user_mode_runtime` | the first two have left, as `moho_abi`'s `layout` and `interfaces_note` modules. `current_cpu_contract` has folded into `moho_abi` as `moho_abi::current_cpu` (nifeos/moho_abi#48). `user_mode_runtime` has left as `nifeos/user_mode_runtime` (nifeos/nife#5029): it is the runtime, and a contract never links the runtime (item 3 of milestone 607 (nife built and updated from packages)), so it is not a module of `moho_abi` |
| 4, first package | `disk-tools` | leaves after steps 2 and 3; what it linked from `file_system_fixture` and `moho_partition_types` is in `moho_abi` (nifeos/nife#4560) |
| 5, leaves for `process-tools` | `byte_sink_contract`, `byte_glob`, `program_argument_contract`, `domain_name_system` | all four have left; the two contracts fold into `moho_abi` |
| 6 | `machine_statistics_contract`, `domain_name_resolution_contract`, `capability_manifest_note` | `machine_statistics_contract` has folded into `moho_abi` as `moho_abi::machine_statistics` (nifeos/moho_abi#77). `capability_manifest_note` has folded into `moho_abi` as `moho_abi::capability_manifest_note` at `nifeos/moho_abi@b6aaa484342`, which nife took at `nifeos/nife@24e228a006` (nifeos/moho_abi#79, nifeos/nife#5076; nifeos/nife#5018 waives the wait for 03a, 03c and 03e). `domain_name_resolution_contract` has folded into `moho_abi` as `moho_abi::domain_name_resolution` (nifeos/moho_abi#78); `grant_plan` stays in nife |
| 7, second package | `process-tools` | leaves once its shared crates have, taking `number_writer`; `free` and `slabtop` still link `ledger_page_contract`, a contract crate that the rule above folds into `moho_abi` and that has no step in this table yet, and `program_table`, which stays in nife, for the slot in its `ledger_page` module. Where that slot goes is not settled, and no milestone holds it |
| 8 | `environment_contract`, then `core-tools` | `environment_contract` has left and folded into `moho_abi`. `rm` takes what it linked from `grant_plan` from `moho_abi::grant` (nifeos/nife#4560) |
| 9, `redoxfs` | `subtree_scope` and `memory_region_heap`, then `redoxfs` | the first two have left, as `nifeos/subtree_scope` (nifeos/nife#4203) and `nifeos/memory_region_heap` (nifeos/nife#5028); `redoxfs` keeps its own track, as one repository (ruled 2026-11-01 UTC); `talc` becomes a pinned upstream dependency (below) |
| 10 | `intrusive_queue`, then `inter_process_communication` | both have left as their own repositories; `nifeos/inter_process_communication` (nifeos/nife#5053) |
| 11 | `jh7110_clock_and_reset_contract` | folded into `moho_abi::jh7110_clock_and_reset` (nifeos/nife#4806; provisional, maintainer, 2026-12-10 UTC) |

The three folds from nife, `current_cpu_contract`, `socket_contract` and
`machine_statistics_contract`, apply ruling 03b's criterion to contract crates it did not list. Each
had a repository approved between 2026-11-19 and 2026-11-21 (UTC), never created. A fold reverses
at no cost until `moho_abi` publishes, so the maintainer decides it, provisionally.

`sealed_pair` is not one of the 22 and gets no repository until `nifefs` and `measured_boot` have
theirs (milestone 1107 (`sealed_pair`: what an outside maintainer would fix before it leaves)).

[What the pilots prove](1017-the-contract-crates-leave-in-this-order/the-pilots.md).

Two findings want lanes of their own:

- The slot constants programs use (`DOMAIN_SLOT`) and `grant_plan::Manifest` live in `grant_plan`.
  A leaf crate holding them would let `process-tools` and `core-tools` shed the planner.
- A contract crate's tests that drive nife's own implementation live in `system_tests`. A third
  party needs tests in the contract crate that drive any implementation.

## The version policy

Two numbers, two checkers, already separate in this tree:

- The Cargo version covers the Rust API. A move starts each crate at `0.1.0`. A break bumps the
  minor number and an addition bumps the patch, per Cargo's rule that the left-most nonzero number
  marks an incompatible change. Cargo's resolver then refuses to unify two incompatible versions.
  Ruled 2026-11-01 (UTC): a Rust-API break that bumps the minor needs no architect.
- The wire identity covers what a peer checks: `INTERFACE_ID` and the crate's `VERSION` constant
  (milestone 956 (the linked interfaces carry checkable versions)). A wire break bumps both the
  constant and the Cargo minor. A Rust-only break bumps only the Cargo minor.

The rule a peer checks is the one milestone 979 (interfaces a peer can check) ruled on 2026-10-29
(UTC). The system call ABI must match at spawn and never dual-serves. A shared page stays
single-version and its reader refuses another magic. A message contract serves N and N-1. This
proposal decides no wire format.

One rule is new, ruled 2026-11-01 (UTC): one revision per contract per image. basalt refuses an
image whose components pin different revisions of one contract, and the bump pull request that
moves a contract moves every pin of it together. Overriding the pins and building each as pinned
are refused. The image is then the coherent set that §235 (its source divides by
purpose) names. A pin is a git dependency on `nifeos/<crate>` by its release tag (`rev` before
the first tag), with its version stated.

Two checks move with each crate. nife's diff check, which fails a moved magic without its version
constant (milestone 956's step 4), joins the crate template. The template's `cargo-semver-checks`
compares against the last published release, but these crates stay unpublished while nife pins them
in git (§305 (git dependencies on `nifeos/*` only)), so it never fires.
`jh7110_entropy`'s pull request [#5](https://github.com/partsfoundry/jh7110_entropy/pull/5) renamed five public constants and drew no hold. The fix is to
compare against the commit whose manifest last changed version (`--baseline-rev`). Inside nife,
`cargo-semver-checks` stays refused.

Ruled 2026-11-01 (UTC): for a contract crate the `needs-architect` hold applies to a wire-identity
change only (`INTERFACE_ID`, `VERSION` or a magic). A Rust-API break must bump the Cargo minor,
checked mechanically, with no hold. Other crates, `jh7110_entropy` among them (milestone 818), keep
the hold on every break. Telling the two apart needs an identity to compare, and 14 of the 22 have
no `INTERFACE_ID` (the `OWED` table of milestone 956 (the linked interfaces carry checkable
versions)). Those 14 get one first, and until then their breaks keep the hold.

## What the integration gate must test

basalt's gate (milestone 755 (basalt v0 pins nife and runs its gate)) pins one component, nife, by
commit. It runs that commit's `script/ci-build test` on three architectures, builds basalt's
recipes twice for identical bytes, and boots an image.

It does not hold a second first-party pin. It cannot see two components pinning different revisions
of one contract. It reads no program's `INTERFACES` note against what the image serves. And it can
test a pair only after both halves merge, because a pin never names an unmerged commit. For a
contract and a consumer to land together it needs four things:

1. A `pins.toml` table for each contract and each program repository.
2. A coherence check that refuses an image whose components' lock files name two revisions of one
   contract (ruled 2026-11-01 (UTC)).
3. An interface agreement check: each program's `INTERFACES` entries against the versions the
   image's kernel and servers serve. That is the spawn check, run before boot over the whole image.
   A server's served versions can come from its own note; the kernel carries no note today, so it
   needs a list of its own.
4. A trial run, ruled 2026-11-01 (UTC): a manual dispatch that takes candidate commits, merged or
   not, of repositories in the `nifeos` organization, runs checks 2 and 3 and the system test, and
   writes no pin and no file. It never runs a fork's pull request, and never on a self-hosted runner
   for a fork. It proves a pair before either half merges. The pin rule stands: a pin never names an
   unmerged commit (§305 (git dependencies on `nifeos/*` only, pinned to a landed commit)).

## How a breaking change lands across two repositories

A real one took 53 minutes (`jh7110_entropy` pull request [#5](https://github.com/partsfoundry/jh7110_entropy/pull/5), then nife pull request #2979). The
[landing appendix](1017-the-contract-crates-leave-in-this-order/landing.md) works that case, then the
contract case for `block_roster_contract` in four steps. The page is single-version, so the three pins move
in one basalt pull request. A message contract serves N and N-1, so its steps may ship in separate
bumps.

## How nife consumes a crate that left

By release tag, or by `rev` before the first tag (§305 (git dependencies on `nifeos/*` only)). A
root `[workspace.dependencies]` entry would pin each contract once for
every nife crate. nife pins `jh7110_entropy` in three manifests, which pull request #2979 had to
move together. A local `[patch]` serves work on both sides and never reaches `main`.

The real cost is the second pull request: 53 minutes in the example above. Had all 22 lived
elsewhere for 30 days, up to 244 changes would have needed one. nife's tools that walk `crates/` also
lose each crate: the Kani reach list, the verify table, milestone 610 (the interface's stability is
measured weekly)'s series and the declaration check. Each must read the pinned checkout or the
crate's own repository instead.

## What a third-party implementation needs

- The contract outside nife with no path into it: a `moho_abi` module delivers that.
- The wire format as code (§311 (a contract between programs is code, not prose)); this exists.
- Tests in the contract crate that drive any implementation. Today none do.
- The version ledger, so N-1 means something to a stranger.
- basalt able to pin the alternative in place of nife's server: checks 1 to 3.

## Options considered

- A. Bottom-up, the order above: ruled 2026-11-01 (UTC), with each crate going where the list
  above that table says.
- B. Programs first, the 2026-10-04 order: refused; each program repository would pin nife for 12
  to 15 crates.
- C. All 22 in one move: it saves 5 crossing commits in 348 and gives no contract its own version.
- D. Highest churn first: bottom-up already fixes the place of `grant_plan`.
- E. Wait for crates to settle: refused.

## Reversibility

A move is cheap to undo while only nife and basalt consume it: copy the crate back. Other parties
act on four things: a repository name, a published crate version (crates.io never deletes one), an
`INTERFACE_ID` value and a release binary that compares a magic. The two reverts above came from
the fourth. So the moved crates stay unpublished under §305 until their own release milestone, and
ratifying the `INTERFACE_ID` values (milestone 979) comes before the first contract leaves.

## The seven questions

1. Considered: the options above.
2. The tree: `jh7110_entropy` left on 2026-10-31 and nife pins it by `rev`; the crate template exists;
   basalt pins nife; milestone 956 carries the constants.
3. Prior art: the appendix.
4. The premise holds: `disk-tools` needs 12 of the 22.
5. Cost: the measurements appendix.
6. Reversibility: above.
7. At equal effort the choice stands; within a layer, cheapest first is about learning cost.

## Where `talc` goes at step 9

Decided by the maintainer on 2026-11-01 (UTC), provisional; reversing costs one pull request, since
nothing depends on it yet. The architect approved the rule that the maintainer decides a two-way
door, and this first use. When `redoxfs` leaves, `talc`, patched to
`vendor/talc` today by the engine's and `redoxfs_server`'s manifests, becomes a git dependency of
`redoxfs` on its upstream, pinned by `rev` with `version`. Any divergence stays a patch file in the
`redoxfs` repository beside the engine's, naming the upstream revision it applies to. `talc` gets
no repository of nife's own. Not taken: a fork (needs approval), pinning nife for it, replacing the allocator.

Read-only checks, 2026-11-01 (UTC); the questions appendix has the detail:

- `vendor/talc` diverges from the crates.io 5.1.1 package in two files: two overflow fixes to fit
  checks in `src/base/mod.rs` and one new test. That is upstream pull request 57, still open.
- In nife, `allocation_cache`, `memory_region_heap` and `redoxfs_server` depend on `talc`. Only
  `redoxfs_server` and `tools/redoxfs_host` touch `redoxfs`; the rest stay on `vendor/talc`.
- Upstream states no AI-submission policy in its root files; issues and discussions are unverified.
  Its `lock_api` 0.4 requirement lags 0.5.0 by 11 days; `allocator-api2` is current.
- Open and unverified: how the patch applies to a git pin.

## The review packet

`script/crate-review-packet <crate>...` writes one packet per crate to
`target/crate-review-packets/<crate>.md`, never committed: the facts a reading needs, and a checklist
for the judgments. The API comes from rustdoc JSON, since `cargo public-api` is not installed. The
name is a provisional maintainer decision.

## BUGS

- Proposed milestone, provisional and unnumbered: the crate template, which holds every
  `cargo-semver-checks` break, labels only a moved `INTERFACE_ID`, `VERSION` or magic, and fails a Rust-API break
  that leaves the Cargo minor alone. It waits on the 14 crates getting an `INTERFACE_ID`.
- Proposed milestone, provisional and unnumbered: the QEMU runners start `redoxfs_server` from a
  pinned image, not a tree path. It blocks `redoxfs`.
- The packet omits the test list, the license notices and the `cargo-semver-checks` output.

## Index row

The order in which the 22 crates the first cut links leave this repository: bottom-up, a
contract crate as a module of `moho_abi` and any other shared crate as its own repository,
`disk-tools` as the first package. It sets
the version policy and the gate that let a breaking change land across two repositories.
