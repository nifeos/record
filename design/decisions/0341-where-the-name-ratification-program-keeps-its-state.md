---
status: PROPOSED
raised: 2026-12-17
---

# 341. Where the name-ratification program keeps its state

*(The section number is provisional until the merge queue lands it.)*

Raised 2026-12-17 (UTC) from the triage of partsfoundry/crate-workflows#344, which asks whether the
program's cross-crate state page stays in partsfoundry/crate-workflows or moves to nifeos/record.

## Background

Every public name in seven partsfoundry crates needs a recorded ruling before its next publish. The
release workflow refuses any public name whose `Name:` block is not `ratified`, and the rule for
that block lives in [design/naming/provenance.md](../naming/provenance.md). Each crate holds its
own round issue for the rulings. One page holds the state that spans all seven: the census count,
how many names carry a ruling, what blocks a lane, and the order of the lanes.

That page is partsfoundry/crate-workflows#344. Its opening post holds a dated table and later
status updates arrive as comments. Repository-owner triage on 2026-12-17 found that the page does
not carry `triaged`: it names no customer, acceptance or priority a lane could judge. The triage
kept it as the architect's state page, marked `needs-architect`, and left the question of its home
for the architect. The triage also found that every blocker the page lists has closed, and that the
live blockers are the unopened rounds and partsfoundry/crate-workflows#305's publish trigger. The
state table needs a refresh whichever home it keeps.

## The question

Does the name-ratification program keep its cross-crate state page in
partsfoundry/crate-workflows, or move it to nifeos/record?

## The options

### A. Move the page to nifeos/record

The page becomes a note under `notes/` in nifeos/record, with a provisional name minted by the lane
that moves it and a line on the notes index. It holds the counts, blockers and order. Updates
arrive as record pull requests, and the moving lane refreshes the state table and the blocker list
at the move. Each crate's round issue stays in its own repository, and `docs/ratified-names.md` in
partsfoundry/crate-workflows stays the home of the publish gate and the census reader.

Cost: one note, one index line, and a pull request for each later refresh instead of a comment. The
record keeps its history in version control, renders at nifeos.org with search, and holds the
neighboring crate state already.

### B. Keep the page in partsfoundry/crate-workflows

The issue stays where it is, beside the publish gate and the census helpers.
partsfoundry/crate-workflows gains no record page, and a status update is a comment.

Cost: cross-repo program state stays in the continuous integration template repository, whose own
ledger covers only itself. An issue's opening post and comments are not versioned with the record,
nifeos.org does not render them, and the state page reaches a reader only through GitHub. The owner
says it can gather the counts if the page stays.

### C. Keep a page in both places

Refused. [The documentation standard](../tenets/documentation-standard.md#one-home-for-each-rule-or-fact)
gives each fact one home, and a mirror is the copy that drifts after the next ruling.

## Recommendation

A. The record is the design record of the nifeos projects, and it already holds the state of the
crate estate. [notes/first-publish.md](../../notes/first-publish.md) holds each crate's
first-publish state and `script/first-publish` reads the live facts from the repositories.
[notes/crate-reviews.md](../../notes/crate-reviews.md) indexes the review packages.
`design/naming/provenance.md` and its appendices hold the naming rules this program applies.
Crate-workflows holds the gate that refuses an unratified name and the helper that takes the census,
which is the split the tree already uses: mechanics beside the gate, cross-repo state in the record.
The record also renders at nifeos.org and keeps the history in version control.

## Is the premise true

Checked 2026-12-17 against origin/main and the live issues. Yes. partsfoundry/crate-workflows#344
is open, carries `needs-architect`, and spans seven crates. Its state table carries the date
2026-12-16 and counts 761 ruled names of 3,258 in the census. Every blocker it names has closed
(partsfoundry/crate-workflows#334, partsfoundry/crate-workflows#337,
partsfoundry/crate-workflows#341 and partsfoundry/crate-workflows#300),
partsfoundry/crate-workflows#342 has merged, and partsfoundry/crate-workflows#305 is open. The
publish refusal and census reader live in partsfoundry/crate-workflows, and the record holds the
grammar and the crate state pages.

## What the tree does in the analogous case

[notes/first-publish.md](../../notes/first-publish.md) keeps each crate's judged state in the
record, beside a script that reads tags, pins and open pull requests live. Journey 5 indexes those
states. [notes/crate-reviews.md](../../notes/crate-reviews.md) indexes one review package per crate.
The record holds cross-repo rulings on partsfoundry crates: decision 0333 names the ethernet driver
crates, and decision 0329 sets one error convention for the library crates. No state page for the
crate estate lives in crate-workflows.

## The seven questions

1. What else did this weigh? B and C above. B keeps the low-friction comment update but leaves
   cross-repo state outside the record. C loses to the one-home rule.
2. What does the tree do? Record notes hold cross-repo state, and scripts there read live facts;
   crate-workflows holds the gate and its documentation.
3. Prior art: no outside system fixes where a project keeps program state. The close evidence is
   this tree's own split between the gate's home and the record's home.
4. Is the premise true: yes, checked against the live issue on 2026-12-17.
5. What does each option cost? A costs one note, one index line and one pull request per refresh.
   B costs no new file and keeps updates as comments. C costs two copies that can disagree.
6. How reversible, and who has acted on it? A two-way door. Moving the page or moving it back
   changes one note and retargets links; no crate code or wire format changes. Only the page's next
   refresh and the links to it follow the answer.
7. Would we choose A if both cost the same? Yes. The record already owns the rule and the
   neighboring crate state, and it is the page a reader reaches through nifeos.org.

## What waits on this

The crate round issues and the release gates do not wait. The next refresh of the state table waits
on the answer: under A a lane moves the page and refreshes it, and under B the crate-workflows
owner gathers the counts and updates the issue.
