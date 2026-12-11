---
status: NOT-STARTED
raised: 2026-11-29
promoted_from: blocked-by-folds-into-held-on
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1282. `Blocked-by:` folds into the `Held on` line, so one line holds a pull request

Raised by lane/held-on-line while it built the `Held on` check (`notes/held-on-line.md`, from nifeos/record#132).

Name: provisional. The lane mints no name.

Reuse: the vendored `helpers/held-on.jq` and `helpers/held-on-check.sh` from partsfoundry/crate-workflows; no new parser.

## What is there now

Two body lines say that one pull request waits for another, and they behave differently:

- `Held on #N` fails the required hold check in every repository until #N merges. A closed-unmerged target still holds.
- `Blocked-by: #N` ([merge-queue.md](../../../notes/merge-queue.md)) has one reader, the nife merge drain. The drain keeps its `unarmed` cause off while #N is open, and releases on a merge or a close. It reads only the first such line, matches inside code spans, and no check fails on it.

A lane that writes the wrong one gets the wrong hold, and nothing says so.

## The work

1. The drain reads `Held on` lines through the vendored `helpers/held-on.jq` for its admission hold, and drops its own `Blocked-by:` parser.
2. The open pull requests that carry `Blocked-by:` move to `Held on`, and the notes that teach `Blocked-by:` point at held-on-line.md.
3. A lint or check refuses a new `Blocked-by:` line, so the old form cannot come back.

## The decision this needs

`Blocked-by:` releases on a close and `Held on` does not. Folding them means a closed target holds until a person deletes the line or names the replacement. That is the `Held on` rule the architect approved, but it changes what `Blocked-by:` users get, so an architect confirms it.

## Index row

`Blocked-by:` and `Held on` both say a pull request waits for another, with different release rules and different readers; fold `Blocked-by:` into `Held on` so one line and one parser hold a pull request.
