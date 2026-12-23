#!/usr/bin/env python3
"""helpers/first_publish.py: where each crate of journey 5 stands on its way to crates.io.

    script/first-publish              one row per crate: the four conditions, the holds and the next
                                      step from the record, the tags, pins and pull requests live
    script/first-publish --offline    the same, reading nothing over the network
    script/first-publish --check      hold the record to the schema below, offline (script/lint runs it)
    script/first-publish --selftest   run the parsers and the checks over fixtures, no tree

# Why the state is split in two

A crate's state was written by hand in four places: its first-publish appendix, the table of
notes/first-publish.md, the steps table of journey 5 and the package table of notes/crate-reviews.md.
Each copied tags, commits, nife's pins, run ids and pull request states, and the copies disagreed
within days. So the state is split by kind, and each kind has one home.

- **Judgment** lives once, in the frontmatter of the crate's first-publish appendix: whether each of
  the four conditions of notes/first-publish.md is met, what holds the publish and where that hold
  is ruled, and the next step. A person writes it, and the prose below the frontmatter gives the
  sources.
- **Live facts** are never written down: the newest tag and its commit, the commit `main` holds, the
  commit nife pins, the version on crates.io, the open pull requests and whether a repository is
  archived. This reads them on every run, from GitHub, crates.io and the `origin/main` of a nife
  checkout, because a hand-written fact nobody re-derives drifts the moment reality moves under it.
  When it cannot reach one it prints `unknown` and goes on.

The roster is journey 5's steps table: one row per crate, in the order the journey keeps, each row
linking either the crate's first-publish appendix or, for a contract crate, the milestone that folds
it into `moho_abi`. A row that links nothing is a step that is not a crate (step 1 builds the
shared template) and is skipped. A contract crate has no frontmatter of its own. Its end is the fold, and every
fact about that end is live (does nife still pin the crate, is its repository archived), so the
fold milestone's status and prose are its whole record.

# The schema

An appendix's frontmatter is the record's usual form: `---`, flat `key: value` lines, `---`. A value
may not contain ": " or " #".

    crate        the package name, as nife's Cargo.lock spells it
    repository   owner/name on GitHub
    review       met or open: condition 1, the outside review milestone has closed
    names        met or open: condition 2, the names stand ratified
    combine      met or open: condition 3, standalone or the combine question settled
    soak         met or open: condition 4, the pre-release tag has soaked
    next         the next step, one sentence
    hold_bench       a bench run holds the publish; the value links where it is ruled
    hold_ruling      a ruling not to publish; the value links the ruling
    hold_dependency  the publish waits on another crate's release; the value links where it is said

The four conditions and the hold keys are what notes/first-publish.md reads; a crate whose four
conditions are met and that carries no hold asks the architect for its go (readiness decides, and
the release order of milestone 857 (crates released on their own) only ranks crates that are ready at the same time; ruled
2026-12-09 UTC). The keys are this file's only copy in code; notes/first-publish.md describes them
for a reader.

# The scatter check

`--check` also refuses a tag (`v0.1.0-pre.2`), a commit hash or a run id restated in journey 5's
steps table, in notes/first-publish.md or in notes/crate-reviews.md, so the copies this replaced
cannot come back. An appendix may cite them: there they are the source of a judgment, not a state.

Name: provisional, minted 2026-12-09 (UTC) by lane/crate-release-state. A noun, as
design/naming/programs-scripts-and-directories.md asks of a standing tool: it is named for the
record it reads, the first-publish appendices.
"""

import argparse
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request

JOURNEY = "design/journeys/05-crates-released-on-their-own.md"
NOTE = "notes/first-publish.md"
CRATE_REVIEWS = "notes/crate-reviews.md"
ROADMAP = "design/roadmap"

CONDITIONS = ("review", "names", "combine", "soak")
HOLDS = ("hold_bench", "hold_ruling", "hold_dependency")
REQUIRED = ("crate", "repository") + CONDITIONS + ("next",)
KEYS = REQUIRED + HOLDS
VERDICTS = ("met", "open")
FIELD = re.compile(r"([a-z_]+): *(\S.*)")
REPOSITORY = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
PACKAGE = re.compile(r"[a-z0-9_]+")

# A journey row: step, milestone, an empty decision cell, and the need cell. The need cell names the
# crate first, in backticks, and links its record: the appendix, or the fold milestone's block.
STEP_ROW = re.compile(r"^\| *(\d+) *\| *(\d+) *\| *(\d*) *\| *(.+?) *\|$")
LINK = re.compile(r"\]\(([^)\s]+)\)")
CRATE = re.compile(r"`([a-z0-9_]+)`")

# What the scatter check refuses. A tag is `v` and three numbers. A commit is seven to forty hex
# digits with at least one digit and one letter, so a word such as `facade` or a year is not one.
# A run id is a link to a run or a bare number of nine digits or more.
SCATTER = (
    ("a tag", re.compile(r"(?<![\w.])v\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+)?\b")),
    ("a commit hash", re.compile(r"(?<![\w/#-])(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b")),
    ("a run id", re.compile(r"actions/runs/\d+|(?<![\w.-])\d{9,}\b")),
)


def frontmatter(text):
    """(fields, problems) for an appendix; fields is None when it has no frontmatter."""
    lines = text.split("\n")
    if not lines or lines[0] != "---":
        return None, []
    try:
        end = lines.index("---", 1)
    except ValueError:
        return {}, ["the frontmatter is never closed by a second '---'"]
    fields, out = {}, []
    for n, line in enumerate(lines[1:end], start=2):
        m = FIELD.fullmatch(line)
        if not m:
            out.append(f"line {n}: {line[:40]!r} is not '<key>: <value>'")
            continue
        key, value = m.group(1), m.group(2).strip()
        if key not in KEYS:
            out.append(f"line {n}: {key!r} is not one of the keys {', '.join(KEYS)}")
        elif key in fields:
            out.append(f"line {n}: {key!r} twice. One fact, one key")
        elif ": " in value or " #" in value:
            out.append(f"line {n}: {key}'s value carries ': ' or ' #', which YAML would read as "
                       f"something other than a string")
        fields.setdefault(key, value)
    return fields, out


def check_fields(fields, here, root):
    """Problems with one appendix's fields; `here` is its directory, for resolving hold links."""
    out = []
    for key in REQUIRED:
        if key not in fields:
            out.append(f"no {key!r} key")
    for key in CONDITIONS:
        if key in fields and fields[key] not in VERDICTS:
            out.append(f"{key} is {fields[key]!r}, not met or open")
    if "repository" in fields and not REPOSITORY.fullmatch(fields["repository"]):
        out.append(f"repository {fields['repository']!r} is not owner/name")
    if "crate" in fields and not PACKAGE.fullmatch(fields["crate"]):
        out.append(f"crate {fields['crate']!r} is not a package name")
    for key in HOLDS:
        if key not in fields:
            continue
        target = fields[key]
        if target.startswith("https://"):
            continue
        path = os.path.normpath(os.path.join(here, target.split("#", 1)[0]))
        if root is not None and not os.path.isfile(path):
            out.append(f"{key} links {target!r}, which is not a file in the record")
    return out


def scatter(text, what):
    """One line per tag, commit hash or run id in `text`, a restated live fact."""
    out = []
    for n, line in enumerate(text.split("\n"), start=1):
        for name, pattern in SCATTER:
            for m in pattern.finditer(line):
                out.append(f"{what}:{n}: {m.group(0)!r} is {name}, a live fact. "
                           f"script/first-publish reads it; the record does not restate it")
    return out


def journey_rows(text):
    """[(line, step, milestone, crate, link)] for every step row of journey 5."""
    out = []
    for n, line in enumerate(text.split("\n"), start=1):
        m = STEP_ROW.match(line)
        if not m:
            continue
        need = m.group(4)
        crate = CRATE.search(need)
        link = LINK.search(need)
        out.append((n, int(m.group(1)), int(m.group(2)), crate.group(1) if crate else None,
                    link.group(1) if link else None))
    return out


def table_text(text):
    """The lines of journey 5's steps table, and blanks for every other line, so numbers hold."""
    return "\n".join(line if STEP_ROW.match(line) else "" for line in text.split("\n"))


def block_status(path):
    text = open(path, encoding="utf-8").read()
    m = re.search(r"^status: *(\S+)", text, re.M)
    return m.group(1) if m else "?"


def roster(root):
    """(entries, problems). Each entry is a dict: kind 'appendix' or 'contract', and its record."""
    jpath = os.path.join(root, JOURNEY)
    jdir = os.path.dirname(jpath)
    out, problems = [], []
    for n, step, milestone, crate, link in journey_rows(open(jpath, encoding="utf-8").read()):
        where = f"{JOURNEY}:{n}"
        if link is None:
            continue                   # a step that is not a crate, such as step 1, the template
        if crate is None:
            problems.append(f"{where}: step {step} links a record and names no crate in backticks")
            continue
        path = os.path.normpath(os.path.join(jdir, link.split("#", 1)[0]))
        if not os.path.isfile(path):
            problems.append(f"{where}: step {step} links {link!r}, which is not a file")
            continue
        entry = {"step": step, "milestone": milestone, "crate": crate, "path": path}
        if os.path.basename(path).endswith("first-publish.md"):
            fields, fm_problems = frontmatter(open(path, encoding="utf-8").read())
            rel = os.path.relpath(path, root)
            if fields is None:
                problems.append(f"{rel}: no frontmatter; step {step} of journey 5 links it")
                continue
            problems += [f"{rel}: {p}" for p in fm_problems]
            problems += [f"{rel}: {p}" for p in check_fields(fields, os.path.dirname(path), root)]
            if fields.get("crate") not in (None, crate):
                problems.append(f"{where}: step {step} names `{crate}`, and the appendix it links "
                                f"says crate {fields.get('crate')}")
            entry.update(kind="appendix", fields=fields)
        elif os.path.dirname(path) == os.path.join(root, ROADMAP):
            entry.update(kind="contract", status=block_status(path))
        else:
            problems.append(f"{where}: step {step} links {link!r}, neither a first-publish "
                            f"appendix nor a milestone block")
            continue
        out.append(entry)
    linked = {e["path"] for e in out}
    for dirpath, _dirs, files in os.walk(os.path.join(root, ROADMAP)):
        for f in files:
            if not f.endswith("first-publish.md"):
                continue
            p = os.path.join(dirpath, f)
            if p in linked:
                continue
            fields, _ = frontmatter(open(p, encoding="utf-8").read())
            if fields is not None:
                problems.append(f"{os.path.relpath(p, root)}: has frontmatter and no step of "
                                f"journey 5 links it")
    return out, problems


def check(root):
    entries, problems = roster(root)
    jtext = open(os.path.join(root, JOURNEY), encoding="utf-8").read()
    problems += scatter(table_text(jtext), JOURNEY)
    problems += scatter(open(os.path.join(root, NOTE), encoding="utf-8").read(), NOTE)
    problems += scatter(open(os.path.join(root, CRATE_REVIEWS), encoding="utf-8").read(),
                        CRATE_REVIEWS)
    for p in problems:
        print(f"first-publish: {p}", file=sys.stderr)
    if problems:
        return 1
    appendices = sum(1 for e in entries if e["kind"] == "appendix")
    print(f"first-publish: {appendices} appendices and {len(entries) - appendices} contract crates "
          f"in journey 5, every frontmatter in the schema, no live fact restated")
    return 0


# ---- live facts ---------------------------------------------------------------------------------

def run(argv, cwd=None, timeout=60):
    try:
        r = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None


def gh():
    local = os.path.expanduser("~/.local/bin/gh")
    return local if os.access(local, os.X_OK) else "gh"


PRE = re.compile(r"v(\d+)\.(\d+)\.(\d+)(?:-pre\.(\d+))?$")


def version_key(tag):
    m = PRE.match(tag)
    if not m:
        return None
    major, minor, patch, pre = m.groups()
    # A release sorts after every pre-release of the same version.
    return (int(major), int(minor), int(patch), int(pre) if pre else 1 << 30)


def remote_refs(repository):
    """({tag: commit}, main commit), or (None, None) when GitHub is out of reach."""
    out = run(["git", "ls-remote", "--tags", "--heads",
               f"https://github.com/{repository}", "refs/heads/main", "refs/tags/*"])
    if out is None:
        return None, None
    tags, main = {}, None
    for line in out.splitlines():
        sha, ref = line.split("\t")
        if ref == "refs/heads/main":
            main = sha
        elif ref.startswith("refs/tags/"):
            name = ref[len("refs/tags/"):]
            if name.endswith("^{}"):
                tags[name[:-3]] = sha          # the peeled commit of an annotated tag wins
            else:
                tags.setdefault(name, sha)
    return tags, main


def open_pulls(repository):
    out = run([gh(), "pr", "list", "-R", repository, "--state", "open", "--json",
               "number,isDraft"])
    if out is None:
        return None
    return [f"#{p['number']}{' draft' if p['isDraft'] else ''}" for p in json.loads(out)]


def archived(repository):
    out = run([gh(), "api", f"repos/{repository}", "--jq", ".archived"])
    return None if out is None else out.strip() == "true"


def crates_io(crate, repository):
    """The newest version on crates.io whose repository is ours, 'none', or None when unreachable."""
    req = urllib.request.Request(f"https://crates.io/api/v1/crates/{crate}",
                                 headers={"User-Agent": "record-first-publish-report"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.load(r)
    except urllib.error.HTTPError as e:
        return "none" if e.code == 404 else None
    except (OSError, ValueError):
        return None
    if repository.lower() not in (data["crate"].get("repository") or "").lower():
        return "none"
    return data["crate"].get("max_version") or "none"


LOCK_PACKAGE = re.compile(r'\[\[package\]\]\nname = "([^"]+)"\nversion = "([^"]+)"\nsource = "([^"]+)"')


def nife_pins(nife):
    """{package: set of 'git <repository> <commit>' or 'crates.io <version>'}, from every
    Cargo.lock on nife's origin/main, or None when there is no checkout to read."""
    if not nife or not os.path.isdir(nife):
        return None
    files = run(["git", "ls-tree", "-r", "--name-only", "origin/main"], cwd=nife)
    if files is None:
        return None
    pins = {}
    for f in files.splitlines():
        if not f.endswith("Cargo.lock"):
            continue
        text = run(["git", "show", f"origin/main:{f}"], cwd=nife) or ""
        for name, version, source in LOCK_PACKAGE.findall(text):
            if source.startswith("registry+"):
                pins.setdefault(name, set()).add(("crates.io", version))
            elif source.startswith("git+"):
                m = re.match(r"git\+https://github\.com/([^?#]+?)(?:\.git)?(?:\?[^#]*)?#([0-9a-f]+)",
                             source)
                if m:
                    pins.setdefault(name, set()).add(("git", m.group(1), m.group(2)))
    return pins


def describe_pins(pins, tags):
    if pins is None:
        return "unknown"
    if not pins:
        return "none"
    out = []
    for p in sorted(pins):
        if p[0] == "crates.io":
            out.append(f"crates.io {p[1]}")
        else:
            named = sorted((t for t, c in (tags or {}).items() if c == p[2]),
                           key=lambda t: version_key(t) or (0,))
            out.append(f"{p[2][:7]} ({named[-1] if named else 'untagged' if tags is not None else '?'})")
    return ", ".join(out)


def latest_tag(tags):
    if tags is None:
        return "unknown", None
    ranked = sorted((t for t in tags if version_key(t)), key=version_key)
    if not ranked:
        return "none", None
    return ranked[-1], tags[ranked[-1]]


def report(root, nife, offline):
    entries, problems = roster(root)
    for p in problems:
        print(f"first-publish: {p}", file=sys.stderr)
    pins = nife_pins(nife)
    heading = (f"nife's pins read from {nife} at origin/main "
               f"{(run(['git', 'rev-parse', '--short', 'origin/main'], cwd=nife) or '?').strip()}"
               if pins is not None else "nife's pins unknown: no nife checkout (--nife or NIFE)")
    print(heading + (", offline: every GitHub and crates.io fact reads unknown" if offline else ""))
    print()
    print("| step | crate | 1 review | 2 names | 3 combine | 4 soak | holds | latest tag | main | "
          "nife pins | crates.io | open pull requests | next |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    ready = []
    for e in entries:
        crate = e["crate"]
        if e["kind"] == "appendix":
            f = e["fields"]
            repository = f["repository"]
            tags, main = (None, None) if offline else remote_refs(repository)
            tag, tag_commit = latest_tag(tags)
            published = "unknown" if offline else (crates_io(crate, repository) or "unknown")
            pulls = None if offline else open_pulls(repository)
            holds = ", ".join(k[len("hold_"):] for k in HOLDS if k in f) or "none"
            print(f"| {e['step']} | `{crate}` | " + " | ".join(f[c] for c in CONDITIONS)
                  + f" | {holds} | {tag}{f' ({tag_commit[:7]})' if tag_commit else ''} | "
                  f"{main[:7] if main else 'unknown'} | "
                  f"{describe_pins(None if pins is None else pins.get(crate, set()), tags)} | "
                  f"{published} | {', '.join(pulls) if pulls else 'none' if pulls == [] else 'unknown'} | "
                  f"{f['next']} |")
            if all(f[c] == "met" for c in CONDITIONS) and holds == "none" and published == "none":
                ready.append(crate)
        else:
            repository = f"partsfoundry/{crate}"
            gone = None if offline else archived(repository)
            pinned = None if pins is None else pins.get(crate, set())
            state = ("folded" if gone and pinned == set() else
                     "nife still pins it" if pinned else
                     "repository not archived" if gone is False else "unknown")
            print(f"| {e['step']} | `{crate}` (contract) | fold milestone {e['milestone']}: "
                  f"{e['status']} | | | | | | | {describe_pins(pinned, None)} | | "
                  f"archived: {'unknown' if gone is None else 'yes' if gone else 'no'} | {state} |")
    print()
    if ready:
        print("Ready to ask the architect for the go (four conditions met, no hold, not on "
              "crates.io): " + ", ".join(f"`{c}`" for c in ready))
    else:
        print("No crate is ready to ask for the go, or crates.io could not be read.")
    return 1 if problems else 0


# ---- selftest -----------------------------------------------------------------------------------

def selftest():
    good = ("---\ncrate: byte_glob\nrepository: partsfoundry/byte_glob\nreview: met\nnames: met\n"
            "combine: met\nsoak: open\nnext: Tag a pre-release\nhold_bench: ../x.md#y\n---\n# First")
    fields, problems = frontmatter(good)
    assert problems == [] and fields["soak"] == "open", problems
    assert check_fields(fields, ".", None) == []
    bad, problems = frontmatter("---\ncrate: x\nsoak: maybe\nnext: a: b\nhold_order: y\n---\n")
    assert any("hold_order" in p for p in problems), problems
    assert any("': '" in p for p in problems), problems
    issues = check_fields(bad, ".", None)
    assert any("maybe" in p for p in issues) and any("'repository'" in p for p in issues), issues
    assert frontmatter("# no frontmatter")[0] is None
    found = scatter("Tag `v0.1.0-pre.2` (`50817b4`), run 47243450130 and "
                    "[x](https://github.com/o/r/actions/runs/123)", "t")
    assert len(found) == 4, found
    assert scatter("version 0.1.0, the facade e1000e, 2026-12-09, nifeos/nife#4538, step 17", "t") == []
    rows = journey_rows("| 3 | 820 | | `xhci`, see [its appendix](../x/first-publish.md) |\n| step | m |")
    assert rows == [(1, 3, 820, "xhci", "../x/first-publish.md")], rows
    assert describe_pins({("git", "o/r", "abc1234def")}, {"v0.1.0-pre.1": "abc1234def"}) == \
        "abc1234 (v0.1.0-pre.1)"
    assert latest_tag({"v0.1.0-pre.9": "a", "v0.1.0-pre.10": "b", "v0.1.0": "c"})[0] == "v0.1.0"
    # check() holds a list of three files, and only this covers it: delete any one of its
    # scatter() calls and one of these assertions fails.
    def write(root, name, text):
        path = os.path.join(root, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, ROADMAP))
        clean = "| 1 | 2 | | clean |\n"
        for name in (JOURNEY, NOTE, CRATE_REVIEWS):
            write(root, name, clean)
        with contextlib.redirect_stdout(io.StringIO()):
            assert check(root) == 0
        for name in (JOURNEY, NOTE, CRATE_REVIEWS):
            write(root, name, clean.replace("clean", "v0.1.0"))
            out = io.StringIO()
            with contextlib.redirect_stderr(out):
                assert check(root) == 1
            assert name in out.getvalue(), (name, out.getvalue())
            write(root, name, clean)
    print("first-publish selftest: ok")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--nife", default=os.environ.get("NIFE"),
                    help="a nife checkout whose origin/main holds the pins (default: ../nife "
                         "beside the record's checkout)")
    args = ap.parse_args()
    root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    if args.selftest:
        return selftest()
    if args.check:
        return check(root)
    nife = args.nife
    if not nife:
        for guess in (os.path.join(root, "..", "nife"), os.path.join(root, "..", "..", "nife")):
            if os.path.isdir(os.path.join(guess, ".git")) or os.path.isfile(os.path.join(guess, ".git")):
                nife = os.path.normpath(guess)
                break
    return report(root, nife, args.offline)


if __name__ == "__main__":
    sys.exit(main())
