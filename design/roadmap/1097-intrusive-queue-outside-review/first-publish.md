---
crate: intrusive_queue
repository: partsfoundry/intrusive_queue
review: met
names: met
combine: met
soak: met
next: Nothing until the publish decision reopens
hold_ruling: first-publish.md#the-publish-decision
---
# First publish

An appendix to [the milestone](../1097-intrusive-queue-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1097-intrusive-queue-outside-review.md) reads BUILT.
2. The names stand ratified: met. Every public name of the crate stands ratified, as the *Names* section of [1141](../1141-intrusive-queue-release-review.md#names) records, and no open pull request brings a new one.
3. The crate stays standalone, or its combine question has settled: met. [1141](../1141-intrusive-queue-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT. D1 and D2 stand ruled (2026-11-29 UTC), and P2-6 reads Will not fix for 0.1.0 (the maintainer's provisional ruling of 2026-12-01 UTC, a two-way door).
4. The pre-release tag has soaked: met. Judged against `v0.1.0-pre.1`, at `6a844ebe`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [46783177035](https://github.com/partsfoundry/intrusive_queue/actions/runs/46783177035), passed at `6a844ebe`. The commits after the tag change only `.github/workflows/`, so the tag stays.
   - 3, a green dry run: met. Release run [46784823246](https://github.com/partsfoundry/intrusive_queue/actions/runs/46784823246) passed at `6a844ebe` and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-01`.
   - 5a, nife pinned at the tag: met. The nifeos/nife manifests pin `v0.1.0-pre.1` at `6a844ebe`. nife has since moved its pin to the merge of [partsfoundry/intrusive_queue#22](https://github.com/partsfoundry/intrusive_queue/pull/22), which no tag names, so 5a no longer holds until [partsfoundry/intrusive_queue#37](https://github.com/partsfoundry/intrusive_queue/issues/37) tags it.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.1 --release-type minor` on `main` at `c3f4abf` ran 202 checks: 202 passed, 58 skipped, no semver update required (2026-12-04 UTC).
   - 5c, no proposed break: met. The crate builds D1 and D2 of [1141](../1141-intrusive-queue-release-review.md) as ruled, and P2-6, set aside for 0.1.0, would be an addition.

## The publish decision

`intrusive_queue` does not publish (ruled 2026-12-09 UTC). It stays in partsfoundry at its
pre-release tags, and nife keeps its git pin. It is not best in class among intrusive lists:
`intrusive-collections`, `cordyceps` and `tailq` are stronger, and the measured demand for a
stand-alone intrusive list is 2 to 379 downloads per 90 days. The question reopens if a stranger
asks for the crate or measured demand appears. The four conditions above hold and do not bring the
publish go on their own.
