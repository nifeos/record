---
status: NOT-STARTED
raised: 2026-12-13
promoted_from: one-mutation-survivor-model-for-every-crate-and-nife
milestone_dependencies: none
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1324. One mutation survivor model for every crate and nife

Raised 2026-12-13 (UTC) by fork F4 on nifeos/record#609 (the shared build and lint engines leave
nife). The ruling of 2026-12-13 on F4 chose A: nife's ledger engines move to `partsfoundry/crate-workflows`
as a second, opt-in survivor model beside the exempts model, and no verdict changes. The same
ruling gave option B, one survivor model for every crate and nife, its own milestone.
This is that milestone, accepted as written on 2026-12-13 and numbered 1324 at promotion. Name: provisional.

Reuse: the two survivor models themselves, which sit side by side in crate-workflows once A lands.
The one engine takes their code and adds no dependency.

## Where it starts

It starts after A lands: partsfoundry/crate-workflows#187 (the mutation gate engines nife calls at
a pin) and nifeos/nife#4834 (nife calls them at a pin). From then on, crate-workflows carries two
survivor models. A crate judges survivors against its exempts file. nife judges them against its
ledger, through the second model. Each model is complete for its own users, and neither can read
the other's files.

## Why the two differ today

The facts are F4's, read at nife 5501155264 and crate-workflows feb8a2a, and checked again against
both `main` branches on 2026-12-13.

The crate model is `helpers/mutants_gate.py` in crate-workflows. A survivor fails the run unless
the crate's exempts file names it:

```
src/lib.rs: replace | with ^ in ControlLines::to_bits # bit 0 and bit 1 never overlap
src/lib.rs: replace | with ^ in ControlLines::flags (2 mutants) # the flags never overlap
```

- An entry names a file and the mutation text cargo-mutants prints. A count says how many
  survivors it covers, and the gate refuses an entry that matches more or fewer.
- Every entry carries a reason, and an entry that matches no survivor in a full run is stale and
  refused, so the list only shrinks by a diff that says why.
- The gate judges a timeout as a survivor.
- It keeps no ledger, census, snapshots or baseline.
- The workflow caps a shard at 20 minutes, and a cap hit passes when the full run was green. It
  passes `--timeout-multiplier 3` to cargo-mutants.

The nife model is `helpers/mutation_diff_gate.py`, `helpers/mutation_inflow.py`,
`helpers/mutation_survivor_rows.py` and `script/mutation-census` in nife. They judge a survivor
against a triage ledger, `notes/project-metrics/mutation-triage.csv`, of over 200 KB.

- A row's key is crate, function and mutation, with no file or line. One row covers every
  mutant under its key.
- A renames file resolves the crate on both sides of every comparison, so a renamed crate keeps
  its rows. One crate (`driver_process_contract`) keys by its top-level module instead,
  from a list in the code.
- A row's disposition is `equivalent`, `gap` or `killed`. An `equivalent` or `gap` row clears a
  survivor, and a `killed` row never does. An `equivalent` row carries a kind and a `verified` date,
  and a `gap` row names its home: a milestone, a proposal or a `BUGS` section.
- A row expires when its code changes: the diff gate clears a survivor on a changed line only with
  a row that the same pull request added or changed.
- A weekly inflow check blames each new survivor to the commit and pull request that wrote its line.
  Each census commits a survivor snapshot. A carried list that only falls holds the survivors
  with no row. The census records caught, missed, timeout and unviable counts for each
  crate.
- The diff gate judges a timeout as a survivor. The census counts a timeout as a kill, and the
  census-wide row check reads only missed mutants.
- The diff gate caps a shard at 16 minutes, and a cap hit always fails. nife passes no
  `--timeout-multiplier`.
- Six other nife mutation helpers, the kernel census among them, import `mutation_inflow.py` as a
  library.

Calling either engine on the other's files would change verdicts, which is why A keeps both.

## The destination

One survivor model in crate-workflows, called by every crate and by nife at a pin. The shared model
is crate-workflows' own. Where nife differs only by convention, nife converges. crate-workflows
widens only for a capability nife needs, as an option a crate may leave off. This is the rule fork
F5 on nifeos/record#609 (falsification and proving) set on 2026-12-13, and it applies here unchanged.

nife keeps its data and its kernel-specific helpers, as A already leaves them. Only one engine reads
a survivor file.

## What the rule settles

These differences are convention, so nife converges on crate-workflows' form:

- The entry. A crate writes `file: mutation # reason` by hand, and every entry gives its reason.
- The key. An entry names a file and cargo-mutants' mutation text, with an exact count where it
  covers more than one survivor. It replaces nife's key of crate, function and mutation, with one
  row for every mutant under it.
- The stale-entry rule. A full run refuses an entry that matches no survivor.
- The cap and the multiplier. A shard has a 20-minute cap that passes on a green full run, and every
  caller passes `--timeout-multiplier 3`.
- The gate's timeout rule. Both diff gates already judge a timeout as a survivor.

These are capability nife needs and the crate model lacks: the census record, inflow blame,
survivor snapshots, and the carried list of survivors with no row that only falls. crate-workflows
widens for them, off by default for a new crate. A already moves each of them to crate-workflows as
an option.

## Forks a designer settles

These the rule does not decide. Each is a question for the design, and its answer goes to an
architect as a decision. A difference the designer finds to be convention converges with no
question; one that is capability comes back as a widening question.

1. The ledger's extra columns. A `gap` row names its home, and an `equivalent` row carries a kind and
   a `verified` date. Does nife need each as capability, so that the entry grows optional fields, or
   does the reason text carry it?
2. `killed` rows. A `killed` row records a mutant one census caught and never clears a survivor. Is
   it capability the census needs, or history that leaves the survivor file?
3. Row expiry. The diff gate clears a survivor on a changed line only with a row the same pull
   request changed. Is that capability every crate may switch on?
4. Rename resolution. A file key changes when a crate takes a new name. Does the census need a renames
   file to compare across the rename, and where does it live?
5. Module keys. A file key tells two drivers of `driver_process_contract` apart by path. Does that
   retire the `BY_MODULE` list, or does a case remain that needs it?
6. Timeouts in the census. The gate judges a timeout as a survivor, and nife's census counts it as a
   kill. Which does the census option keep?
7. Migration. A tool sorts nife's ledger rows one by one into the shared entry. Which tool, and in
   what order across the repositories? A row that cannot be placed comes back as a widening
   question.

## Done when

- One survivor engine in crate-workflows reads every survivor file, and the second model that A
  added is gone.
- Every crate that runs mutation testing and nife call that engine at a pin, and no repository keeps
  a copy of it.
- Every nife ledger row is placed in the shared entry or answered by a widening ruling.
- At the switch, no gate verdict changes. For each repository, the last full run and a pull
  request's diff run, judged by the old engine and by the new one, pass or fail alike and refuse the
  same survivors.

## Index row

A crate judges a mutation survivor against an exempts file, and nife against a triage ledger with
rename resolution, inflow blame and a census. After the ruling of 2026-12-13 both models live in
crate-workflows. Proposed: converge them on crate-workflows' model, widened only for capability
nife needs, with no verdict changed at the switch.
