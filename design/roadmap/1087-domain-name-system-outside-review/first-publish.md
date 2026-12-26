---
crate: domain_name_stub_resolver
repository: partsfoundry/domain_name_stub_resolver
review: met
names: met
combine: met
soak: open
next: Nothing toward a publish
hold_ruling: ../../journeys/05-crates-released-on-their-own.md#why-nife-keeps-the-stub-resolver
---
# First publish

An appendix to [the milestone](../1087-domain-name-system-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1087-domain-name-system-outside-review.md) reads BUILT, and every item of the review stands DONE.
2. The names stand ratified: met. Every public name built on `main` stands ratified (ruled 2026-11-16 UTC, [1087](../1087-domain-name-system-outside-review.md) item 1; 2026-11-29 UTC, [1136](../1136-domain-name-system-release-review.md#one-way-doors) for the names [partsfoundry/domain_name_system#14](https://github.com/partsfoundry/domain_name_system/pull/14) built; and 2026-12-01 UTC, [1087's decision 5](../1087-domain-name-system-outside-review.md#decision-5-the-names-of-a-reply-of-any-record-type) for the eleven names [partsfoundry/domain_name_system#19](https://github.com/partsfoundry/domain_name_system/pull/19) built, merged at `deaf665`). The same ruling gives `ReplyError::NoRecord` the doc alias `NODATA`, which `main` carries since [partsfoundry/domain_name_system#21](https://github.com/partsfoundry/domain_name_system/pull/21), merged at `1462c69`. On 2026-12-03 UTC, [1136's door 6](../1136-domain-name-system-release-review.md#one-way-doors) ratified `RecordTypeError`, `RecordTypeError::Reserved` and `RecordTypeError::QuestionOrMetaType`, which [partsfoundry/domain_name_stub_resolver#28](https://github.com/partsfoundry/domain_name_stub_resolver/pull/28) built, merged at `cea54e8`.
3. The crate stays standalone, or its combine question has settled: met. [1136](../1136-domain-name-system-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT, and rulings of 2026-11-29 and 2026-12-02 (UTC) cover its six one-way doors.
4. The pre-release tag has soaked: open, on 4 and 5a. Judged against `v0.1.0-pre.4`, at `cea54e8a` ([release run 47143204646](https://github.com/partsfoundry/domain_name_stub_resolver/actions/runs/47143204646)). The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [47243467439](https://github.com/partsfoundry/domain_name_stub_resolver/actions/runs/47243467439), passed at `cea54e8a`, which is the tag and `main`.
   - 3, a green dry run: met. At `v0.1.0-pre.4`, release run [47143071907](https://github.com/partsfoundry/domain_name_stub_resolver/actions/runs/47143071907) at `cea54e8a` passed and made no tag. The earlier release run [46858207543](https://github.com/partsfoundry/domain_name_stub_resolver/actions/runs/46858207543) at `795a2f73` passed and made no tag.
   - 4, the stranger test dated: open. `docs/stranger-test.md` reads `Last run: 2026-11-20`, inside the 28 days its cadence rule allows, but `docs/` holds no appendix of that run, which the condition asks for. The run also came before the names and the scope that `v0.1.0-pre.4` holds.
   - 5a, nife pinned at the tag: open. Every manifest in nife that names the crate pins it by `rev` at `cea54e8a0595`, version `0.1.0-pre.4`, and no `[patch]` names it. Those pins are a `rev`, and [the condition](../../../notes/crate-move.md#the-soaks-five-end-conditions) asks for the release tag. The crate [may stay on its `rev`](https://github.com/nifeos/record/pull/901#issuecomment-8080928267) until nifeos/nife#5402 moves it.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.4` and `--release-type minor`, run at `cea54e8a`, the tag's commit, passes 202 checks, no semver update required.
   - 5c, no proposed break: met. The repository has no open issue or pull request, no open issue in either organization names the crate, and its `BUGS` proposes no break. The crate builds every door of [1136](../1136-domain-name-system-release-review.md), and items 11 to 14 of [its built-scope check](../1136-domain-name-system-release-review/built-scope-check.md#p2) are two-way doors. No unbuilt milestone proposes a break.

## The stranger run after the tag

A stranger run on `main` at `703d33e`, in a folder holding only one clone, passed every step. The steps were tests, documentation, bare-metal builds, seven of seven Kani harnesses, one falsification, the minimum Rust version and the fuzz target. It left seven findings against the README. [partsfoundry/domain_name_stub_resolver#32](https://github.com/partsfoundry/domain_name_stub_resolver/pull/32) fixed them (`95c0db2`). The run's appendix is not recorded: [#31](https://github.com/partsfoundry/domain_name_stub_resolver/pull/31) closed unmerged, because its findings no longer hold. A later stranger run can record a fresh one against `main`.

## The publish decision

`domain_name_stub_resolver` is not published (ruled 2026-12-04 UTC): nife keeps the crate, and [why nife keeps the stub resolver](../../journeys/05-crates-released-on-their-own.md#why-nife-keeps-the-stub-resolver) weighs the `domain` crate against it.
