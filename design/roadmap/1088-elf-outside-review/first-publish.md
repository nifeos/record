---
crate: static_elf
repository: partsfoundry/static_elf
review: met
names: met
combine: met
soak: met
next: None. The crate is on crates.io
---
# First publish

An appendix to [the milestone](../1088-elf-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1088-elf-outside-review.md) reads BUILT, and
   [partsfoundry/static_elf#41](https://github.com/partsfoundry/static_elf/pull/41) closes its last item and
   answers the six behavior questions of the 2026-12-01 stranger run.
2. The names stand ratified: met. The public names of the move stand ratified (ruled 2026-11-21 UTC, [1088](../1088-elf-outside-review.md)). The names round of 2026-12-09 (UTC) ruled on the names [1210](../1210-static-elf-release-review.md)'s changes had added by then. A ruling of 2026-12-21 (UTC) names the P2-4 items as option B (`Note` with accessors `owner`, `kind` and `descriptor`, `Notes`, and `NoteSegment::notes`). A ruling of 2026-12-23 (UTC) on [partsfoundry/static_elf#35](https://github.com/partsfoundry/static_elf/issues/35#issuecomment-7972970526) keeps `Headers` and `Error::SegmentNotCongruent` and renames `Headers::segments` to `Headers::loadable_headers`, which returns `LoadableHeaders`. [partsfoundry/static_elf#49](https://github.com/partsfoundry/static_elf/pull/49) carries it, merged as `5aeabe8`. `Headers::file_size_bytes` follows [the units rule](../../../design/naming.md#units). Three parameter names stay provisional, listed in [the review package](../../../notes/crate-reviews/static-elf.md#names), and [a parameter name is no part of a signature's compatibility](../../../notes/crate-reviews.md). The crate had no open pull request on 2026-12-23 (UTC).
3. The crate stays standalone, or its combine question has settled: met. [1210](../1210-static-elf-release-review.md), its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space), reads BUILT. A ruling covers each of its one-way doors D1 to D6; D5 takes option A by the ruling of 2026-12-21 (UTC).
4. The pre-release tag has soaked: met, on all five end conditions. Judged on 2026-12-23 (UTC) against `v0.1.0-pre.3`, which names `69dbcc6`, the head of the crate's `main` that day. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met. No nifeos/nife manifest names the crate by path, and nife's CI passed on `main` at `b0b5d2a6` ([run 51276086327](https://github.com/nifeos/nife/actions/runs/51276086327)), the merge of [nifeos/nife#5198](https://github.com/nifeos/nife/pull/5198). The merge queue run [51273240980](https://github.com/nifeos/nife/actions/runs/51273240980) built and tested the same commit and passed.
   - 2, the weekly workflow green: met. Weekly run [51241832930](https://github.com/partsfoundry/static_elf/actions/runs/51241832930) passed at `69dbcc6`.
   - 3, a green dry run: met. Release run [51242554902](https://github.com/partsfoundry/static_elf/actions/runs/51242554902), a dry run at `69dbcc6`, passed and made no tag. Run [51243512309](https://github.com/partsfoundry/static_elf/actions/runs/51243512309) at the same commit made `v0.1.0-pre.3` and published nothing.
   - 4, the stranger test dated: met, judged again on 2026-12-24 (UTC). `docs/stranger-test.md` reads `Last run: 2026-12-24`, set by [partsfoundry/static_elf#53](https://github.com/partsfoundry/static_elf/pull/53), which records the run in `docs/stranger-test-run-2026-12-24.md`. The run was at `69dbcc6`, the commit `v0.1.0-pre.3` names, and passed. It found 13 findings, none a code defect; [partsfoundry/static_elf#53](https://github.com/partsfoundry/static_elf/pull/53) and [partsfoundry/static_elf#60](https://github.com/partsfoundry/static_elf/pull/60) address them, except finding 10, which is on the cleanup issue [partsfoundry/static_elf#48](https://github.com/partsfoundry/static_elf/issues/48). The earlier run of 2026-12-01, at `5eb09ec` before any tag, stands in `docs/stranger-test-run-2026-12-01.md`.
   - 5a, nife pinned at the tag: met. [nifeos/nife#5198](https://github.com/nifeos/nife/pull/5198), merged as `b0b5d2a6`, pins all ten manifests that name the crate at `69dbcc69cf8e5e465adc2a325d807cc97f431dd9`, version `0.1.0-pre.3`, with no `[patch]`. nifeos/measured_boot, which nife pins, names the same commit ([nifeos/measured_boot#3](https://github.com/nifeos/measured_boot/pull/3)).
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.3 --release-type minor`, on a fresh clone at `69dbcc6`, passes all 202 checks it runs. The tag and `main` named one commit that day, so the check had no change to compare.
   - 5c, no proposed break: met. Checked 2026-12-23 (UTC) as [the runbook](../../../notes/crate-move.md#the-soaks-five-end-conditions) gives it. No open issue that `gh search issues --owner nifeos --owner partsfoundry --state open static_elf` lists proposes a break. The crate's README `BUGS` says the API may still change before the first release, and proposes no change. The unbuilt milestones that name the crate are [200](../0200-address-kinds-are-types.md), [1129](../1129-crate-interfaces-best-in-class.md), [1300](../1300-every-crate-a-program-run-as-bytes-links-is-classified.md), [1320](../1320-the-kernel-thread-stack-has-a-few-hundred-bytes-spare.md) and [1325](../1325-every-kernel-test-falsification-record-replays.md). Milestone 200 (a virtual address and a physical address stop being the same type) counts the two segment addresses of this crate, and no step or decision of it changes this crate. The others propose no change to the interface; 1129's review of this crate, [1210](../1210-static-elf-release-review.md), reads BUILT with every finding Done.

## What the review holds

[partsfoundry/static_elf#41](https://github.com/partsfoundry/static_elf/pull/41) triages item 15's
mutation timeouts and answers the six behavior questions of the 2026-12-01 stranger run, so
[the milestone](../1088-elf-outside-review.md) reads BUILT and holds nothing. All four conditions are
met, and the ruling of 2026-12-24 06:56 UTC gave the go to publish `0.1.0` through the release
workflow ([partsfoundry/static_elf#37](https://github.com/partsfoundry/static_elf/issues/37#issuecomment-8024183656)).
Step 16 of [the crate move](../../../notes/crate-move.md#publication-and-consumption-by-version) has landed in [partsfoundry/static_elf#62](https://github.com/partsfoundry/static_elf/pull/62) and [nifeos/nife#5237](https://github.com/nifeos/nife/pull/5237); Published below records the first publish.

## Published

The crate is on crates.io at 0.1.0, published on 2026-12-24 (UTC) through the release workflow under the ruling of 2026-12-24 06:56 UTC recorded on [partsfoundry/static_elf#37](https://github.com/partsfoundry/static_elf/issues/37#issuecomment-8024183656). `github:partsfoundry:crate-maintainers` is its owner beside calef. nife consumes it by version: `static_elf = "0.1.0"` in `kernel/Cargo.toml` and its registry checksum in `Cargo.lock` ([nifeos/nife#5117](https://github.com/nifeos/nife/issues/5117)). crates.io requires trusted publishing for the crate, and the `crates-io` environment no longer holds the first-publish token. The next release that carries the static position-independent executable support is [partsfoundry/static_elf#67](https://github.com/partsfoundry/static_elf/issues/67).
