---
crate: static_elf
repository: partsfoundry/static_elf
review: met
names: met
combine: met
soak: open
next: Cut the next pre-release tag and soak it (partsfoundry/static_elf#36)
---
# First publish

An appendix to [the milestone](../1088-elf-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1088-elf-outside-review.md) reads BUILT, and
   [partsfoundry/static_elf#41](https://github.com/partsfoundry/static_elf/pull/41) closes its last item and
   answers the stranger run's six behavior questions.
2. The names stand ratified: met. The public names of the move stand ratified (ruled 2026-11-21 UTC, [1088](../1088-elf-outside-review.md)). The names round of 2026-12-09 (UTC) ruled on the names [1210](../1210-static-elf-release-review.md)'s changes had added by then. A ruling of 2026-12-21 (UTC) names the P2-4 items as option B (`Note` with accessors `owner`, `kind` and `descriptor`, `Notes`, and `NoteSegment::notes`). A ruling of 2026-12-23 (UTC) on [partsfoundry/static_elf#35](https://github.com/partsfoundry/static_elf/issues/35#issuecomment-7972970526) keeps `Headers` and `Error::SegmentNotCongruent` and renames `Headers::segments` to `Headers::loadable_headers`, which returns `LoadableHeaders`. [partsfoundry/static_elf#49](https://github.com/partsfoundry/static_elf/pull/49) carries it, merged as `5aeabe8`. `Headers::file_size_bytes` follows [the units rule](../../../design/naming.md#units). Three parameter names stay provisional, listed in [the review package](../../../notes/crate-reviews/static-elf.md#names), and [a parameter name is no part of a signature's compatibility](../../../notes/crate-reviews.md). The crate had no open pull request on 2026-12-23 (UTC).
3. The crate stays standalone, or its combine question has settled: met. [1210](../1210-static-elf-release-review.md), its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space), reads BUILT. A ruling covers each of its one-way doors D1 to D6; D5 takes option A by the ruling of 2026-12-21 (UTC).
4. The pre-release tag has soaked: open, on 5a and 5b. Judged against `v0.1.0-pre.1`, at `ae5b40a`. The tag `v0.1.0-pre.2` also exists, at `8f9ee56`, and no one has judged the soak against it. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Weekly run [47907342734](https://github.com/partsfoundry/static_elf/actions/runs/47907342734) passed at `ae5b40a`, the tag's commit (2026-12-07 UTC).
   - 3, a green dry run: met. Release run [47871563266](https://github.com/partsfoundry/static_elf/actions/runs/47871563266) at `ae5b40a` passed, and run [47871732374](https://github.com/partsfoundry/static_elf/actions/runs/47871732374) made `v0.1.0-pre.1`.
   - 4, the stranger test dated: met. [partsfoundry/static_elf#3](https://github.com/partsfoundry/static_elf/pull/3) set `Last run: 2026-12-01` in `docs/stranger-test.md`. That run, at `5eb09ec`
     before any tag, passed. It found four documentation statements the code contradicts, among
     them that the parse refused a file naming an interpreter, and the same pull request corrects
     them to match the code. [partsfoundry/static_elf#41](https://github.com/partsfoundry/static_elf/pull/41)
     answers its appendix's six behavior questions.
   - 5a, nife pinned at the tag: open. nife pinned the tag's commit, `ae5b40a` ([nifeos/nife#4569](https://github.com/nifeos/nife/pull/4569)). On 2026-12-22 (UTC) it pins `f71cf34`, a commit of `main` that no tag names.
   - 5b, the semver check against the tag: open. It passed at `d11bd68` (2026-12-09 UTC). `cargo semver-checks` 0.51.0 with `--release-type minor`, on a fresh clone at `0b8fd0b` (2026-12-22 UTC), fails 4 of 202 checks against `v0.1.0-pre.1`, for the ruled renames. Against `v0.1.0-pre.2` all 202 pass.
   - 5c, no proposed break: met. Checked 2026-12-23 (UTC) as [the runbook](../../../notes/crate-move.md#the-soaks-five-end-conditions) gives it. No open issue that `gh search issues --owner nifeos --owner partsfoundry --state open static_elf` lists proposes a break; [partsfoundry/static_elf#36](https://github.com/partsfoundry/static_elf/issues/36) asks for a tag and nife's pin. The crate's README `BUGS` says the API may still change before the first release, and proposes no change. The unbuilt milestones that name the crate are [200](../0200-address-kinds-are-types.md), [1129](../1129-crate-interfaces-best-in-class.md), [1300](../1300-every-crate-a-program-run-as-bytes-links-is-classified.md), [1320](../1320-the-kernel-thread-stack-has-a-few-hundred-bytes-spare.md) and [1325](../1325-every-kernel-test-falsification-record-replays.md). Milestone 200 (a virtual address and a physical address stop being the same type) counts the two segment addresses of this crate, and no step or decision of it changes this crate. The others propose no change to the interface; 1129's review of this crate, [1210](../1210-static-elf-release-review.md), reads BUILT with every finding Done.

## What the review holds

[partsfoundry/static_elf#41](https://github.com/partsfoundry/static_elf/pull/41) triages item 15's
mutation timeouts and answers the stranger run's six behavior questions, so
[the milestone](../1088-elf-outside-review.md) reads BUILT and holds nothing. Condition 4 remains
open: what is left is the next pre-release tag and its soak
([partsfoundry/static_elf#36](https://github.com/partsfoundry/static_elf/issues/36)).
