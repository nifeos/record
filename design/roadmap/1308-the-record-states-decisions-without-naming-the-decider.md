---
status: NOT-STARTED
raised: 2026-12-08
promoted_from: the-record-states-decisions-without-naming-the-decider
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1308. The record states decisions without naming the decider

Lane `lane/remove-decider-names-from-crypto-docs` raised this on 2026-12-08 (UTC). It removed the decider's name and quotes from milestones 442 and 501 and `notes/cryptography-provider/pricing-the-glue-path.md`, then counted the remainder.

Name: provisional. The lane mints no name.

Reuse: none exists; searched `helpers/` and `script/lint` for a check that counts the name, and found none.

## The work

The record states each decision and its date, and never names or quotes the person who decided. The decider's name appears on 5,959 lines of 1,916 files outside `.git`, so editing each by hand exceeds one lane. The count spreads over:

- `design/decisions/`, 366 files.
- `design/roadmap/`, 779 files.
- `notes/`, 654 files.
- `design/tenets/`, `design/naming/` and the other `design/` documents, the rest.

Not every line breaks the rule. A dated audit report or a measurement record stays as it is, and so does the title and subject of `design/tenets/working-with-calef.md` and a file name that carries the name, until a ruling says otherwise. The work therefore starts with a sort, not a replacement:

1. Sort each line into one of three kinds: names or quotes a decider (rewrite as the decision and its date), a role description or file name (leave, or rename in a ruling), a dated report (leave).
2. Rewrite the first kind a directory at a time, one pull request each, keeping the meaning and changing nothing else.
3. Phrasings without the name ("the architect said", "ruled", "wants", a quoted ruling) need their own grep pass, because a search for the name misses them.

A ratchet that counts the name outside an allowlist, shrinking only, would stop the count growing back. Whether to add one is a question for the lane that does step 1.

## Index row

The record states each decision and its date without naming the decider, so the argument stands on its own.
