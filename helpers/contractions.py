"""The no-contractions check: prose writes "do not", not "don't", and a new contraction fails.

The rule is "No contractions" in design/tenets/documentation-standard.md, under "Rules for public
text" (ruled 2026-12-12 UTC). Its home is the "Words" section of nife's working-with-the-architect
skill. This holds the record to it: a contraction in the prose of a tracked Markdown file under
`design/` or `notes/`, or in the root `AGENTS.md`, fails unless `design/contraction-baseline.txt`
lists it.

    python3 helpers/contractions.py --check      # what script/lint runs
    python3 helpers/contractions.py --list [PATH..]  # every hit, as path:line: token
    python3 helpers/contractions.py --bank       # drop the rows that have no hit behind them
    python3 helpers/contractions.py --init       # write the baseline from the tree (once)
    python3 helpers/contractions.py --selftest   # the rules, as fixtures

Name: provisional, minted 2026-12-12 (UTC) by lane/documentation-standard-house-rules. A shared
helper under `helpers/`, which `script/names` puts out of its own scope, so this paragraph is the
record. `contractions` for what it finds. calef has not named it.

**A contraction.** Matched without regard to case, with the apostrophe `'` or `’`, as a whole word:

- any word ending in `n't` (do not, can not, will not, is not and the rest);
- `I'm`;
- `I`, `you`, `we` or `they` with `'re`, `'ve`, `'ll` or `'d`;
- `could`, `would`, `should`, `might` or `must` with `'ve`;
- `it`, `that`, `there`, `here`, `what`, `who`, `where`, `how`, `let`, `he` or `she` with `'s`;
- `it`, `that`, `there`, `what`, `who`, `he` or `she` with `'ll` or `'d`.

A possessive `'s` on any other word never counts: the kernel's, a person's.

**What is exempt, each for the reason the rule gives (code, quotations and proper names).** The
shared exemptions are in `helpers/hit_ratchet.py`: front matter, fenced code, inline code spans,
block quote lines, HTML comments, URLs and Markdown link targets. Two more belong to this check.

- Text between matching double quotes on one line, `"..."` or `“...”`. A quotation is another
  writer's words, and the rule governs the record's own.
- A proper name or title listed in `PROPER_NAMES`, each entry with a comment that says where the
  name comes from. A title that must stay as its owner wrote it cannot be reworded.

**The baseline.** A row is `<path> <token>` (`helpers/hit_ratchet.py` says how the token is
formed and how the list is held). Contractions already in the tree when the rule took effect are
listed; a change that rewrites one removes its row (`--bank` does it). The list only shrinks, and a
hit the list does not hold fails.

The rows came from `--init` on 2026-12-12 UTC, when the rule took effect.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hit_ratchet  # noqa: E402

BASELINE = 'design/contraction-baseline.txt'

# Proper names and titles that hold a contraction and are not reworded. Each entry is the exact
# string, with a comment that says where the name comes from. Empty: the tree holds none.
PROPER_NAMES = ()

APOSTROPHE = "['’]"
CONTRACTION = re.compile(
    r"(?<!\w)(?:"
    r"[a-z]+n" + APOSTROPHE + r"t"
    r"|i" + APOSTROPHE + r"m"
    r"|(?:i|you|we|they)" + APOSTROPHE + r"(?:re|ve|ll|d)"
    r"|(?:could|would|should|might|must)" + APOSTROPHE + r"ve"
    r"|(?:it|that|there|here|what|who|where|how|let|he|she)" + APOSTROPHE + r"s"
    r"|(?:it|that|there|what|who|he|she)" + APOSTROPHE + r"(?:ll|d)"
    r")(?!\w)", re.I)


def find(line):
    """`[(column, text)]` for the contractions of one line that has nothing else exempt left in it."""
    for name in PROPER_NAMES:
        line = line.replace(name, ' ' * len(name))
    return [(m.start(), m.group(0)) for m in CONTRACTION.finditer(line)]


HEADER_TEXT = """\
# The no-contractions check's baseline: helpers/contractions.py, whose header is the manual. One row
# per contraction in the prose of a Markdown file under design/ or notes/, or the root AGENTS.md,
# when the rule took effect (2026-12-12 UTC): `<path> <token>`, the file and the matched text in
# lower case. The list only shrinks. A change that rewrites a contraction removes its row
# (`python3 helpers/contractions.py --bank` does it).
# Layout (helpers/baseline_layout.py): rows sorted, a blank line after every row.
"""

CHECK = hit_ratchet.Check(
    'contractions', BASELINE, find,
    'Write the words out ("do not", not "don\'t"); the rule is "No contractions" in '
    'design/tenets/documentation-standard.md',
    __doc__, HEADER_TEXT, quotes_exempt=True)


def selftest():
    failed, count = hit_ratchet.common_selftest(CHECK, "We don't know.", "don't")

    def case(name, ok):
        nonlocal count
        count += 1
        if not ok:
            failed.append(name)

    def tokens(text):
        return [t for _n, t in hit_ratchet.hits_in(CHECK, text)]

    counted = {
        "don't": "We don't know.", "can't": "It can't run.", "won't": "It won't.",
        "isn't": "That isn't so.", "doesn't": "He doesn't.", "shouldn't": "We shouldn't.",
        "ain't": "It ain't.", "i'm": "I'm here.", "you're": "You're late.",
        "we've": "We've seen it.", "they'll": "They'll go.", "i'd": "I'd say.",
        "could've": "It could've failed.", "must've": "It must've.", "might've": "Might've.",
        "it's": "It's fine.", "that's": "That's it.", "there's": "There's one.",
        "here's": "Here's why.", "what's": "What's next.", "who's": "Who's there.",
        "where's": "Where's it.", "how's": "How's that.", "let's": "Let's go.",
        "he's": "He's gone.", "she's": "She's gone.", "it'll": "It'll pass.",
        "that'd": "That'd do.", "there'll": "There'll be.", "what'll": "What'll it be.",
        "who'd": "Who'd know.", "he'll": "He'll see.", "she'd": "She'd agree.",
        "don't": "We don’t know.", "they're": "THEY'RE here.",
    }
    for token, text in counted.items():
        case(f'counts {token}: {text}', tokens(text) == [token])
    case('a curly apostrophe is written straight in the row', tokens('We don’t.') == ["don't"])
    case('a possessive does not count',
         not tokens("calef's note, the kernel's stack, a person’s name, its own."))
    case('a plural possessive does not count', not tokens("the users' keys"))
    case('a word that only resembles one does not count', not tokens('The clients and the chairs.'))
    case('a quotation between straight quotes is exempt', not tokens('He wrote "we don\'t know" once.'))
    case('a quotation between curly quotes is exempt',
         not tokens('He wrote “we don\'t know” once.'))
    case('text outside the quotation still counts',
         tokens('We don\'t read "it\'s" here.') == ["don't"])
    case('an unmatched quote exempts nothing', tokens('A " mark. We don\'t know.') == ["don't"])
    case('a quotation does not run across lines', tokens('A "start\nwe don\'t end" here.') == ["don't"])
    case('a link text counts', tokens("[we don't](notes/x.md)") == ["don't"])
    case('a link target is exempt', not tokens("[text](notes/don't.md)"))
    case('three hits are three rows',
         hit_ratchet.row_counts([('a.md', n, "don't") for n in (1, 2, 3)])['a.md don\'t'] == 3)
    return hit_ratchet.finish_selftest(CHECK, failed, count)


if __name__ == '__main__':
    sys.exit(hit_ratchet.main(CHECK, sys.argv[1:], selftest))
