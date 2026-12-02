#!/usr/bin/env python3
"""helpers/lock_rank_table.py: notes/locking.md's rank table, checked against nife's rank module.

    python3 helpers/lock_rank_table.py             check the table against nife at its pin
    python3 helpers/lock_rank_table.py --selftest  prove the check catches what it exists for

The note's table under "The ranks, and why each sits where it does" names every lock rank in
`kernel/src/sync.rs`'s `rank` module with its number. This check reads that module in nife at the
commit basalt's main pins (`helpers/nife_tree.py`) and fails when a constant is missing from the
table, when the table gives it another number, or when the table names a constant the module no
longer has. A row is `| N | `A`, `B` | why |`: one number, one or more locks. `NONE` (holding
nothing) is not a rank and has no row.

Name: provisional.
"""
import os
import re
import sys

sys.dont_write_bytecode = True
RECORD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTE = 'notes/locking.md'
HEADING = '## The ranks, and why each sits where it does'
CONSTANT = re.compile(r'^\s*pub(?:\([^)]*\))?\s+const\s+([A-Z][A-Z0-9_]*)\s*:\s*u32\s*=\s*(\d+)\s*;')


def ranks(source):
    """The `rank` module's constants, {name: number}, `NONE` left out."""
    lines = source.splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if re.match(r'\s*pub mod rank \{', l))
    except StopIteration:
        sys.exit('lock ranks: kernel/src/sync.rs has no `pub mod rank {`; update this check')
    indent = len(lines[start]) - len(lines[start].lstrip())
    out = {}
    for line in lines[start + 1:]:
        if line.strip() == '}' and len(line) - len(line.lstrip()) == indent:
            break
        m = CONSTANT.match(line)
        if m and m.group(1) != 'NONE':
            out[m.group(1)] = int(m.group(2))
    return out


def table(note):
    """The table's rows as [(number or None, [locks], row text)]."""
    if HEADING not in note:
        sys.exit(f'lock ranks: {NOTE} has no "{HEADING[3:]}" heading')
    rows = []
    for line in note.split(HEADING, 1)[1].split('\n## ', 1)[0].splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if not line.startswith('|') or len(cells) < 3 or cells[0] in ('rank', '---'):
            continue
        number = int(cells[0]) if cells[0].isdigit() else None
        rows.append((number, re.findall(r'`([A-Z][A-Z0-9_]*)`', cells[1]), line))
    return rows


def problems(code, rows):
    out = []
    named = {}
    for number, locks, line in rows:
        if number is None or not locks:
            out.append(f'a row needs one rank number and at least one `LOCK`: {line}')
            continue
        for lock in locks:
            if lock in named:
                out.append(f'`{lock}` has two rows; keep one')
            named[lock] = number
            if lock not in code:
                out.append(f'`{lock}` (row {number}) is no rank in the module; rename it to the '
                           f'constant it now is, or remove it')
    for lock, number in sorted(code.items(), key=lambda kv: (-kv[1], kv[0])):
        if lock not in named:
            out.append(f'`{lock}` ({number}) has no row; add `| {number} | `{lock}` | why there |`')
        elif named[lock] != number:
            out.append(f'`{lock}` is {number} in the module and {named[lock]} in the table; '
                       f'change the row to {number}')
    return out


def selftest():
    code = 'pub mod rank {\n    pub const A_LOCK: u32 = 20;\n    pub(crate) const B: u32 = 10;\n' \
           '    pub(crate) const C: u32 = 10;\n    pub(crate) const NONE: u32 = u32::MAX;\n}\n' \
           'const OUTSIDE: u32 = 1;\n'
    head = f'{HEADING}\n\n| rank | lock | why there |\n|---|---|---|\n'
    good = head + '| 20 | `A_LOCK` | x `NOT_A_LOCK`. |\n| 10 | `B`, `C` | y |\n\n## Next\n| 1 | `OUTSIDE` | z |\n'
    assert ranks(code) == {'A_LOCK': 20, 'B': 10, 'C': 10}, ranks(code)
    assert problems(ranks(code), table(good)) == [], problems(ranks(code), table(good))
    cases = {
        'missing': (head + '| 20 | `A_LOCK` | x |\n| 10 | `B` | y |\n', 'has no row'),
        'wrong number': (head + '| 21 | `A_LOCK` | x |\n| 10 | `B`, `C` | y |\n', 'change the row to 20'),
        'stale name': (head + '| 20 | `A_LOCK` | x |\n| 10 | `B`, `C`, `OLD` | y |\n', '`OLD` (row 10) is no rank'),
        'range': (head + '| 20 | `A_LOCK` | x |\n| 9 to 10 | `B`, `C` | y |\n', 'one rank number'),
    }
    for what, (note, expect) in cases.items():
        found = problems(ranks(code), table(note))
        assert any(expect in p for p in found), f'selftest: {what} not caught: {found}'
    print(f'lock ranks selftest: a clean table passes; {", ".join(cases)} each fail')


def main(argv):
    if argv[1:] == ['--selftest']:
        return selftest()
    if argv[1:]:
        sys.exit(__doc__)
    sys.path.insert(0, os.path.join(RECORD, 'helpers'))
    import nife_tree  # noqa: E402
    commit = nife_tree.commit()
    with open(os.path.join(nife_tree.path(), 'kernel/src/sync.rs')) as f:
        code = ranks(f.read())
    with open(os.path.join(RECORD, NOTE)) as f:
        found = problems(code, table(f.read()))
    if found:
        print(f'lint: {NOTE}\'s rank table disagrees with kernel/src/sync.rs\'s `rank` module at '
              f'nifeos/nife@{commit[:12]}, the commit basalt\'s main pins:', file=sys.stderr)
        for p in found:
            print(f'  {p}', file=sys.stderr)
        print('  Change the table, not the code: the module is the source. A row for a rank only on '
              'nife main fails here until basalt pins a nife that has it.', file=sys.stderr)
        sys.exit(1)
    print(f'lock ranks: {len(code)} ranks, each in {NOTE} with its number, at nifeos/nife@{commit[:12]}')


if __name__ == '__main__':
    main(sys.argv)
