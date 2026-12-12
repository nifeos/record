# The documentation standard is FreeBSD's

*Appendix to `nifeos/nife:AGENTS.md`, which carries the rules: task-oriented, in-tree, real
`EXAMPLES`, an honest `BUGS` section beside the feature. This file carries why that standard was
chosen and what each of its four parts buys, and it is the home of the one-home rule and the rules for public text below. Moved here 2026-09-23 (UTC) on calef's authorization,
unchanged in substance.*

The standard to aim at is FreeBSD's (calef, 2026-07-30): the Handbook and the man pages, which
are the best documentation in the field and are the reason a FreeBSD admin can answer a question
without leaving the system. Four things make them that, and all four are things we can do:

- Task-oriented. "How do I do X", in order, with the actual commands, rather than a reference
  dump the reader has to reassemble.
- In-tree and versioned with the code, so the docs cannot describe a system that no longer
  exists. Already true here; keep it true.
- Real `EXAMPLES`. A page without a worked example has not finished explaining itself.
- An honest `BUGS` section. FreeBSD man pages document known limitations *in the manual*, next
  to the feature, rather than only in a tracker. This is the one worth copying hardest, because it
  is the convention this project already reaches for by instinct: the map "tie", the spawn caveat,
  the scope notes on parity gaps. **Name the limitation where the reader meets the feature.** When a
  limitation graduates from record to plan, and what forces the graduation, is the convention of §71
  (a limitation is promoted when it becomes a plan). A `BUGS` entry is a fact, a roadmap row is
  intent, and the promotion triggers are listed there.

The point is not the format, which is theirs. It is the posture: documentation written for someone
who has to *use* the thing, and honest enough that they trust it when it says something works.

## One home for each rule or fact

Each rule or fact has one home, and every other file that needs it links to that home instead of
restating it (decided 2026-11-26 UTC, nifeos/record#50). A copy drifts: when the rule changes, the
copies nobody found keep the old one. The home is the file that owns the subject. A decision holds
its ruling, a runbook its steps, a milestone its own conditions. Another file names the rule in a
few words and links there.

The `repeated_sentences` section of `script/lint` holds the record to it. It refuses a sentence of
100 or more characters that appears in more than one Markdown file under `design/` and `notes/`,
unless `design/repeated-sentence-baseline.txt` lists that copy. The list holds the copies that
existed when the rule took effect, and it only shrinks. `helpers/repeated_sentences.py` says what
the check exempts and why.

## Rules for public text

Everything in the nifeos and partsfoundry repositories, and every issue, pull request, review and
commit message there, is public text. These rules hold for all of it (ruled 2026-12-12 UTC). Where
a rule already has a home, this section names it in a few words and links there.

### No contractions

Prose writes "do not", not "don't". Code, quotations and proper names are exempt. The rule's home
is the "Words" section of [nife's working-with-the-architect skill](https://github.com/nifeos/nife/blob/main/notes/skills/working-with-the-architect/SKILL.md#words). The
`contractions` section of `script/lint` holds the record to it, and `helpers/contractions.py` says
what it exempts.

### Never quote the decider

A record states the decision and its date. It neither quotes the person who decided nor names them
as its authority. The rule's home is the same "Words" section.

### AI attribution

Text the maintainers' own agents write (issues, pull request bodies, reviews and commit messages)
carries no "generated with" footer, no session link, no `Claude-Session` trailer and no note that
an agent drafted it. A commit keeps one trailer, `Co-Authored-By:`, naming the model. An outside
contributor chooses whether to say that an agent wrote a contribution, and a review never flags
the choice. That half's home is "Pull requests and comments an agent writes" in
[nife's `AGENTS.md`](https://github.com/nifeos/nife/blob/main/AGENTS.md#pull-requests-and-comments-an-agent-writes).

### Machine names

Public text, instructions and scripts address any reader ("a macOS host", "your machine") and never
assume a particular maintainer's machines. [nife's working-with-the-architect skill, "Machine names
in public text"](https://github.com/nifeos/nife/blob/main/notes/skills/working-with-the-architect/SKILL.md#machine-names-in-public-text), says which bench machine names may appear.
The maintainers keep unit-specific details (addresses, serial numbers, outlets, local paths)
off-tree.

### A crate stands alone

A crate repository in the partsfoundry organization does not mention nife, and a review judges it
by what a stranger needs. nife's `helpers/lint_externalized_crates.py` holds a crate to the first
half before it leaves.

### Qualify a citation of another repository

Cite another repository's issue or pull request as `owner/repo#N`. A bare `#N` means one in the
same repository, and the nifeos.org builder links a bare `#N` to nifeos/nife. A bare `#N` in the
record therefore points the wrong way in one of its two renderings, so the record qualifies every
number it cites. The `bare_numbers` section of `script/lint` holds it to that, and
`helpers/bare_numbers.py` says what it exempts.

### Reviewed upstream text goes out unchanged

Text submitted to an outside project goes out exactly as the architect reviewed it. The architect
sees any change before it goes.
