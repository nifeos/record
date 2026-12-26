# The documentation standard is FreeBSD's

*Appendix to `nifeos/nife:AGENTS.md`, which carries the rules: task-oriented, in-tree, real
`EXAMPLES`, an honest `BUGS` section beside the feature. This file carries why that standard was
chosen and what each of its four parts buys. It is the home of the one-home rule, the length a new
decision aims for, the rules for public text and the rules a review applies, below. Moved here
2026-09-23 (UTC), unchanged in substance.*

The standard to aim at is FreeBSD's (ruled 2026-07-30 UTC): the Handbook and the man pages, which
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

## A new decision aims for 1,000 words

A new decision's main file aims for 1,000 words or fewer, and evidence a reader still needs goes to its appendix (ruled 2026-12-26 UTC).
[§212 (a prose budget)](../decisions/0212-a-prose-budget-for-every-document.md) holds the
3,000-word cap on each file.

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
the choice, even where an older `CONTRIBUTING` file or pull request template still asks for it. That half's home is "Pull requests and comments an agent writes" in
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

## Rules a review applies

A review of a pull request in the nifeos and partsfoundry repositories holds the change to these
rules, beside the rules for public text above and [the naming rules](../naming.md). A sixth, that
a review never asks a contributor to disclose AI use, is "AI attribution" above.

### A crate serves strangers

A review judges a library crate in the partsfoundry organization by what makes it the best crate in
its class, never by what nife or any one user needs (ruled 2026-12-07 UTC). A review compares the
interface with the strongest crates on crates.io that do the same job, and names them. [Milestone
1129 (each crate's interface against the best in its space)](../roadmap/1129-crate-interfaces-best-in-class.md)
holds that comparison for each crate. "A crate stands alone" above is the other half: the crate
does not mention nife.

### Decoded input has accessors, not public fields

A struct that a crate decodes from bytes it reads (a register, a file, a table a device hands over)
keeps its fields private and gives one accessor for each value. D5 of
[milestone 1211 (the pci_configuration_space release review)](../roadmap/1211-pci-configuration-space-release-review.md)
and D3 of [milestone 1210 (the static_elf release review)](../roadmap/1210-static-elf-release-review.md)
ruled it on 2026-12-07 (UTC).
A decoded format grows and reinterprets its values. A private field can become public in a later
release, and a public one cannot become private without a break. A struct a crate builds from its
own fixed tables is not decoded input, and its ruling says what it exposes, as D9 of
[milestone 1212 (the jh7110_clock_and_reset release review)](../roadmap/1212-jh7110-clock-and-reset-release-review.md)
does.

### A close call takes the stricter option

When two options are otherwise close (refuse or tolerate, an error or a clamp, a narrow grant or a
wide one), the stricter one wins (ruled 2026-11-01 UTC). Loosening later is compatible.
Tightening is a break in a published crate. In an unpublished crate it is a break only when it stops
correct code from compiling or working ("A break needs an architect", below). The rule settles a
close call only: it never drops a capability that the best crate in the class offers.

### A break needs an architect

This rule starts at a crate's first tag, and a pre-release tag counts. It starts earlier when
another repository pins the crate first (ruled 2026-12-25 UTC). From then on, a change that breaks
the interface waits for an architect under the `needs-architect` label, which
[§88 (`needs-architect` as a required check)](../decisions/0088-needs-architect-as-a-check.md)
makes a required check. An agent releases the hold on a break that a ruling of the architect names
exactly, on the evidence
[§88's amendment of 2026-12-25](../decisions/0088-needs-architect-as-a-check.md#amendment-2026-12-25-two-holds-an-agent-may-release)
names. Before the first tag or pin, a break waits for nobody, because nobody has built on the
interface ([the ruling](https://github.com/partsfoundry/pci_bus_resource_allocator/pull/8#issuecomment-8055522615)).
The crate's public names and its first release still wait for an architect.

While a crate stays unpublished, a change that only makes it refuse damaged or mistaken input is
a fix and not a break. The crate's owner may merge it without waiting for the architect (ruled
2026-12-25 UTC, [the ruling](https://github.com/nifeos/measured_boot/pull/13#issuecomment-8074657058)).
"Unpublished" means no version on crates.io, so a tag or another repository's pin does not end the
exemption. A change that stops correct code from compiling or working is still a break.

For a contract crate, the hold covers a change of wire identity only
([milestone 1017 (the contract crates leave in this order), question 3](../roadmap/1017-the-contract-crates-leave-in-this-order/questions.md)).

The crate template adds the label itself when `cargo-semver-checks`
reports a break ([milestone 887 (crate repositories share one CI template)](../roadmap/0887-crate-repositories-share-one-ci-template.md)).
The tool compares with the newest tag, or else with the last published version. A pinned crate that
has neither gets no label from the template, so whoever opens or reviews the pull request adds it.
A review says whether a form that does not break exists.

### Every `unsafe` carries a safety argument

Every `unsafe` block, `unsafe fn` and `unsafe impl` carries a safety argument that names each
precondition and what upholds it: the caller, a check, or a type. In first-party Rust the argument
is a `// SAFETY:` comment ("Comments" in
[nife's `AGENTS.md`](https://github.com/nifeos/nife/blob/main/AGENTS.md#comments)), and rule 6 of
"The rules that hold the codebase together" there holds every dependency to the same bar.
