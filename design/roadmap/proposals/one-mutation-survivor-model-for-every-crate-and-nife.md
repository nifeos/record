---
status: PROPOSED
raised: 2026-12-13
milestone_dependencies: none
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# One mutation survivor model for every crate and nife

Raised 2026-12-13 (UTC) by fork F4 on nifeos/record#609 (the shared build and lint engines leave
nife). The ruling of 2026-12-13 on F4 chose A: nife's ledger engines move to `partsfoundry/crate-workflows`
as a second, opt-in survivor model beside the exempts model, and no verdict changes. The same
ruling gave option B, one survivor model for every crate and nife, its own proposed milestone.
This is that milestone. Name: provisional.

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

One survivor model in crate-workflows, called by every crate and by nife at a pin. It keeps what
each side relies on:

- the crates' plain `file: mutation # reason` entry, written by hand in a crate with no ledger;
- nife's rows keyed by crate, function and mutation, with the `equivalent`, `gap` and `killed`
  dispositions and the columns beside them;
- rename resolution, so a renamed crate keeps its rows;
- inflow blame, survivor snapshots, the falling-only baseline of survivors with no row, and the
  census record;
- one rule for timeouts, one cap rule and one timeout multiplier.

nife keeps its data and its kernel-specific helpers, as A already leaves them. Only one engine reads
a survivor file.

## Forks a designer settles

These are open. Each is a question for the design, and its answer goes to an architect as a
decision.

1. The file. Is there one format whose simplest line is the crates' exempts entry, or two formats
   read by one engine? How does a stranger with one crate keep writing a line by hand?
2. The key. File and mutation text with an exact count, or crate, function and mutation with one
   row for every mutant under the key? Is the count kept, and what does it mean under the other key?
3. `killed` rows and row expiry. Do they apply to every crate, or only where the ledger is in use?
4. Timeouts. Is a timeout a survivor or a kill, in the gate and in the census alike?
5. The cap and the multiplier. Does a cap hit fail always, or pass on a green full run? Which
   multiplier does every caller get?
6. What is opt-in. Do the census, inflow blame, snapshots and the carried list start on or off for a
   new crate?
7. Renames and module keys. Does a single-crate repository need a renames file? Where does a list
   like `BY_MODULE` live, in the caller's data or in arguments?
8. Migration. Is each crate's exempts file and nife's ledger converted by a tool in one pull request
   each, and in what order across the repositories?

## Done when

- One survivor engine in crate-workflows reads every survivor file, and the second model that A
  added is gone.
- Every crate that runs mutation testing and nife call that engine at a pin, and no repository keeps
  a copy of it.
- At the switch, no gate verdict changes. For each repository, the last full run and a
  pull request's diff run, judged by the old engine and by the new one, pass or fail alike and
  refuse the same survivors.

## Index row

A crate judges a mutation survivor against an exempts file, and nife against a triage ledger with
rename resolution, inflow blame and a census. After the ruling of 2026-12-13 both models live in
crate-workflows. Proposed: converge them on one model that keeps what each side relies on, with no
verdict changed at the switch.
