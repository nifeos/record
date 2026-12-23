#!/usr/bin/env python3
"""The record's copies of nife's claim, compared with nife at the commit basalt's main pins.

    python3 helpers/claim_copy.py check --nife <tree> --commit <sha> [--root <tree>]
    python3 helpers/claim_copy.py --selftest

`script/lint`'s `claim_copy` section runs `check` on the trees `helpers/nife_tree.py` prints. It
runs `--selftest` first, so every lint run proves the comparison both ways.

THE RULE. The record claims lanes with nife's own `script/claim` and the helpers it runs, copied
byte for byte (decided provisionally 2026-11-23 UTC, until `nifeos/agent_workflow`, the repository
the tooling ruling names, exists). The copy follows nife's file at the commit basalt's `main` pins,
so a change lands in nife first and reaches the record when the pin moves and this check asks for
it. `helpers/pull_request_merges.py` comes by the same rule although the claim runs nothing like
it: nife's `script/metrics` and mutation replay read it, the record's `script/roadmap` reads it,
and nifeos/record#622 copied it (nifeos/record#623). `helpers/smelter-bin/gh` comes by the same
rule: `helpers/smelter-token env` puts `helpers/smelter-bin` first on `PATH`, so an opted-in
session's `gh` runs the shim instead of the gh login.

A copy is level when the file exists, is a regular file rather than a link into nife's tree,
holds the same bytes as nife's, and is executable when `EXECUTABLE` names it. Anything else is
reported with the `git show` command that copies it from nife, and the run fails: a copy that
drifts is a second version of nife's code, and the record keeps one.

BUGS
- The comparison reads bytes and the executable bit only through this list; a file nife adds and
  the record copies is covered only once it is named here.
- A copy made through a lint run's overlay link can read as level and be a link, which `check`
  refuses; the link is what `helpers/nife_tree.py` removes, not a thing to commit.
"""

import os
import sys
import tempfile

# nife's files the record keeps byte for byte, in the order the failure names them.
COPIES = (
    "script/claim",
    "helpers/branch-name-check.sh",
    "helpers/issue_claim.py",
    "helpers/queue_conflicts.py",
    "helpers/smelter-bin/gh",
    "helpers/smelter-token",
    "helpers/sparse-skills.sh",
    "helpers/stash-block.sh",
    "helpers/pull_request_merges.py",
)

EXECUTABLE = (
    "script/claim",
    "helpers/smelter-bin/gh",
    "helpers/smelter-token",
    "helpers/sparse-skills.sh",
    "helpers/stash-block.sh",
    "helpers/pull_request_merges.py",
)


def same_bytes(one, other):
    try:
        with open(one, "rb") as f:
            left = f.read()
        with open(other, "rb") as f:
            right = f.read()
    except OSError:
        return False
    return left == right


def drifted(root, nife):
    """The copies under root that are not nife's file at its tree, in COPIES order."""
    differ = []
    for rel in COPIES:
        path = os.path.join(root, rel)
        if os.path.islink(path) or not os.path.isfile(path):
            differ.append(rel)
        elif not same_bytes(path, os.path.join(nife, rel)):
            differ.append(rel)
        elif rel in EXECUTABLE and not os.access(path, os.X_OK):
            differ.append(rel)
    return differ


def check(root, nife, commit, out=sys.stdout, err=sys.stderr):
    differ = drifted(root, nife)
    if differ:
        print("lint: these differ from nifeos/nife at %s, the commit basalt's main pins:%s"
              % (commit, "".join(" " + rel for rel in differ)), file=err)
        print("  Copy them from there, in a change of their own:", file=err)
        for rel in differ:
            print("    git -C <nife checkout> show %s:%s > %s" % (commit, rel, rel), file=err)
        modes = "%s and %s" % (", ".join(EXECUTABLE[:-1]), EXECUTABLE[-1])
        print("  and keep each file's mode (%s are executable; chmod +x restores a lost bit)."
              % modes, file=err)
        print("  A change to the claim itself goes to nife; this copy follows the pin.", file=err)
        return 1
    print("claim copy: %d files identical to nifeos/nife@%s" % (len(COPIES), commit[:12]),
          file=out)
    return 0


def selftest():
    """Prove the checker both ways on throwaway trees: level copies pass, drift is refused."""
    failed = []

    def run(root, nife):
        out, err = _String(), _String()
        rc = check(root, nife, "0123456789abcdef0123456789abcdef01234567", out, err)
        return rc, out.getvalue(), err.getvalue()

    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "record")
        nife = os.path.join(tmp, "nife")
        for rel in COPIES:
            for base, text in ((root, "the record's copy of %s\n" % rel),
                               (nife, "the record's copy of %s\n" % rel)):
                path = os.path.join(base, rel)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w") as f:
                    f.write(text)
                if rel in EXECUTABLE:
                    os.chmod(path, 0o755)

        rel = "helpers/pull_request_merges.py"

        # A matching copy is accepted, and the count it prints is the list's own.
        rc, out, err = run(root, nife)
        if rc != 0 or ("claim copy: %d files identical to nifeos/nife@0123456789ab"
                       % len(COPIES)) not in out:
            failed.append("a matching copy is accepted: got %r, %r, %r" % (rc, out, err))

        # A copy that drifts by one byte is refused, named, and given its copy command.
        path = os.path.join(root, rel)
        with open(path, "a") as f:
            f.write("one byte more\n")
        rc, out, err = run(root, nife)
        if rc != 1 or rel not in err or ("show 0123456789abcdef0123456789abcdef01234567:%s"
                                         % rel) not in err:
            failed.append("a drifted copy is refused by name: got %r, %r, %r" % (rc, out, err))
        with open(path, "w") as f:
            f.write("the record's copy of %s\n" % rel)

        # A copy that lost its executable bit is refused, even when the bytes agree.
        os.chmod(path, 0o644)
        rc, out, err = run(root, nife)
        if rc != 1 or rel not in err:
            failed.append("a copy with no executable bit is refused: got %r, %r, %r" % (rc, out, err))
        os.chmod(path, 0o755)

        # A copy that is missing is refused.
        os.unlink(path)
        rc, out, err = run(root, nife)
        if rc != 1 or rel not in err:
            failed.append("a missing copy is refused by name: got %r, %r, %r" % (rc, out, err))
        with open(path, "w") as f:
            f.write("the record's copy of %s\n" % rel)

        # A link into nife's tree in a copy's place is refused, even when the bytes agree.
        os.unlink(path)
        os.symlink(os.path.join(nife, rel), path)
        rc, out, err = run(root, nife)
        if rc != 1 or rel not in err:
            failed.append("a link in a copy's place is refused: got %r, %r, %r" % (rc, out, err))

    for case in failed:
        print("claim_copy --selftest: %s" % case, file=sys.stderr)
    if failed:
        return 1
    print("claim_copy: selftest ok")
    return 0


class _String:
    """A file-like sink for the selftest, so `check` writes where it always writes."""

    def __init__(self):
        self.parts = []

    def write(self, text):
        self.parts.append(text)

    def getvalue(self):
        return "".join(self.parts)


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if not argv or argv[0] != "check":
        print("usage: claim_copy.py check --nife <tree> --commit <sha> [--root <tree>]",
              file=sys.stderr)
        print("       claim_copy.py --selftest", file=sys.stderr)
        return 2
    root, nife, commit = ".", None, None
    args = list(argv[1:])
    while args:
        flag = args.pop(0)
        if flag in ("--root", "--nife", "--commit") and args:
            value = args.pop(0)
            if flag == "--root":
                root = value
            elif flag == "--nife":
                nife = value
            else:
                commit = value
        else:
            print("claim_copy: bad argument %r" % flag, file=sys.stderr)
            return 2
    if not nife or not commit:
        print("claim_copy: check wants --nife <tree> and --commit <sha>", file=sys.stderr)
        return 2
    return check(root, nife, commit)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
