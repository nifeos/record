# What nife does at each extraction

An appendix of [milestone 857 (crates released on their own)](../0857-crates-released-on-their-own.md).
None of it is built yet. Each item is built with the first extraction, milestone 813 (a proven FAT crate,
released on its own), and every later extraction runs the same list.

## Before the first extraction

- The lint that fails a `[patch]` reaching `main` exists. Fork 2 ruled it; nothing builds it yet,
  and the first extraction is the first moment a `[patch]` can be committed by mistake.
- The tree-wide citation lint accepts a citation into a crate repository at a tag, by symbol, in
  the form §277 (cite a heading or a symbol, never a line number) allows. Until it does, repointing
  the citations below fails `script/lint`.
- Ratify the crate's name (Fork 5) and every name a stranger meets in it (ruled 2026-10-25 UTC). This tree keeps no record of a third-party crate's names (ruled
  2026-10-26 UTC), so the `Name:` blocks in the crate's source are the record until it breaks
  out. Ratification is a pull request: its body carries the table `python3 helpers/name_release.py
  --draft <crate>` prints, and it sets each block to `ratified <date> (#PR)`. Then
  `script/crate-standalone` exits 0, and the change that breaks the crate out strips the blocks
  from the outgoing copy.

## At each extraction

- The architect's hand code review (condition 4 of §247 (the split begins with basalt holding nife))
  does not gate the extraction. A lane posts the one-line confirmation and creates the repository
  after the architect confirms ([the crate move runbook](../../../notes/crate-move.md#creating-the-repository), step 5).
  The review and the architect's approval of the publish come at the crate's first publish (ruled
  2026-12-10 UTC).
- The path dependency becomes a git dependency, `{ version, git, tag }`, where `tag` is the
  crate's first release tag and `version` is the version that tag's manifest carries, as the main
  page rules. While the crate has no release tag the pin is by `rev` to its landed commit.
  `crates/<name>` is deleted in the same pull request. The line becomes a plain version
  requirement, with its checksum in `Cargo.lock` (Fork 2), only in a later pull request, after the
  crate's first publication.
- The proofs, the falsification sweep and the coverage floor stop covering that code in nife. From
  then on Fork 4's release gate in the crate repository is relied on, and nife checks only that its
  pin names a tag that gate made. Where the fuzz targets go is a
  [milestone 1043 (a moved crate fuzzed in its own repository)](../1043-a-moved-crate-is-fuzzed-in-its-own-repository.md).
- Falsification records that patch the crate move with it, rewritten from `-p3` to `-p1`.
- Citations into `crates/<name>/src` repoint to the crate repository at the pinned tag, by symbol.
- The dependency rule of the architect-label workflow fires on the pull request that adds the git
  dependency, and is left to fire; that pull request is the ruling that nife depends on the crate
  repository.
- `cargo-deny` applies to the crate as to any dependency.
- The crate's README states a hardware run only by naming a version that has one: nife built at the
  pin that names the version, booted on the board by its public procedure, with the device's own
  success line read. It names the version and the board class, never a date, a person or an
  earlier name, and a later release leaves the sentence alone. A run gates that sentence and never
  a publication, so a release with no run makes no hardware claim. Milestone 1035 (a crate names
  the version that ran on hardware) holds the definition.
- For a crate whose repository stays in nifeos, a person holding an `admin:org` token runs
  `script/grant-org-secrets <crate>`, which adds the new repository to the selected-repositories
  list of the organization secrets `SMELTER_PRIVATE_KEY` and `SETTINGS_TOKEN` and checks that each
  list names it. `SMELTER_APP_ID` is open to every repository and needs no grant.
  `SMELTER_PRIVATE_KEY` and `SETTINGS_TOKEN` use the visibility "selected repositories", never "all
  repositories" (ruled 2026-11-01 UTC): the key bypasses the crate tag rulesets, so it stays out of
  nife and basalt, where lanes push branches. If the script stops because either has another
  visibility, an organization owner corrects it first. No agent handles the key value; the grant
  moves only the list. Do it before the first release tag job runs, since that job cannot
  authenticate without it. A lane never takes this step. A crate in partsfoundry needs no grant
  ([step 7 of the move](../../../notes/crate-move.md#creating-the-repository)).
- The name leaves `script/names`, which tracks names in this tree, and no record of it is kept.

## What the metrics do

nife treats a released crate as an external dependency (calef's preference), so the tree's code
charts drop at each extraction. The drop is real and is not a regression. Two things keep it from
reading as one:

- `script/metrics` adds the milestone 623 (a bullet under the chart explains a cliff) week-note
  bullet itself when a `crates/<name>` directory
  disappears and `Cargo.lock` gains that name from a `nifeos` git source in the same week.
- Prose that quotes tree totals says the figure counts the nife tree: `notes/how-this-is-built.md`,
  and the agent instructions' "two hundred thousand lines".
