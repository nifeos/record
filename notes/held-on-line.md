# The `Held on` line: a pull request that waits for another cannot merge first

Name: provisional, minted 2026-11-29 (UTC) by lane/held-on-line: this note and `helpers/held-on.jq`.

Ruled 2026-11-29 (UTC): a pull request whose body carries a `Held on` line cannot merge until every
pull request the line names has merged. Each repository's required hold check enforces it, the same
check that reads the hold labels, and basalt has one too.

## The form

```text
Held on #1234
Held on nifeos/basalt#56, which carries the pin this one reads.
```

A line of the body holds when it starts with `Held on`, after any run of spaces, tabs, `>`, `*` and
`-`. One or more spaces or tabs follow, then a target: `#N` for this repository or
`<owner>/<repo>#N` for another. Case does not matter. The target ends at the first character that is not a letter, a
digit or an underscore, and the rest of the line is prose that nothing reads. A line names one
target; a body may carry any number of lines, anywhere, and each one holds. Every program applies
this regular expression to each line, case-insensitively:

```text
^[ \t>*-]*Held on[ \t]+(?:([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+))?#([0-9]+)(?![0-9A-Za-z_])
```

Two near misses hold nothing, on purpose. `Held on` in the middle of a line is a sentence, and so is
`Held on the architect: ...`, where no reference follows. A wait on a person uses a label instead.

## What releases it

Only a merge. For each target the check reports one of these, and passes only when all are merged:

| target | result |
|---|---|
| merged | released |
| open | held |
| closed without merging | held; delete the line or point it at the replacement |
| an issue | held; an issue never merges, so name the pull request |
| unreadable (no such number, a repository the check cannot read, an API error) | held |

A failure names every target that still holds, with its state. Deleting the line releases the hold,
so a pull request that no longer waits drops it rather than waiting on a closed one.

## One parser

The parser is `helpers/held-on.jq` in partsfoundry/crate-workflows, and every reader runs that file:

- The reusable `hold.yml` there checks out crate-workflows at the commit its caller pins
  (`job.workflow_sha`) and runs `helpers/held-on-check.sh`, which reads the file.
- nife vendors the file with `held-on-check.sh` and the rerun helpers (`vendor/crate-workflows.pin`,
  which `script/vendor-verify` checks byte for byte). Its `architect hold` check and `helpers/arm.sh` both run the vendored copy, so arm.sh
  refuses a pull request with an unmerged target in any repository, and the check fails it.
- The record's `architect hold` check runs the file from crate-workflows at a full commit.
- `helpers/idle_pull_requests.py` in nife keeps its Python form of the expression, and its selftest
  runs the jq file over the same fixtures and fails when the two disagree.

A change to the form lands in crate-workflows first and reaches each reader with its pin.

## When the check runs

The hold check runs on every push, label change and body edit, and in the merge queue where the
repository has one (nife, the record). Every repository also runs it every 15 minutes: a scheduled
job reruns the failed hold run of each open pull request whose targets have all merged. Nothing else
reruns the check when a target merges, and a queue cannot take a pull request whose hold check is
red, so without the schedule an armed pull request would wait behind its own old failure.

`Blocked-by: #N` ([merge-queue.md](merge-queue.md)) is a separate line that the nife merge drain
reads for its own admission hold. No hold check reads it.
