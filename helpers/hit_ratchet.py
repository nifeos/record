"""The shared engine of the house-rule ratchets: find hits in prose, hold a list of them to shrink.

`helpers/contractions.py` and `helpers/bare_numbers.py` each define what a hit is and share
everything else here: which Markdown files are read, which text is never judged, the baseline of
`<path> <token>` rows, the merge-base comparison and the verbs (`--check`, `--bank`, `--init`,
`--list`). Their headers are the manuals; this module is the code they have in common. Both follow
the shape of `helpers/repeated_sentences.py`.

Name: provisional, minted 2026-12-12 (UTC) by documentation-standard-house-rules. A shared
helper under `helpers/`, which `script/names` puts out of its own scope, so this paragraph is the
record. `hit_ratchet` for what it holds, a ratchet over hits, as `baseline_layout` holds a layout.
No architect has named it.

**Never judged.** The text below is skipped before a check looks at it, each for a stated reason.

- YAML front matter. It is fields a script reads, not prose.
- A fenced code block (``` or ~~~, at any indent). Code is code.
- An inline code span, single or double backticks, on one line or across lines of one paragraph.
- A block quote line (first non-space character `>`). It quotes its source verbatim.
- An HTML comment, including a multi-line one. An exception marker lives there.
- A URL (`http://`, `https://`) and a Markdown link target (the parentheses after `]`). A link's
  text still counts.

**The baseline.** A row is `<path> <token>`, one per hit, where `<token>` is the matched text in
lower case with a curly apostrophe written `'`. Rows form a multiset: a file with three of one token
has three identical rows. The layout is `helpers/baseline_layout.py`'s.

- A hit that the list does not hold fails, naming the line.
- A row with no hit behind it fails until it is removed (`--bank`), so the list cannot go stale.
- Against the merge base (`git merge-base HEAD origin/main`) no (path, token) may hold more rows,
  and none may appear that the base list did not hold. Where the base has no list yet, this half is
  skipped. The rows are keyed by path, so a change that renames a file holding hits fails until
  it fixes those hits: the new path's rows are rows the base list did not hold.
- A selection that matches no file fails, because a gate that judges nothing passes.
"""

import collections
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import baseline_layout  # noqa: E402

SCOPE = ('design/', 'notes/', 'AGENTS.md')
EFFECTIVE = '2026-12-12 UTC'

FRONTMATTER = re.compile(r'\A---\n.*?\n---\n', re.S)
COMMENT = re.compile(r'<!--.*?-->', re.S)
FENCE = re.compile(r'^\s*(```|~~~)')
QUOTE_LINE = re.compile(r'^\s*>')
# A code span: a run of backticks, text that does not cross a blank line, the same run.
CODE_SPAN = re.compile(r'(?<!`)(`+)(?!`)(?:(?!\n[ \t]*\n).)+?(?<!`)\1(?!`)', re.S)
LINK_TARGET = re.compile(r'(?<=\])\([^)\n]*\)')
URL = re.compile(r'https?://\S+')


class Check:
    """One house-rule check: its name, its list, what a hit is and how a failure is fixed."""

    def __init__(self, name, baseline, find, fix, doc, header_text, quotes_exempt=False):
        self.name = name              # `contractions`, as the failures and the summary say it
        self.baseline = baseline      # the list's path
        self.find = find              # line -> [(column, token)], on a line with nothing exempt
        self.fix = fix                # what to do with a hit, one sentence
        self.doc = doc                # the module docstring, printed on a bad command line
        self.header_text = header_text  # the baseline's comment block after its format line
        self.quotes_exempt = quotes_exempt

    @property
    def format_line(self):
        return '# format 1: one row per hit, `<path> <token>`'

    @property
    def header(self):
        return self.format_line + '\n' + self.header_text


# --- reading a document ---------------------------------------------------------------------------

def _blank(m):
    """Replace a match with its newlines only, so line numbers stay stable."""
    return '\n' * m.group(0).count('\n')


def _spaces(m):
    return re.sub(r'[^\n]', ' ', m.group(0))


QUOTATION = re.compile(r'"[^"\n]*"|“[^”\n]*”')


def judged_lines(text, quotes_exempt=False):
    """`[(line number, text)]` with everything the header lists as never judged blanked out."""
    text = FRONTMATTER.sub(_blank, text)
    text = COMMENT.sub(_blank, text)
    kept, fence = [], None
    for line in text.split('\n'):
        m = FENCE.match(line)
        if fence:
            if m and m.group(1) == fence:
                fence = None
            kept.append('')
        elif m:
            fence = m.group(1)
            kept.append('')
        elif QUOTE_LINE.match(line):
            kept.append('')
        else:
            kept.append(line)
    text = CODE_SPAN.sub(_spaces, '\n'.join(kept))
    out = []
    for number, line in enumerate(text.split('\n'), 1):
        line = LINK_TARGET.sub(_spaces, line)
        line = URL.sub(_spaces, line)
        if quotes_exempt:
            line = QUOTATION.sub(_spaces, line)
        out.append((number, line))
    return out


def token_of(text):
    return text.lower().replace('’', "'")


def hits_in(check, text):
    """`[(line, token)]` for one document."""
    return [(number, token_of(token))
            for number, line in judged_lines(text, check.quotes_exempt)
            for _col, token in check.find(line)]


def all_hits(check, texts):
    """`[(path, line, token)]`, in path then line order."""
    return [(path, number, token) for path, text in sorted(texts.items())
            for number, token in hits_in(check, text)]


def row_counts(hits):
    return collections.Counter(f'{path} {token}' for path, _line, token in hits)


# --- the tree and git -----------------------------------------------------------------------------

def git(*args):
    r = subprocess.run(('git',) + args, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def tree_texts():
    """Every tracked Markdown file in scope. A symbolic link is skipped: script/lint links nife's
    tree into this one for its run, and those links are nife's documents, not the record's."""
    listed = git('ls-files', '-z', '--', *SCOPE) or ''
    root = os.path.realpath('.')
    texts = {}
    for p in sorted(set(listed.split('\0'))):
        if not p.endswith('.md') or not os.path.isfile(p):
            continue
        if not os.path.realpath(p).startswith(root + os.sep):
            continue
        with open(p, encoding='utf-8', errors='replace') as f:
            texts[p] = f.read()
    return texts


def merge_base():
    base = (git('merge-base', 'HEAD', 'origin/main') or '').strip()
    head = (git('rev-parse', 'HEAD') or '').strip()
    return base if base and base != head else None


def base_rows(check):
    """The merge base's rows, or None where the base holds no list of this format."""
    base = merge_base()
    old = git('show', f'{base}:{check.baseline}') if base else None
    if old is None or check.format_line not in old.splitlines():
        return None
    return baseline_layout.rows_of(old)


# --- the rules, pure so the selftest can drive them -----------------------------------------------

def problems(check, judged, hits, rows, base=None):
    """Every failure. `judged` counts the files read; `base` is None where the base has no list."""
    if not judged:
        return ['the check read no Markdown file at all. A selector that matches nothing passes by '
                'checking nothing (nifeos/record:design/roadmap/0401-a-gate-that-selects-the-set-it-judges.md)']
    bad = []
    by_row = collections.defaultdict(list)
    for path, line, token in hits:
        by_row[f'{path} {token}'].append((path, line, token))
    for row in sorted(by_row):
        found = by_row[row]
        extra = len(found) - rows[row]
        if extra > 0:
            for path, line, token in found[len(found) - extra:]:
                bad.append(f'{path}:{line}: {token} is not in the baseline. {check.fix}')
    tree = row_counts(hits)
    for row, n in sorted((rows - tree).items()):
        bad.append(f'{check.baseline}: {row} has no hit behind it'
                   f'{f" ({n} rows)" if n > 1 else ""}. Remove it (--bank); the list cannot go stale')
    if base is not None:
        for row in sorted(rows):
            if rows[row] > base[row]:
                was = f'{base[row]} rows' if base[row] else 'none'
                bad.append(f'{check.baseline}: {row} lists {rows[row]} rows against {was} at the '
                           f'merge base. The list only shrinks; {check.fix[0].lower()}{check.fix[1:]}')
    return bad


def banked(old, tree):
    """The rows `--bank` writes: the listed rows that a hit still stands behind, never a new one."""
    return old & tree


# --- the verbs ------------------------------------------------------------------------------------

def write_baseline(check, rows):
    old = open(check.baseline).read() if os.path.exists(check.baseline) else None
    text = (baseline_layout.rewrite(old, check.header, rows) if old is not None
            else baseline_layout.spaced(check.header, rows))
    with open(check.baseline, 'w') as f:
        f.write(text)


def run_check(check):
    if not os.path.exists(check.baseline):
        print(f'{check.name}: {check.baseline} is missing. The gate and its list are one change; '
              f'deleting one deletes the gate', file=sys.stderr)
        return 1
    texts = tree_texts()
    hits = all_hits(check, texts)
    text = open(check.baseline).read()
    rows = baseline_layout.rows_of(text)
    bad = (baseline_layout.problems(text, check.baseline)
           + problems(check, texts, hits, rows, base_rows(check)))
    if bad:
        print(f'{check.name}:', file=sys.stderr)
        for b in bad:
            print(f'  {b}', file=sys.stderr)
        print(f'\n`python3 helpers/{check.name}.py --list` prints every hit; the header of that '
              f'file is the manual.', file=sys.stderr)
        return 1
    print(f'{check.name}: {len(texts)} Markdown files, {len(hits)} hits in '
          f'{len({p for p, _l, _t in hits})} files, all held by the baseline')
    return 0


def bank(check):
    if not os.path.exists(check.baseline):
        print(f'{check.name}: {check.baseline} does not exist; there is nothing to bank',
              file=sys.stderr)
        return 2
    tree = row_counts(all_hits(check, tree_texts()))
    rows = banked(baseline_layout.rows_of(open(check.baseline).read()), tree)
    write_baseline(check, rows)
    print(f'{check.name}: {sum(rows.values())} rows written to {check.baseline}')
    return 0


def initialize(check):
    # The option keeps its command-line abbreviation, `--init`; the code behind it spells
    # `initialize` (nifeos/record:design/naming/command-line-names.md).
    if os.path.exists(check.baseline):
        print(f'{check.name}: {check.baseline} already exists; --init never overwrites a list',
              file=sys.stderr)
        return 2
    rows = row_counts(all_hits(check, tree_texts()))
    write_baseline(check, rows)
    print(f'{check.name}: wrote {sum(rows.values())} rows to {check.baseline}')
    return 0


def list_hits(check, paths):
    if paths:
        texts = {}
        for p in paths:
            with open(p, encoding='utf-8', errors='replace') as f:
                texts[p] = f.read()
    else:
        texts = tree_texts()
    for path, line, token in all_hits(check, texts):
        print(f'{path}:{line}: {token}')
    return 0


def common_selftest(check, hit_line, token):
    """`(failures, case count)` for the cases both checks share, driven by one line that holds
    exactly one hit, `token`."""
    rows = collections.Counter
    failed, count = [], [0]

    def case(name, ok):
        count[0] += 1
        if not ok:
            failed.append(name)

    def found(text):
        return hits_in(check, text)

    only = [(1, token)]
    case('the plain hit counts', found(hit_line) == only)
    case('front matter is exempt', not found(f'---\nnote: {hit_line}\n---\n'))
    case('a hit after front matter counts on its own line',
         found(f'---\nnote: x\n---\n{hit_line}\n') == [(4, token)])
    case('a backtick fence is exempt', not found(f'```\n{hit_line}\n```\n'))
    case('a tilde fence is exempt', not found(f'~~~\n{hit_line}\n~~~\n'))
    case('an indented fence is exempt', not found(f'  ```\n{hit_line}\n  ```\n'))
    case('text after a fence counts', found(f'```\nx\n```\n{hit_line}\n') == [(4, token)])
    case('an inline code span is exempt', not found(f'See `{hit_line}` here.'))
    case('a double-backtick span is exempt', not found(f'See ``{hit_line} `x` `` here.'))
    case('a code span across two lines is exempt', not found(f'See `a\n{hit_line}` here.'))
    case('a block quote line is exempt', not found(f'> {hit_line}'))
    case('an indented block quote line is exempt', not found(f'   > {hit_line}'))
    case('a one-line HTML comment is exempt', not found(f'<!-- {hit_line} -->'))
    case('a multi-line HTML comment is exempt', not found(f'<!--\n{hit_line}\n-->'))
    case('a hit after a multi-line comment keeps its line',
         found(f'<!--\nx\n-->\n{hit_line}') == [(4, token)])
    case('a URL is exempt', not found(f'See https://example.org/{hit_line.replace(" ", "")} now.'))
    case('a Markdown link target is exempt', not found(f'[page](notes/{hit_line.replace(" ", "")}.md)'))

    # The baseline's rules.
    path = 'design/a.md'
    row = f'{path} {token}'
    one = [(path, 1, token)]
    judged = {path}
    case('a listed hit passes', not problems(check, judged, one, rows([row]), rows([row])))
    case('an unlisted hit fails, naming path, line and token',
         any(f'{path}:1: {token}' in m for m in problems(check, judged, one, rows())))
    case('a second hit beside one listed row fails',
         bool(problems(check, judged, one + [(path, 5, token)], rows([row]))))
    case('a stale row fails', any('no hit behind it' in m for m in problems(check, judged, [], rows([row]))))
    case('a grown count against the merge base fails',
         any('merge base' in m for m in problems(check, judged, one + [(path, 5, token)],
                                                  rows({row: 2}), rows([row]))))
    case('a row the base did not hold fails',
         any('merge base' in m for m in problems(check, judged, one, rows([row]), rows())))
    case('no base list skips the merge-base half', not problems(check, judged, one, rows([row]), None))
    case('a selection that matches nothing fails', bool(problems(check, set(), [], rows())))
    case('--bank drops a stale row', banked(rows([row]), rows()) == rows())
    case('--bank never adds a row', banked(rows(), rows([row])) == rows())
    case('--bank keeps a standing row', banked(rows([row]), rows([row])) == rows([row]))
    case('the row of a hit is its path and token', row_counts(one) == rows([row]))
    case('the baseline text passes the layout check',
         not baseline_layout.problems(baseline_layout.spaced(check.header, rows({row: 2})), 'f'))
    case('the baseline text keeps its rows',
         baseline_layout.rows_of(baseline_layout.spaced(check.header, rows({row: 2}))) == rows({row: 2}))
    return failed, count[0]


def finish_selftest(check, failed, count):
    for name in failed:
        print(f'{check.name} selftest: {name}', file=sys.stderr)
    if not failed:
        print(f'{check.name} selftest: {count} cases pass')
    return 1 if failed else 0


def main(check, argv, selftest):
    root = git('rev-parse', '--show-toplevel')
    if root:
        os.chdir(root.strip())
    if argv and argv[0] == '--selftest':
        return selftest()
    if not argv or argv[0] == '--check':
        return run_check(check)
    if argv[0] == '--bank':
        return bank(check)
    if argv[0] == '--init':
        return initialize(check)
    if argv[0] == '--list':
        return list_hits(check, argv[1:])
    print(check.doc.split('\n\n')[2], file=sys.stderr)
    return 2
