#!/usr/bin/env python3
"""helpers/roadmap_drift.py: the scheduled report of roadmap blocks that outran GitHub.

    python3 helpers/roadmap_drift.py              the report, as Markdown, on stdout
    python3 helpers/roadmap_drift.py --selftest   the classes against fixtures; script/lint runs it

`helpers/baseline_drift.py` sets the precedent: a scheduled report whose whole command is the
module, so there is no `script/` noun to mint and no second entry point to keep in step. The
workflow calls it by that path.

**Why this exists** (nifeos/record#660). `script/roadmap` checks the shape of a block and the
status vocabulary, and `script/review-status` checks the review files. Neither reads GitHub, so a
block that says `BUILT` and cites a pull request that never merged reads exactly like one that
merged last week, and an issue whose work landed stays open indefinitely. On one afternoon
`partsfoundry/universal_serial_bus_host#73` and #79 were open, describing pending work, while
pull requests #86 and #92 had already delivered it. No sweep noticed, and each was found by an
agent that happened to look.

This report lists four classes and edits nothing:

1. blocks whose status is `BUILT` and whose front matter carries no `delivered_by` entry;
2. delivery citations whose pull request is not merged, so the block claims work with no merge
   behind it, or names a pull request that has since been closed unmerged or that does not exist;
3. blocks built more than a fortnight ago and still naming no delivery;
4. open issues in the crate repositories that a merged pull request already references, which is
   the issue that stayed open after its work landed.

It reads GitHub only through `gh`, the way `script/roadmap`'s merged-branch check does, and it
never reads a crate repository's prose: no roadmap vocabulary crosses into a repository a stranger
reads. When GitHub cannot be reached the report says so on stderr, prints the counts it could
compute from the tree, and exits 0. It never fails a run: the tree's gates are `script/roadmap
--check`'s, and for a month this is a report.

**A crate repository** is a `partsfoundry/<repo>` a block names with a number, which is where the
crates live. A block also cites other people's repositories, `cli/cli` for a premise test and
`freebsd/freebsd-src` for prior art, and sweeping their trackers would report on somebody else's
project. A block that names only a bare `#N` names no repository, so no issue is looked up for it;
the same number in two crates would be two issues.

**A merged pull request references an issue** when GitHub records a cross-reference from it on the
issue, or names it as the closer. The issue's own body is not scanned: a pull request that closes
an issue creates the cross-reference, so the timeline is the accurate direction and it catches the
case that started this (#73 never named #86, and #86 named #73).

Name: provisional, minted 2026-12-15 (UTC) by lane/660-drift-report. `drift_report` names the
output and not the thing measured, which `helpers/baseline_drift.py` refused for its own module;
this one keeps it because the thing measured is the record's drift from GitHub, and the tree has
two kinds of drift already. A shared module under `helpers/`, which `script/names` puts out of its
own scope, so this paragraph is the record. No architect has named it.

BUGS

- **The fortnight is the only age rule, and it counts from today.** A block whose work landed
  after the block was written reads as overdue until somebody adds `delivered_by`, which is the
  point; it cannot tell a block nobody swept from a block whose delivery is not a pull request
  (a bench run, a decision). The report says so rather than inventing an exemption.
- **A repository the token cannot see is skipped, not retried without it.** The GraphQL API needs
  a token, and a workflow's `github.token` is scoped to this repository, so the crate half is
  empty in CI until a token with `issues: read` on those repositories is set as
  `DRIFT_REPORT_TOKEN`. The report names every repository it could not read, so the absence of
  findings is never read as health.
- **A delivery citation in prose is not read.** Only `delivered_by` is, which is the key #659
  minted. Blocks written before 2026-12-15 name their pull requests in sentences, and the sweep
  that backfills `delivered_by` is the one that brings them into this report.
- **An issue whose pull request merged before the issue was opened** still reports. The timeline
  cannot tell a stale issue from an issue that quotes an old pull request for context.
"""

import datetime
import json
import os
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roadmap_block                                                          # noqa: E402

# A numbered block under design/roadmap/. A proposal has no number and is not a milestone.
BLOCK_FILE = re.compile(r"(\d{4})-[a-z0-9-]+\.md")
# `<owner>/<repo>#<number>` in a block's prose. The lookbehind keeps a URL's `owner/repo` from
# being read as a citation: what follows the slash there is the next path segment, not a repository.
CITE = re.compile(r"(?<![\w./-])([A-Za-z0-9][A-Za-z0-9_.-]*)/"
                  r"([A-Za-z0-9][A-Za-z0-9_.-]*)#([1-9][0-9]*)")
# The organization the crates live in. A block also cites other people's repositories, `cli/cli`
# for a premise test and `freebsd/freebsd-src` for prior art, and those are not trackers this
# record can sweep. See the docstring's "crate repository".
CRATE_ORG = "partsfoundry"
# "More than a fortnight old" is strictly more than fourteen days before today.
FORTNIGHT = datetime.timedelta(days=14)


class Block:
    """One numbered roadmap block, read through `helpers/roadmap_block.py`."""

    __slots__ = ("file", "num", "status", "built", "delivered", "text")

    def __init__(self, file, num, status, built, delivered, text):
        self.file = file
        self.num = num
        self.status = status
        self.built = built
        self.delivered = delivered
        self.text = text


class RepoUnreadable(Exception):
    """GitHub answered, and this token cannot see the repository."""


# ---- the tree ---------------------------------------------------------------------------------
def read_blocks(root):
    """The numbered blocks, in file order. A file without frontmatter is skipped by name, because
    `script/roadmap --check` is what refuses it and this report is not a gate."""
    directory = os.path.join(root, "design", "roadmap")
    blocks, unread = [], []
    for name in sorted(os.listdir(directory)):
        match = BLOCK_FILE.fullmatch(name)
        path = os.path.join(directory, name)
        if not match or not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as f:
            text = f.read()
        lines = text.split("\n")
        fields, start, _problems = roadmap_block.frontmatter(lines)
        if fields is None:
            unread.append(name)
            continue
        blocks.append(Block(name, int(match.group(1)), fields.get("status", ""),
                            fields.get("built", "") or "",
                            roadmap_block.tokens(fields.get("delivered_by")),
                            "\n".join(lines[start:])))
    return blocks, unread


def crate_repositories(blocks):
    """The repositories whose issues class 4 reads: every `partsfoundry/<repo>` a block names with
    a number, in `delivered_by` or in prose, once each and sorted."""
    repos = set()
    for block in blocks:
        for entry in block.delivered:
            repos.add(entry.partition("#")[0])
        for match in CITE.finditer(block.text):
            repos.add(f"{match.group(1)}/{match.group(2)}")
    return sorted(r for r in repos if r.partition("/")[0] == CRATE_ORG)


# ---- the four classes, as pure functions ------------------------------------------------------
def unnamed(blocks):
    """Class 1: BUILT, and no `delivered_by` entry."""
    return [b for b in blocks if b.status == "BUILT" and not b.delivered]


def overdue(blocks, today):
    """Class 3: built more than a fortnight before `today` and still unnamed. A BUILT block with no
    `built` date is overdue too, since the sweep cannot order it and the date is required."""
    cutoff = (today - FORTNIGHT).isoformat()
    return [b for b in unnamed(blocks) if not b.built or b.built < cutoff]


def unresolved(blocks, states):
    """Class 2: (block, entry, state) for every well-formed citation whose pull request is not
    merged. `states` maps an entry to 'MERGED', 'OPEN', 'CLOSED' or None (no such pull request)."""
    out = []
    for block in blocks:
        for entry in block.delivered:
            if not roadmap_block.DELIVERED_ENTRY.fullmatch(entry):
                continue
            state = states.get(entry)
            if state != "MERGED":
                out.append((block, entry, state))
    return out


def merged_refs(issue):
    """The merged pull requests an open issue's timeline names, once each, by number."""
    seen = {}
    for ref in issue.get("refs", []):
        if ref.get("number") and ref.get("merged") and ref.get("state") == "MERGED":
            seen[ref["number"]] = ref
    return [seen[n] for n in sorted(seen)]


def referenced_by_merged(issue):
    """Class 4: the issue, when a merged pull request already references it, else None."""
    return issue if merged_refs(issue) else None


# ---- GitHub -----------------------------------------------------------------------------------
def _graphql(query, allow_errors=False):
    """The parsed answer to one GraphQL query, or RuntimeError after three attempts. With
    `allow_errors`, an answer that carries `errors` is returned so the caller can name a
    repository it cannot see; without it, errors are a failure as in `script/roadmap`."""
    reason = "gh not found"
    for attempt in range(3):
        if attempt:
            time.sleep((5, 15)[attempt - 1])
        try:
            run = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}"],
                                 capture_output=True, text=True)
        except FileNotFoundError:
            # No `gh` is not a slow network: retrying the same absent command for every repository
            # would spend the whole schedule asleep in the retry ladder.
            raise RuntimeError("gh not found")
        if run.returncode != 0:
            lines = [l for l in run.stderr.splitlines() if l.strip()]
            reason = lines[-1] if lines else f"gh exited {run.returncode}"
            if any(f"HTTP {code}" in reason for code in (401, 403, 404)):
                raise RuntimeError(reason)
            continue
        try:
            data = json.loads(run.stdout)
        except ValueError:
            reason = "gh printed output that is not JSON"
            continue
        if not isinstance(data, dict):
            reason = "gh printed JSON that is not an object"
            continue
        if "errors" in data and not allow_errors:
            reason = f"GitHub answered with errors: {data['errors']}"
            continue
        return data
    raise RuntimeError(reason)


def ask_states(entries):
    """{entry: 'MERGED', 'OPEN', 'CLOSED' or None} for the pull requests the entries name, one
    request however many repositories they span. A repository GitHub cannot find answers null, so
    its entries read as naming no pull request, which is the message a typo wants."""
    by_repo = {}
    for entry in entries:
        repo, _, number = entry.partition("#")
        by_repo.setdefault(repo, []).append((entry, number))
    fields = []
    for i, (repo, items) in enumerate(sorted(by_repo.items())):
        owner, _, name = repo.partition("/")
        wanted = " ".join(f"p{j}: pullRequest(number: {n}) {{ state merged }}"
                          for j, (_entry, n) in enumerate(items))
        fields.append(f"r{i}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) "
                      f"{{ {wanted} }}")
    data = _graphql("query { " + " ".join(fields) + " }")
    answers = {}
    for i, (repo, items) in enumerate(sorted(by_repo.items())):
        found = ((data.get("data") or {}).get(f"r{i}") or {})
        for j, (entry, _number) in enumerate(items):
            node = found.get(f"p{j}") or {}
            answers[entry] = node.get("state")
    return answers


ISSUES_QUERY = """query {
  repository(owner: %s, name: %s) {
    nameWithOwner
    issues(states: OPEN, first: 50) {
      totalCount
      nodes {
        number
        title
        url
        createdAt
        timelineItems(first: 50, itemTypes: [CROSS_REFERENCED_EVENT, CLOSED_EVENT]) {
          nodes {
            __typename
            ... on CrossReferencedEvent {
              source { __typename ... on PullRequest { number state merged } }
            }
            ... on ClosedEvent {
              closer { __typename ... on PullRequest { number state merged } }
            }
          }
        }
      }
    }
  }
}"""


def ask_issues(repo):
    """(nameWithOwner, totalCount, [issue]) for one repository's open issues, or RepoUnreadable.

    `issue` is {number, title, url, createdAt, refs: [{number, state, merged}]}. The repository's
    issues are read in one request, and its timeline nodes carry the pull requests, so a run costs
    one request per repository. `nameWithOwner` is GitHub's name, because a block may cite a
    repository under its old name and GraphQL follows the redirect."""
    owner, _, name = repo.partition("/")
    data = _graphql(ISSUES_QUERY % (json.dumps(owner), json.dumps(name)), allow_errors=True)
    found = (data.get("data") or {}).get("repository")
    if found is None:
        errors = data.get("errors") or [{"message": "GitHub returned no repository"}]
        raise RepoUnreadable(errors[0].get("message", "no reason given"))
    issues = (found.get("issues") or {})
    out = []
    for node in issues.get("nodes") or []:
        refs = []
        for item in (node.get("timelineItems") or {}).get("nodes") or []:
            source = item.get("source") or item.get("closer") or {}
            if source.get("number"):
                refs.append({"number": source["number"], "state": source.get("state"),
                             "merged": bool(source.get("merged"))})
        out.append({"number": node["number"], "title": node.get("title", ""),
                    "url": node.get("url", ""), "createdAt": node.get("createdAt", ""),
                    "refs": refs})
    return found.get("nameWithOwner", repo), issues.get("totalCount", len(out)), out


# ---- the report -------------------------------------------------------------------------------
def _built(block):
    return block.built or "(no built date)"


def render(blocks, skipped, states, issues_by_repo, unread, today, notes):
    """The report as Markdown lines. `states` is None when GitHub could not be asked, and
    `issues_by_repo` is None for the same reason."""
    lines = [f"# Roadmap drift, {today.isoformat()} UTC", "",
             "Report only: nothing here edits the roadmap or a repository.", ""]
    built = [b for b in blocks if b.status == "BUILT"]
    missing = sorted(unnamed(blocks), key=lambda b: (b.built or "", b.num))
    late = overdue(blocks, today)
    cutoff = (today - FORTNIGHT).isoformat()

    lines += [f"## BUILT with no delivery citation: {len(missing)}", ""]
    if missing:
        lines += ["`delivered_by` is the front matter key nifeos/record#659 minted; each block below",
                  "names no pull request that landed it.", ""]
        for block in missing:
            lines.append(f"- {block.num:>4} built {_built(block)}  `design/roadmap/{block.file}`")
        lines.append("")
    else:
        lines += ["None.", ""]

    lines += [f"## Built more than a fortnight ago with no delivery: {len(late)}", "",
              f"The cutoff is {cutoff}, strictly before it. "
              f"{len(missing) - len(late)} of the {len(missing)} unnamed blocks are younger, "
              f"oldest first above, and are not overdue yet.", ""]
    younger = [b for b in missing if b not in late]
    for block in younger:
        lines.append(f"- {block.num:>4} built {_built(block)}  `design/roadmap/{block.file}`")
    if younger:
        lines.append("")

    lines += ["## Delivery citations that do not resolve to a merged pull request: "
              + ("not read" if states is None else str(len(
                  unresolved(blocks, states)))), ""]
    if states is None:
        lines += ["GitHub could not be asked, so every `delivered_by` entry went unchecked.", ""]
    else:
        bad = unresolved(blocks, states)
        if not bad:
            lines += ["None.", ""]
        for block, entry, state in sorted(bad, key=lambda u: (u[0].num, u[1])):
            what = {None: "names no pull request GitHub can find"}.get(
                state, f"is {state.lower()} rather than merged")
            lines.append(f"- {block.num:>4} `design/roadmap/{block.file}`: `{entry}` {what}")
        if bad:
            lines.append("")

    flagged = []
    if issues_by_repo is not None:
        for repo, (_total, issues) in sorted(issues_by_repo.items()):
            for issue in issues:
                if referenced_by_merged(issue):
                    flagged.append((repo, issue))
    lines += ["## Open issues a merged pull request already references: "
              + ("not read" if issues_by_repo is None else str(len(flagged))), ""]
    if issues_by_repo is None:
        lines += ["GitHub could not be asked, so no crate issue was read.", ""]
    elif not flagged:
        lines += ["None.", ""]
    for repo, issue in flagged:
        refs = merged_refs(issue)
        named = ", ".join(f"#{r['number']}" for r in refs[:5])
        if len(refs) > 5:
            named += f" and {len(refs) - 5} more"
        opened = issue.get("createdAt", "")[:10]
        lines.append(f"- {repo}#{issue['number']} (opened {opened}): {issue.get('title', '')}, "
                     f"referenced by merged {named}")
    if flagged:
        lines.append("")
    if unread:
        lines += [f"{len(unread)} crate repositories could not be read, so their issues went "
                  f"unchecked: {', '.join(unread)}", ""]

    n_cites = sum(len(b.delivered) for b in blocks)
    read = len(issues_by_repo or {})
    open_issues = sum(total for total, _issues in (issues_by_repo or {}).values())
    summary = [f"drift-report: {len(blocks)} blocks, {len(built)} BUILT",
               f"{len(missing)} name no delivery citation, {len(late)} of them built before {cutoff}",
               f"{n_cites} citations" + (" not read" if states is None else
                                         f", {len(unresolved(blocks, states))} not merged"),
               f"{read} repositories read, {open_issues} open issues, {len(flagged)} naming a "
               f"merged pull request"]
    if unread:
        summary.append(f"{len(unread)} crate repositories could not be read")
    if skipped:
        summary.append(f"{len(skipped)} numbered files without frontmatter skipped: "
                       f"{', '.join(skipped)}")
    lines += ["---", ""] + ["  \n".join(summary), ""]
    for note in notes:
        lines.append(f"> {note}")
    return lines


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if argv:
        print(f"roadmap_drift: unknown argument {argv[0]!r} (no argument, or --selftest)",
              file=sys.stderr)
        return 2
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    today = datetime.datetime.now(datetime.timezone.utc).date()
    blocks, skipped = read_blocks(root)
    notes = []
    # An empty dict, not None: no entries is every citation resolved, not a check that could not
    # run, and the report must not call that "not read".
    states = {}
    unread = []

    entries = sorted({e for b in blocks for e in b.delivered
                      if roadmap_block.DELIVERED_ENTRY.fullmatch(e)})
    if entries:
        try:
            states = ask_states(entries)
        except RuntimeError as e:
            states = None
            notes.append(f"the delivery citations went unchecked: {e}")
            print(f"drift-report: GitHub unreachable for the delivery citations ({e}); "
                  f"reporting the tree's counts and continuing", file=sys.stderr)

    issues_by_repo = {}
    repos = crate_repositories(blocks)
    for repo in repos:
        try:
            name, total, issues = ask_issues(repo)
            # A block may cite a repository under its old name; GitHub follows the redirect and
            # answers with the same issues, so the canonical name keeps the report from listing
            # one tracker twice.
            issues_by_repo.setdefault(name, (total, issues))
        except (RepoUnreadable, RuntimeError) as e:
            unread.append(f"{repo} ({e})")
            print(f"drift-report: could not read {repo} ({e}); continuing", file=sys.stderr)
    if repos and not issues_by_repo:
        notes.append("no crate repository could be read, so class 4 is empty for want of an "
                     "answer and not because the trackers are clean")
        issues_by_repo = None

    print("\n".join(render(blocks, skipped, states, issues_by_repo, unread, today, notes)))
    return 0


# ---- selftest ---------------------------------------------------------------------------------
def _block(num, status, built="", delivered=(), text=""):
    return Block(f"{num:04d}-fixture.md", num, status, built, list(delivered), text)


def selftest():
    """One fixture per class, each written so that removing the class from the report changes the
    answer this prints. No files, no subprocesses and no network: script/lint runs it."""
    today = datetime.date(2026, 12, 15)
    failed = 0

    def check(name, got, want):
        nonlocal failed
        if got != want:
            print(f"drift-report --selftest: {name}: {got!r}, expected {want!r}",
                  file=sys.stderr)
            failed += 1

    blocks = [_block(1, "BUILT", "2026-11-01"),
              _block(2, "BUILT", "2026-12-10", ["a/b#1"]),
              _block(3, "PARTIAL", "2026-11-01"),
              _block(4, "BUILT", "2026-12-05")]
    check("unnamed keeps BUILT block 1 and 4",
          [b.num for b in unnamed(blocks)], [1, 4])
    check("overdue keeps only block 1", [b.num for b in overdue(blocks, today)], [1])
    check("exactly a fortnight is not overdue",
          [b.num for b in overdue([_block(9, "BUILT", "2026-12-01")], today)], [])
    check("a BUILT block with no date is overdue",
          [b.num for b in overdue([_block(9, "BUILT", "")], today)], [9])
    check("a PARTIAL block is never overdue",
          [b.num for b in overdue([_block(9, "PARTIAL", "2026-01-01")], today)], [])

    states = {"a/b#1": "MERGED", "a/b#2": "OPEN", "a/b#3": "CLOSED", "a/b#4": None}
    cited = [_block(5, "BUILT", "2026-12-01", ["a/b#1", "a/b#2", "a/b#3", "a/b#4"])]
    check("unresolved keeps open, closed and absent, never merged",
          [(e, s) for _b, e, s in unresolved(cited, states)],
          [("a/b#2", "OPEN"), ("a/b#3", "CLOSED"), ("a/b#4", None)])
    check("unresolved ignores an entry that is not a citation",
          unresolved([_block(6, "BUILT", "2026-12-01", ["not-a-citation"])], states), [])

    issue = _block(7, "BUILT", "2026-12-01")
    merged = {"number": 86, "state": "MERGED", "merged": True}
    opened = {"number": 87, "state": "OPEN", "merged": False}
    closed = {"number": 88, "state": "CLOSED", "merged": False}
    check("an issue a merged pull request references is flagged",
          bool(referenced_by_merged({"number": 73, "refs": [merged]})), True)
    check("an open pull request flags nothing",
          referenced_by_merged({"number": 73, "refs": [opened]}), None)
    check("a closed pull request flags nothing",
          referenced_by_merged({"number": 73, "refs": [closed]}), None)
    check("two references to one merged pull request read once",
          [r["number"] for r in merged_refs({"refs": [merged, merged]})], [86])
    check("the first three classes leave a block with a merged entry alone",
          [b.num for b in unnamed([_block(8, "BUILT", "2026-01-01", ["a/b#1"])])], [])

    check("crate repositories drop nifeos and dedupe",
          crate_repositories([_block(9, "BUILT", text=(
              "partsfoundry/x#1 and nifeos/nife#2 and partsfoundry/x#3"))]),
          ["partsfoundry/x"])
    check("a repository named only in delivered_by is read",
          crate_repositories([_block(9, "BUILT", delivered=["partsfoundry/y#4"])]),
          ["partsfoundry/y"])
    check("a URL is not read as a citation",
          crate_repositories([_block(9, "BUILT", text=(
              "[#1](https://github.com/partsfoundry/z/pull/1)"))]), [])

    if failed:
        return 1
    print("drift-report --selftest: 4 unnamed, 4 overdue, 2 unresolved, 5 merged-reference and "
          "3 crate-repository fixtures behave")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
