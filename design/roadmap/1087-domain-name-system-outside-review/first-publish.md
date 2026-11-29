# First publish

An appendix to [the milestone](../1087-domain-name-system-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: open. [The milestone](../1087-domain-name-system-outside-review.md) reads BUILT.
2. The names stand ratified: met. Every public name stands ratified (ruled 2026-11-16 UTC, [1087](../1087-domain-name-system-outside-review.md) item 1, and 2026-11-29 UTC, [1136](../1136-domain-name-system-release-review.md#one-way-doors) for the names [partsfoundry/domain_name_system#14](https://github.com/partsfoundry/domain_name_system/pull/14) built), and no open pull request brings a new one.
3. The crate stays standalone, or its combine question has settled: met. [1136](../1136-domain-name-system-release-review.md) reads BUILT, and a ruling of 2026-11-29 (UTC) covers each of its five one-way doors.
4. The pre-release tag has soaked: open. In partsfoundry/domain_name_system, the latest tag is `v0.1.0-pre.1`, at `c656cdd9`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: open. The latest run, [45240364872](https://github.com/partsfoundry/domain_name_system/actions/runs/45240364872), failed on settings drift.
   - 3, a green dry run: met. Release run [44779971219](https://github.com/partsfoundry/domain_name_system/actions/runs/44779971219) passed its gate and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-11-20`.
   - 5a, nife pinned at the tag: met. The nifeos/nife manifests pin `v0.1.0-pre.1` at the tag commit `c656cdd9`.
   - 5b, the semver check against the tag: open. `cargo semver-checks` 0.51.0 against `v0.1.0-pre.1` at `main` `f3050234` fails 1 major check, so the next tag needs a new version.
   - 5c, no proposed break: met. [partsfoundry/domain_name_system#14](https://github.com/partsfoundry/domain_name_system/pull/14) built doors 3 and 4 of [1136](../1136-domain-name-system-release-review.md), and no open pull request proposes a break.
