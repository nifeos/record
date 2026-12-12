"""The qualified-number check: an issue or pull request number names its repository, and a bare one fails.

The rule is "Qualify a citation of another repository" in design/tenets/documentation-standard.md,
under "Rules for public text" (ruled 2026-12-12 UTC). A bare `#N` means an issue or pull request in
the same repository, and the nifeos.org builder links a bare `#N` to nifeos/nife, so in the record
a bare number points the wrong way in one of its two renderings. This holds the record to citing
`owner/repo#N`: a bare number in the prose of a tracked Markdown file under `design/` or `notes/`,
or in the root `AGENTS.md`, fails unless `design/bare-number-baseline.txt` lists it.

    python3 helpers/bare_numbers.py --check      # what script/lint runs
    python3 helpers/bare_numbers.py --list [PATH..]  # every hit, as path:line: token
    python3 helpers/bare_numbers.py --bank       # drop the rows that have no hit behind them
    python3 helpers/bare_numbers.py --init       # write the baseline from the tree (once)
    python3 helpers/bare_numbers.py --selftest   # the rules, as fixtures

Name: provisional, minted 2026-12-12 (UTC) by lane/documentation-standard-house-rules. A shared
helper under `helpers/`, which `script/names` puts out of its own scope, so this paragraph is the
record. `bare_numbers` for what it finds. calef has not named it.

**A bare number.** A `#` followed by one or more digits and ending at a word boundary, where the
character before the `#` is not a word character, `/`, `&`, `#` or `]`. So `#1806`, `PR #1806` and
`(#50)` count. These never count:

- `nifeos/nife#12` and `partsfoundry/dtb#3`, a qualified citation (the `#` follows a word character);
- `&#123;`, a character reference, and `##1`;
- `(#heading)`, an anchor, because no digits follow the `#`;
- `# 1018.`, a heading marker, because a space follows the `#`;
- `#12` straight after a `]`, as in a footnote-style reference, which the builder does not link.

**What is exempt.** Only the shared exemptions in `helpers/hit_ratchet.py`: front matter, fenced
code, inline code spans, block quote lines, HTML comments, URLs and Markdown link targets. A
quotation is not exempt here, because a quoted bare number misrenders like any other.

**The baseline.** A row is `<path> <token>`, for example `design/x.md #1806`
(`helpers/hit_ratchet.py` says how the list is held). Bare numbers already in the tree when the rule
took effect are listed; a change that qualifies one removes its row (`--bank` does it). The list
only shrinks, and a hit the list does not hold fails.

The rows came from `--init` on 2026-12-12 UTC, when the rule took effect.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hit_ratchet  # noqa: E402

BASELINE = 'design/bare-number-baseline.txt'

BARE_NUMBER = re.compile(r'(?<![\w/&#\]])#\d+\b')


def find(line):
    """`[(column, text)]` for the bare numbers of one line that has nothing exempt left in it."""
    return [(m.start(), m.group(0)) for m in BARE_NUMBER.finditer(line)]


HEADER_TEXT = """\
# The qualified-number check's baseline: helpers/bare_numbers.py, whose header is the manual. One row
# per bare issue or pull request number in the prose of a Markdown file under design/ or notes/, or
# the root AGENTS.md, when the rule took effect (2026-12-12 UTC): `<path> <token>`, the file and the
# number. The list only shrinks. A change that qualifies a number as owner/repo#N removes its row
# (`python3 helpers/bare_numbers.py --bank` does it).
# Layout (helpers/baseline_layout.py): rows sorted, a blank line after every row.
"""

CHECK = hit_ratchet.Check(
    'bare_numbers', BASELINE, find,
    'Cite it as owner/repo#N; the rule is "Qualify a citation of another repository" in '
    'design/tenets/documentation-standard.md',
    __doc__, HEADER_TEXT)


def selftest():
    failed, count = hit_ratchet.common_selftest(CHECK, 'See PR #1806 for it.', '#1806')

    def case(name, ok):
        nonlocal count
        count += 1
        if not ok:
            failed.append(name)

    def tokens(text):
        return [t for _n, t in hit_ratchet.hits_in(CHECK, text)]

    case('a bare number counts', tokens('Fixed in #1806.') == ['#1806'])
    case('a parenthesized number counts', tokens('Done (#50).') == ['#50'])
    case('a number at the start of a line counts', tokens('#12 is open.') == ['#12'])
    case('two numbers are two hits', tokens('#1 and #2') == ['#1', '#2'])
    case('a number after a comma counts', tokens('see #7, #8') == ['#7', '#8'])
    case('a qualified nifeos citation does not count', not tokens('nifeos/nife#12'))
    case('a qualified partsfoundry citation does not count', not tokens('partsfoundry/dtb#3'))
    case('a character reference does not count', not tokens('a &#123; b'))
    case('a double hash does not count', not tokens('a ##1 b'))
    case('an anchor does not count', not tokens('See [it](#heading) and (#heading).'))
    case('a heading marker does not count', not tokens('# 1018. A title'))
    case('a hash after a closing bracket does not count', not tokens('[x]#12'))
    case('a hash inside a word does not count', not tokens('abc#12'))
    case('digits run into letters do not count', not tokens('#12abc'))
    case('a quotation is not exempt', tokens('He wrote "see #12" once.') == ['#12'])
    case('a link text counts', tokens('[PR #12](notes/x.md)') == ['#12'])
    case('a link target with a number is exempt', not tokens('[text](notes/x.md#12)'))
    case('three hits are three rows',
         hit_ratchet.row_counts([('a.md', n, '#9') for n in (1, 2, 3)])['a.md #9'] == 3)
    return hit_ratchet.finish_selftest(CHECK, failed, count)


if __name__ == '__main__':
    sys.exit(hit_ratchet.main(CHECK, sys.argv[1:], selftest))
