# The first publish of a crate

*Name: provisional. The file name says what the page holds: the rule for a crate's first publish.*

The first publish of a crate depends on that crate's own readiness, not on every crate's (ruled
2026-11-29 UTC). A crate may ask the architect for the go to publish once four conditions hold.

1. Its own outside review milestone has closed.
2. Its names stand ratified.
3. It stays standalone, or its combine question has settled.
4. Its pre-release tag has soaked.

Each first publish still needs the architect's go. The architect places the first-publish token
(step 17 of [the runbook](crate-move.md#publication-and-consumption-by-version)).

Readiness decides. [The release order](../design/roadmap/0857-crates-released-on-their-own.md#the-release-order-ruled-2026-10-27-utc)
of milestone 857 (crates released on their own) only ranks crates that are ready at the same time
(ruled 2026-12-09 UTC, option A). A crate whose
four conditions hold asks for its go even when something holds a crate earlier in that order.

## How the conditions are read

The maintainer reads the conditions this way, provisionally.

- Names ratified means each public name carries a recorded ruling by calef, or the release name review
  cleared it.
- Combine question settled means milestone 1129 (the combine review: each crate's interface against the best in its space) has a verdict for that crate. The crate does not wait
  for the whole review.
- Soaked means the end conditions in
  [the runbook](crate-move.md#the-soaks-five-end-conditions) hold.
- A finding about the first-publish token is read as part of the publish step, step 17 of
  [the runbook](crate-move.md#publication-and-consumption-by-version), and not as an open finding of the outside review
  (provisional, 2026-11-30 UTC; a two-way door).
- A finding of the outside review whose change only the release pull request can make is read as
  part of step 16 of [the runbook](crate-move.md#publication-and-consumption-by-version), and not
  as an open finding. Those changes are removing `publish = false`, adding the `cargo add` line,
  and collapsing the pre-release changelog sections under the 0.1.0 heading. The crates.io and
  docs.rs badges belong to step 20, since `check` refuses them before the publish (provisional, 2026-11-30 UTC; a two-way door).
- A bench run that a crate's milestones name before its first release holds the publish, and not
  the tag. `designware_mobile_storage` waits on the board run of milestone 1050
  (`designware_mobile_storage`: the outside review's findings land before its first release).
  The run `e1000e_ethernet` waited on, the cabled run of milestone 1057 (`e1000e`: the outside
  review's findings land before its first release), has happened. `non_volatile_memory_express` waits on the board-run items of
  milestone 1058 (`non_volatile_memory_express`: the outside review's findings land before its
  first release). The run `universal_serial_bus_host` waited on, the xenon run of
  [milestone 1209 (the USB host crate runs on silicon)](../design/roadmap/1209-the-usb-host-crate-runs-on-silicon.md#the-publish-gate),
  has happened (provisional, 2026-12-01 UTC; a two-way door).

## Contract crates

No contract crate publishes on its own. The eleven contract crates fold into `nifeos/moho_abi`
and publish only inside it, under ruling 03b of
[milestone 1129's contract layout](../design/roadmap/1129-crate-interfaces-best-in-class/contract-layout.md#03b-where-the-contracts-live).
That ruling also sends `boot_ladder`, `grant_plan` and `file_system_fixture` back to nife, and
`address_space_layout` has already folded, as `moho_abi::layout` (1153 D8). So none of these has a
row below.

## Keeping each crate's state

Each publishable crate's outside review milestone links a first-publish appendix, and the appendix
is the one record of the crate's judged state. Its frontmatter holds that state:

```
---
crate: <the crate's name>
repository: partsfoundry/<repository>
review: met | open
names: met | open
combine: met | open
soak: met | open
next: <the next step, in one sentence>
hold_bench: <link to where a bench run is ruled a gate>
hold_ruling: <link to the ruling that holds the publish>
hold_dependency: <link to the crate this one waits for>
---
```

Every appendix carries the four condition keys and `next`; each `hold_` key is optional, and a
crate may carry more than one. A hold links to the place that rules it: a relative link within the record or an
https address. Contract crates have no appendix: the milestone that folds each one into `moho_abi`
records its end, under "The fold".

The body below the frontmatter lists the four conditions and, under the fourth, the soak's end
conditions 1 to 4, 5a, 5b and 5c. Each reads met or open, with the source that shows it: a file and
line, a pull request, a run or a tag.

A crate's tag, run or fix lands in the crate's repository. The lane or owner that does the work
opens a pull request in this repository that updates the appendix (frontmatter and body), journey
5's row and the crate's milestone. The issue in the crate's repository closes only when that pull
request has merged. Several crates may share one pull request.

A condition reads this way.

- Condition 1 holds when the outside review milestone reads BUILT.
- Condition 2 holds when every public name the crate has built stands ratified, and no open pull
  request brings a new one.
- Condition 3 holds when a ruling keeps the crate standalone. It also holds when the crate's release
  review under milestone 1129 reads BUILT or DONE and a ruling covers each of its one-way doors.
- Condition 4 holds when every end condition holds.

## Which crate can publish next

Run `script/first-publish`. It takes the roster from the steps of
[journey 5](../design/journeys/05-crates-released-on-their-own.md), the judged state from each
appendix's frontmatter, and the live facts from their sources: each repository's latest tag, the
commit nife's `main` pins, crates.io and the open pull requests. It prints one row per crate and,
after the table, the crates whose four conditions hold, that nothing holds and that are not yet
published: the ones that may ask for the publish go. A source it cannot reach reads `unknown`.
`script/first-publish --check` validates the frontmatter offline and refuses a tag, commit hash or
run id restated in this note, in the journey's steps or in `notes/crate-reviews.md`, since the
script reads those live.

End condition 1 holds for every crate in partsfoundry: no nife manifest names one by path, and
nife's `ci.yml` passes on `main`.

## From 0.x to 1.0.0

The rule in force from 2026-11-30 UTC covers to every partsfoundry library crate. A crate moves to
version 1.0.0 only when all five of these hold.

1. Real use without a break. The crate has been on crates.io for about six months, it has outside
   users, and nobody asked for a breaking change in that period.
2. The interface is complete. The crate has built or set aside the open additive items of its
   release review, it marks every public enum and struct that may grow `#[non_exhaustive]`, and its
   errors follow [decision 0329](../design/decisions/0329-one-error-convention-for-the-library-crates.md).
3. No unstable public dependency. No 0.x type appears in the public interface, unless it sits
   behind a feature whose name carries the dependency's version (`file_allocation_table`'s
   `embedded-io-07` is the model), so the crate can add a later version without a break.
4. A stated minimum supported Rust version policy. It says how far behind stable the crate
   supports, and that raising the minimum does not count as a breaking change.
5. The evidence holds across the period: the comparison tests against outside implementations
   where the crate has them, the weekly fuzzing, the Kani proofs, and the semver check against
   each 0.x release.

The reason is Cargo's semver. A 0.x minor release may break, while 1.0.0 promises no break without
a 2.0.0. The Rust API guidelines say the same about dependencies in C-STABLE: a stable crate's
public dependencies are stable. A crate that shows a 0.x type in its interface cannot keep the
promise, because the dependency may break first.

This section is about 1.0.0. The four conditions above stay the bar for the first publish, which is
a 0.x release.
