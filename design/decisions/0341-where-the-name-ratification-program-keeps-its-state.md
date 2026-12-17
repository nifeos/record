---
status: DECIDED
raised: 2026-12-17
decided: 2026-12-17
ratified_by: calef
---

# 341. Where the name-ratification program keeps its state

*(The section number is provisional until the merge queue lands it.)*

Raised 2026-12-17 (UTC) from the triage of partsfoundry/crate-workflows#344. Decided the same day:
the cross-crate state page leaves partsfoundry/crate-workflows.

## Background

Every public name in seven partsfoundry crates needs a recorded ruling before its next publish. The
release workflow refuses any public name whose `Name:` block is not `ratified`, and the rule for
that block lives in [design/naming/provenance.md](../naming/provenance.md). Each crate's names live
in `Name:` comments at its items, and that crate's rulings live on its names-round issue in its own
repository.

The page at partsfoundry/crate-workflows#344 held program tracking across the seven: census
counts, ruled counts, blockers and order. Repository-owner triage on 2026-12-17 found that the page
names no customer, acceptance or priority a lane could judge, and kept it as the architect's state
page with `needs-architect`. The record's first-publish appendices carry a `names: met | open` row
for each crate, and `script/first-publish` reads those rows.

## The rule in force

1. Each crate's names-round issue in its own repository carries the detailed state of that crate's
   round: census count, ruled count, groups remaining, crate-specific blockers and next step. The
   round's owner updates it as rulings land, and it closes with the round. No second state issue
   opens in the crate repository.

2. One thin tracking issue in nifeos/record carries only the program-level facts: the order of
   the seven rounds, shared blockers such as the pin sweep and the publish gate, and links to each
   crate's round issue. It holds no per-crate table and closes when the program ends.

3. partsfoundry/crate-workflows#344 closes. partsfoundry/crate-workflows keeps the publish gate and
   its documentation, `docs/ratified-names.md`, and holds no program state page.

4. The names stay in each crate's `Name:` comments, and the rulings stay on each crate's round
   issue. The record appendices keep their `names: met | open` rows, and no state page duplicates
   them.

## Why this shape

Each fact keeps one home and one owner. The detailed progress sits where the rulings arrive, so the
owner of a crate's round updates it without touching another repository. A thin cross-crate issue
carries the order and shared blockers because no single crate owns those facts. An issue has open
and closed states, so the tracking lives only as long as the program and does not become a stale
table in the durable record. The names themselves stay where the provenance rule puts them, in the
`Name:` comments of each crate.

## The alternatives, and why they lose

- Keeping the page in partsfoundry/crate-workflows leaves cross-repo state in the continuous
  integration template repository, whose own ledger covers only itself, and outside version control
  and nifeos.org.
- A note in nifeos/record puts mutable progress in the durable design record, where it goes stale
  and has no closing state.
- A central issue with a full table duplicates each crate's state and drifts from the round issues.

## Is the premise true

Checked 2026-12-17 against origin/main and the live issues. Yes. partsfoundry/crate-workflows#344
is open, carries `needs-architect`, and spans seven crates. Its state table carries the date
2026-12-16 and counts 761 ruled names of 3,258 in the census. Every blocker it names has closed
(partsfoundry/crate-workflows#334, partsfoundry/crate-workflows#337,
partsfoundry/crate-workflows#341 and partsfoundry/crate-workflows#300),
partsfoundry/crate-workflows#342 has merged, and partsfoundry/crate-workflows#305 is open. The
publish refusal and census reader live in partsfoundry/crate-workflows, and the record holds the
grammar, first-publish appendices and naming decisions.

## What the tree does in the analogous case

[notes/first-publish.md](../../notes/first-publish.md) keeps each crate's judged state in the
record, and `script/first-publish` reads live facts from the repositories. Journey 5 indexes those
states, and [notes/crate-reviews.md](../../notes/crate-reviews.md) indexes one review package per
crate. The record holds cross-repo rulings on partsfoundry crates: decision 0333 names the ethernet
driver crates, and decision 0329 sets one error convention for the library crates. Each crate's
names-round issue already sits in its own repository, such as
partsfoundry/universal_serial_bus_host#159.

## The seven questions

1. What else did this weigh? The three alternatives above. Keeping the page loses versioning and
   reach; a record note loses the closed lifecycle; a central table loses one home per fact.
2. What does the tree do? Per-crate state sits in each crate's round issue, readiness sits in the
   record appendices, and the record holds the cross-repo rulings and gate grammar.
3. Prior art: no outside system fixes where a project keeps program state. The close evidence is
   this tree's split between the gate's home, the crate round issues and the record.
4. Is the premise true: yes, checked against the live issue on 2026-12-17.
5. What does each option cost? Per-crate round issues cost edits where the rulings arrive; the thin
   index costs one issue and link updates; partsfoundry/crate-workflows#344 closes. A record note or
   a central table costs a duplicate that drifts.
6. How reversible, and who has acted on it? A two-way door. Moving the index or a state row changes
   no name, ruling or crate code. Only links and the next state update follow the answer.
7. Would we choose the same if both cost the same? Yes. Each fact sits where its owner updates it,
   and the durable record keeps only durable things.

## What waits on this

The rulings and release gates do not wait. A lane opens the thin tracking issue in nifeos/record
with the order and links, and closes partsfoundry/crate-workflows#344 after that issue exists. From
then on each crate's round issue carries that crate's state; any round without an issue opens one
in its crate repository.
