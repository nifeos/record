---
crate: intrusive_queue
repository: partsfoundry/intrusive_queue
review: met
names: open
combine: met
soak: open
next: Nothing until the publish decision reopens, then ask the architect to ratify the names that condition 2 lists
hold_ruling: first-publish.md#the-publish-decision
---
# First publish

An appendix to [the milestone](../1097-intrusive-queue-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1097-intrusive-queue-outside-review.md) reads BUILT.
2. The names stand ratified: open. [The review package](../../../notes/crate-reviews/intrusive-queue.md#names) lists the ratified ones. The record holds no ruling for `Queue::new`, `Queue::remove`, `Queue::extract_if`, `Queue::iter`, `Iter` and `Queue::remove_unchecked`, which the tag `v0.1.0-pre.2` adds ([partsfoundry/intrusive_queue#22](https://github.com/partsfoundry/intrusive_queue/pull/22)). The architect's names round waits until the crate asks for the publish go.
3. The crate stays standalone, or its combine question has settled: met. [1141](../1141-intrusive-queue-release-review.md), its release review under milestone 1129 (the combine review: each crate's interface against the best in its space), reads BUILT. D1 and D2 stand ruled (2026-11-29 UTC), and P2-6 reads Will not fix for 0.1.0 (the maintainer's provisional ruling of 2026-12-01 UTC, a two-way door).
4. The pre-release tag has soaked: open, on 5a. Judged against `v0.1.0-pre.2`, at `d6724834`, made by the tag-only release run [51696820801](https://github.com/partsfoundry/intrusive_queue/actions/runs/51696820801). The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Run [51696335312](https://github.com/partsfoundry/intrusive_queue/actions/runs/51696335312), the latest weekly run, passed at `d6724834`.
   - 3, a green dry run: met. Release run [51696330818](https://github.com/partsfoundry/intrusive_queue/actions/runs/51696330818) for `0.1.0-pre.2` passed its gate and rehearsal at `d6724834` and made no tag. The full mutation run that its gate dispatched, [51696369341](https://github.com/partsfoundry/intrusive_queue/actions/runs/51696369341), passed at the same commit.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-01`.
   - 5a, nife pinned at the tag: open. The one manifest in nife that names the crate, `kernel/Cargo.toml`, pins it by `rev` at `d6724834611b`, version `0.1.0-pre.2`, and no `[patch]` names it. That pin is a `rev`, and [the condition](../../../notes/crate-move.md#the-soaks-five-end-conditions) asks for the release tag. The crate [may stay on its `rev`](https://github.com/nifeos/record/pull/901#issuecomment-8080928267) until nifeos/nife#5402 moves it.
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.2 --release-type minor` (cargo-semver-checks 0.51.0) at `main` `d6724834` passes 202 checks and fails none, with 58 skipped. `main` is the tagged commit. The same check against `v0.1.0-pre.1` also passes 202 and fails none.
   - 5c, no proposed break: met. The crate builds D1 and D2 of [1141](../1141-intrusive-queue-release-review.md) as ruled, and P2-6, set aside for 0.1.0, asked for removal in constant time. The tag adds that as `Queue::remove_unchecked`, which breaks nothing. The separate doubly linked type that P2-6 sets aside would be an addition too.

## The publish decision

`intrusive_queue` does not publish (ruled 2026-12-09 UTC). It stays in partsfoundry at its
pre-release tags, and nife keeps its git pin. It is not best in class among intrusive lists:
`intrusive-collections`, `cordyceps` and `tailq` are stronger, and the measured demand for a
stand-alone intrusive list is 2 to 379 downloads per 90 days. The question reopens if a stranger
asks for the crate or measured demand appears. The four conditions above do not bring the
publish go on their own.
