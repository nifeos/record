---
crate: jh7110_watchdog
repository: partsfoundry/jh7110_watchdog
review: met
names: met
combine: met
soak: met
next: Release 0.2.0 with the ratified names (partsfoundry/jh7110_watchdog#27), then move nife to 0.2.0 by version
---
# First publish

An appendix to [the milestone](../1322-jh7110-watchdog-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source. 0.1.0 published before conditions 2 to 4 held, and no ruling waived them (ruled 2026-12-20 UTC, on [nifeos/record#722](https://github.com/nifeos/record/issues/722)). This appendix judges conditions 1 to 3 after the fact, and condition 4 for the next release, 0.2.0, against its own pre-release tag.

1. The outside review has closed: met. [The milestone](../1322-jh7110-watchdog-outside-review.md) reads PARTIAL only for item 6, which waits for the 1.0 release, and every item before 0.1.0 reads Done. [partsfoundry/jh7110_watchdog#7](https://github.com/partsfoundry/jh7110_watchdog/pull/7) closes items 1, 2, 4 and 7, and [partsfoundry/jh7110_watchdog#8](https://github.com/partsfoundry/jh7110_watchdog/pull/8) builds option A of item 3, ruled 2026-12-13 (UTC).
2. The names stand ratified: met, though not at the publish. The names rounds of 2026-12-15 and 2026-12-16 (UTC), which followed the publish, ruled every public name of the time ([partsfoundry/jh7110_watchdog#17](https://github.com/partsfoundry/jh7110_watchdog/issues/17)). 0.1.0 carries the names as published. [partsfoundry/jh7110_watchdog#18](https://github.com/partsfoundry/jh7110_watchdog/pull/18) lands the six renames of those rounds on `main`, and [partsfoundry/jh7110_watchdog#42](https://github.com/partsfoundry/jh7110_watchdog/pull/42) lands the names ruled on 2026-12-25 (UTC). [partsfoundry/jh7110_watchdog#27](https://github.com/partsfoundry/jh7110_watchdog/issues/27) releases them in 0.2.0.
3. The crate stays standalone, or its combine question has settled: met. [1332](../1332-jh7110-watchdog-release-review.md), its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space), weighs `arm-sp805` 0.3.0 at the register level and finds that the crate stays standalone. The review reads BUILT, and its doors D1 to D3 are ruled.
4. The pre-release tag has soaked: met. Judged against `v0.2.0-pre.1`, at `2cfa193`, read on 2026-12-26 (UTC). The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. [nifeos/nife#5421](https://github.com/nifeos/nife/pull/5421) pins the crate at `v0.2.0-pre.1` at `2cfa193` in `kernel/Cargo.toml`, and `Cargo.lock` records the tag's commit. On nife's `main`, `git grep -n 'path = .*crates/jh7110_watchdog' -- '*.toml'` prints nothing and no `[patch]` names the crate. The CI run [51940632612](https://github.com/nifeos/nife/actions/runs/51940632612) on nife's `main` concluded `success` on `98ea39763778aded446bec1fb24b18403061868e`, the merge commit of [nifeos/nife#5421](https://github.com/nifeos/nife/pull/5421).
   - 2, the weekly workflow green: met. Weekly run [51843568415](https://github.com/partsfoundry/jh7110_watchdog/actions/runs/51843568415) concluded `success` on `main` at `2cfa193`; it is the newest weekly run read on 2026-12-26.
   - 3, a release dry run green: met. Release run [51843083530](https://github.com/partsfoundry/jh7110_watchdog/actions/runs/51843083530) (`version=0.2.0-pre.1`, `dry-run=true`, `publish=false`) concluded `success`. The run skipped its `tag` and `publish` jobs, and no `v0.2.0` tag exists. Tag-only run [51843456656](https://github.com/partsfoundry/jh7110_watchdog/actions/runs/51843456656) concluded `success` and made `v0.2.0-pre.1` resolve to `2cfa193`.
   - 4, the stranger test dated: met. On the crate's `main`, `docs/stranger-test.md` reads `Last run: 2026-12-25`, with its appendix `docs/stranger-test-runs/2026-12-25.md`. Commit `d1ce26c` recorded the appendix, reworded by `5a48eff`.
   - 5a, nife pinned at the tag: met. On nife's `main`, `git grep -n '^jh7110_watchdog = ' -- '*.toml'` prints only the line in `kernel/Cargo.toml`: `jh7110_watchdog = { version = "0.2.0-pre.1", git = "https://github.com/partsfoundry/jh7110_watchdog", rev = "2cfa193fc20e1cf219e26072a775fd1fdc04f08e" }`. No `[patch]` names the crate, and `Cargo.lock` records the git source at that rev.
   - 5b, `cargo-semver-checks` finds no break from the tag to `main`: met. On the crate's `main` at `26f607d`, the merge of [partsfoundry/jh7110_watchdog#45](https://github.com/partsfoundry/jh7110_watchdog/pull/45), `cargo semver-checks --baseline-rev v0.2.0-pre.1 --release-type minor` (cargo-semver-checks 0.51.0) exited 0: `202 checks: 202 pass, 58 skip`. Against `v0.1.0`, the same command exited 100 with `202 checks: 198 pass, 4 fail, 0 warn, 58 skip`. Read as a minor release from 0.1.0 to 0.2.0, the 0.2.0-pre.1 section of `CHANGELOG.md` accounts for its four failed lints. The command reported these four, and no other lint or item:
     - `copy_impl_added`: `DiscoverError` (`DiscoverError` implements `Copy`);
     - `pub_module_level_const_missing`: `LOAD`, `VALUE`, `CONTROL`, `INTERRUPT_CLEAR`, `WDOGMIS`, `LOCK` and `WINDOW_USED` (the renames of the eight names; the offsets end in `_REGISTER` and `WINDOW_USED` becomes `WINDOW_USED_BYTES`);
     - `struct_pub_field_missing`: `skipped` and `truncated` of `ClocksAndResets`, and `base`, `size_bytes`, `compatible` and `clocks_and_resets` of `Discovered` (`ClocksAndResets` loses its `truncated` and `skipped` fields, `Discovered::base` becomes `base_physical_address`, and `Discovered` has accessors where it had public fields);
     - `struct_pub_field_now_doc_hidden`: `size_bytes`, `compatible` and `clocks_and_resets` of `Discovered` (the same accessor change).
   - 5c, no open issue, milestone or `BUGS` entry proposes a break: met. Read on 2026-12-26 (UTC):
     - The repository's open issues are [partsfoundry/jh7110_watchdog#47](https://github.com/partsfoundry/jh7110_watchdog/issues/47), [partsfoundry/jh7110_watchdog#44](https://github.com/partsfoundry/jh7110_watchdog/issues/44), [partsfoundry/jh7110_watchdog#27](https://github.com/partsfoundry/jh7110_watchdog/issues/27), [partsfoundry/jh7110_watchdog#26](https://github.com/partsfoundry/jh7110_watchdog/issues/26) and [partsfoundry/jh7110_watchdog#20](https://github.com/partsfoundry/jh7110_watchdog/issues/20); they are soak, release and ledger work, and none proposes a break.
     - `README.md`'s `BUGS` entries state limits, and none proposes a break. They cover one board with netboot only, no reset-cause register, `CORE_CLOCK_HERTZ` as the clock tree's source rate, a pet near full only, and `discover` trusting the parent bus's cell counts.
     - `CHANGELOG.md`'s `BUGS` entry states a limit, and it proposes no break: the template's lag check guards the CI pin.
     - The unbuilt milestones naming the crate on record `main` are 0593, 0819, 1019, 1129, 1192 and 1322, each PARTIAL; 1332 reads BUILT. None proposes a break before this release.
     - 0593 leaves only argon's Tegra X1 watchdog outstanding, which is another part.
     - 0819 leaves the repository and release steps of `jh7110_clock_and_reset` and names `jh7110_watchdog` only as a builder of its own `DevicePlan`.
     - 1019 leaves citation and fact corrections, including item 10 on the `SP805` naming and `WDOGMIS`, which change text and not the interface.
     - 1129's lane L for `jh7110_watchdog` reads Done with 1332.
     - 1192 reuses the kernel's watchdog arm and pet sequences and proposes no crate change.
     - 1322 leaves item 6, types of other 0.x crates in signatures, waiting on the 1.0 release, and names its items before the first release Done.
     - [1332's later-items.md](../1332-jh7110-watchdog-release-review/later-items.md) P2-1 says `device_tree_blob` 0.2.0 and `jh7110_clock_and_reset` 0.1.0 appear in signatures and changes nothing before 1.0. P2-2 says rates are bare `u64`s, changes nothing before the release, and leaves an optional `fugit` adapter for later. Neither proposes a break before this release.
     - `gh search issues --owner nifeos --owner partsfoundry --state open jh7110_watchdog` returned the crate issues above and open issues in other repositories, none of which proposes a break here. They are:
       - [nifeos/agent_workflow#360](https://github.com/nifeos/agent_workflow/issues/360) (crate-workflows tag drift), [nifeos/agent_workflow#705](https://github.com/nifeos/agent_workflow/issues/705) (assignment and triage of issues), [nifeos/agent_workflow#601](https://github.com/nifeos/agent_workflow/issues/601) (native Priority and type migration), [nifeos/agent_workflow#388](https://github.com/nifeos/agent_workflow/issues/388) (orchestrator script), [nifeos/agent_workflow#475](https://github.com/nifeos/agent_workflow/issues/475) (cleanup small findings in agent_workflow, whose one line naming this crate is about review tooling), and [nifeos/agent_workflow#147](https://github.com/nifeos/agent_workflow/issues/147) (a repository ledger).
       - [nifeos/nife#4298](https://github.com/nifeos/nife/issues/4298) (bench checklist, whose watchdog step runs the soak on radon), [nifeos/nife#5090](https://github.com/nifeos/nife/issues/5090) (a repository ledger), and [nifeos/record#943](https://github.com/nifeos/record/issues/943) (this request).
       - [partsfoundry/crate-workflows#533](https://github.com/partsfoundry/crate-workflows/issues/533) (label palette), [partsfoundry/jh7110_clock_and_reset#65](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/65) and [partsfoundry/device_tree_blob#109](https://github.com/partsfoundry/device_tree_blob/issues/109) (repository ledgers), and [partsfoundry/jh7110_clock_and_reset#71](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/71) (names round of the combined crate).
     - For [partsfoundry/jh7110_clock_and_reset#71](https://github.com/partsfoundry/jh7110_clock_and_reset/issues/71), this crate keeps its `jh7110_clock_and_reset = "0.1.0"` requirement in `Cargo.toml`, and `Cargo.lock` resolves 0.1.0. The eight renames ruled on 2026-12-26 do not reach its interface before this release; a later move to the renamed version follows P2-1.

## Published

The crate is on crates.io at 0.1.0, published on 2026-12-15 (UTC) with the first-publish token, from
the version that
[partsfoundry/jh7110_watchdog#14](https://github.com/partsfoundry/jh7110_watchdog/pull/14) set.
`github:partsfoundry:crate-maintainers` is its owner beside calef. nife takes it from git: `kernel`,
its one consumer, pins the pre-release tag `v0.2.0-pre.1` at `2cfa193` by `rev`, at version
`0.2.0-pre.1` with the ratified names and `device_tree_blob` 0.2.0, so `Cargo.lock` records that commit
and no registry checksum ([nifeos/nife#5421](https://github.com/nifeos/nife/pull/5421)). The next
release carries the ratified names and the other breaks of 1332, under the crate's semver rules. The
two board runs that
[the review package](../../../notes/crate-reviews/jh7110-watchdog.md#outstanding) names, a reset
into a boot from a memory card and a pet while a first expiry is pending, have not run yet, and the
milestone's BUGS keeps them.
