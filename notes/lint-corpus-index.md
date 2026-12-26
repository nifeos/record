# A shared corpus index for the text gates: what was measured, and what was built

*Name: provisional, minted 2026-10-31 (UTC) by lane lane/980-corpus-index-note. Milestone 980
(script/lint stops paying per-item costs), part 5. Built in nifeos/nife#5358: the index this note
proposes exists as `helpers/lint_index.py`.*

Milestone 980 proposed one helper that lists the tracked files, their text and their hashes once
per run, so the text gates read it instead of each walking the tree. It estimated 10 to 15 seconds.
This note measures the premise, finds it half true, and records the shape that landed, which
keeps the saving. No verdict changes in either shape.

## What the measurement says

On 2026-10-31 (UTC), before the index was built, twelve text gates in `script/lint` read the corpus:
the prose ratchet, `house_style.py`, `history_ratchet.py`, `cap_abbreviation.py`, `unit_symbols.py`,
`line_citations.py`, the comment-block and module-block ratchets, `file_length_ratchet.py`,
`parent_index.py`, `name_checks.py` and `packages.py`. Each ran alone with `open` counted, on a Linux
host while other lanes ran. Four of these no longer exist under nife's `helpers/`:
`cap_abbreviation.py`, `unit_symbols.py`, `comment_block_ratchet.py` and `file_length_ratchet.py`.

| gate (`--check`) | files opened | opened twice or more | user CPU (s) |
|---|---:|---:|---:|
| `name_checks.py` | 2,764 | 2,609 | 12.6 |
| `prose_ratchet.py` | 2,992 | 1,080 | 11.4 |
| `comment_block_ratchet.py` | 1,384 | 262 | 6.0 |
| `house_style.py` | 5,447 | 2 | 5.2 |
| `cap_abbreviation.py` | 1,353 | 0 | 3.9 |
| `unit_symbols.py` | 1,353 | 0 | 3.8 |
| `history_ratchet.py` | 2,745 | 1 | 3.7 |
| `line_citations.py` | 5,012 | 2 | 2.7 |
| `module_block_ratchet.py` | 2,651 | 1,236 | 2.6 |
| `parent_index.py` | 1,384 | 0 | 1.1 |
| `file_length_ratchet.py` | 1,384 | 0 | 0.1 |

The gates add up to about 53 seconds of CPU. Two facts matter for the design.

1. Reading is cheap. `git ls-files -s` lists 6,325 entries with their blob hashes in 0.01 seconds.
   Reading all 4,493 Markdown and Rust files, 42 MB, takes 0.13 seconds with a warm page cache.
   `file_length_ratchet.py` opens 1,384 files and costs 0.1 seconds. The cost of a gate is what it
   does with the text: lexing Rust, splitting sentences, counting passives, matching patterns.
2. Sharing text cannot cross a section boundary. `helpers/lint-sections.sh` runs each section in a
   fresh `sh`, and each gate is its own Python process. A list held in memory by one helper is gone
   when the next starts. A per-run index therefore needs either one process for all gates or a file
   on disk, and a file on disk is a cache.

So an index of text and hashes saves roughly the 0.13 seconds times twelve, under two seconds. The
10 to 15 second estimate does not hold for that shape. It holds only for an index of derived data.

## The shape built: derived data, keyed by content hash

The index keeps a small cache of what gates compute from a file, keyed by the text the gate read
and the version of the code that computed it. A gate asks the cache for a file's derived record,
computes it on a miss and writes it back. It then applies its rule to the records, as it does
today.

The cache stores facts about a file and never a verdict. Whether a gate passes is decided every
run from the records and the gate's own rule. That keeps the property the cost note insists on: the
same tree gets the same answer with a warm cache, a cold one or none.

The index holds three kinds of record, one deriver each:

- Stripped Rust (`rust-strip`). `name_crossings.strip` output per file, for `name_checks.py`.
- Rust identifiers (`rust-identifiers`). The identifier scan that `cap` and `unit` share.
- Citation facts (`citations`). The per-file hits that `line_citations.py` computes.

It holds no prose measures and no spelling or imperial-unit counts, because those gates are vendored
helpers ("The gates on it", below).

### The key

A record's key is `(text hash, deriver id)`, with a `variant` prefix where the deriver's result also
depends on an input besides the text, such as the file suffix that `line_citations.py` reads. The
key departs from the proposal on purpose: the text hash is the SHA-256 of the text the gate hands
the deriver, not the blob hash from `git ls-files -s`. A key taken from git comes from a different
moment than the text read, so a file saved during a run could store the new text's facts under the
old text's key, and later runs would trust them. Keying on the input itself makes that unrepresentable,
and needs no git call, no unstaged or untracked case and no symbolic link case. Hashing the corpus
costs about 0.1 CPU seconds (measured: 2,179 files, 28.7 million characters, 0.11 s).

The deriver id is a SHA-256 over `sys.version` and the bytes of every source file that holds
deriving code, each preceded by its length. Each deriver names its own module file and each
vendored or shared file its functions call. `deriver()` reads and hashes them when it runs,
which is at import for the module constants. A key over whole files makes some misses
that were not needed. One gap is left: a deriver file saved between Python loading it and
`deriver()` hashing it stores the old code's facts under the new id.

### Where it lives and how it fails

The store lives at `${NIFE_LINT_INDEX:-<root>/target/lint-index}/<name>.json`, one file per deriver,
where `<root>` is the parent of the directory holding `lint_index.py`. A worktree has its own, so
lanes never write the same file. `Deriver.commit()` writes exactly the records the process looked
up, so it prunes records for text no longer read, and writes a temporary file, then renames it
over the store. A record that fails to parse is a miss. Deleting the directory is always safe, and
a gate prints `lint-index: <name>: <hits> hit, <computed> computed` on every run, counts distinct
keys, and never counts a key computed in that process as a hit. A failure to open, parse or write the
store is a miss or one warning, never a changed exit or verdict. A record's own shape is not checked,
so a damaged store that still parses and carries the right deriver id can make a gate raise.
Deleting the directory clears it.

## The gates on it

Four gates read the index. nifeos/nife#4837 had moved file length, and nifeos/nife#4861 the prose
measures, comment-block caps, spelling and imperial units, to `vendor/crate-workflows/helpers/`,
which cannot call a nife cache. The text gates `history_ratchet.py`, `module_block_ratchet.py`,
`parent_index.py` and `packages.py` are still nife's, and do not read the index. The four that do:

- `helpers/name_checks.py --check` uses the `rust-strip` deriver through
  `name_crossings.cached_strip`, and its `load` opens each file once.
- `helpers/vendored_name_gates.py cap --check` and `unit --check` use the `rust-identifiers`
  deriver through `cached_identifiers`, and pass it as the census reader.
- `helpers/line_citations.py --check` uses the `citations` deriver, with `variant` `md` for a
  Markdown path and `other` for any other.

`helpers/prose_ratchet.py` does not change: `--appendices` opens three documents seven times in
about 0.2 CPU seconds and `--classes` opens none. `enclosers` in `helpers/name_crossings.py` stays
computed because reading its cached record costs more than building it. All four moved gates
matched the base tree's standard output with the `lint-index:` lines removed and its exit code,
cold and warm. The cache stores facts and never a verdict.

## Prior art and where nife differs

- ccache and sccache key compiler output by a hash of the input and the compiler. They cache an
  artifact, as this index caches a record, and they share the rule that the key must contain
  everything the output depends on.
- Bazel's action cache and Gradle's build cache key by inputs and tool version, and trust the
  result. nife has a stricter need: a gate is evidence, so the cache must not carry a verdict.
- ruff and eslint `--cache` store per-file lint results keyed by modification time, size and
  configuration. A stale key can hide a finding. nife keys on content and stores facts, which costs
  a hash lookup per file and removes that failure.
- pre-commit runs hooks on changed files only. The cost note rejected that for nife, because it
  changes what lint refuses. A cache of facts runs every gate over every file and changes nothing
  but the work.
- git's untracked cache and commit-graph are the same idea inside git: derived data, keyed by
  content, safe to delete.

Where nife differs: lanes run many cold worktrees, CI starts cold every time, and the gates are
shell sections that share no process. The first two limit the gain. A new worktree pays full price
once. CI sees no gain unless a job restores the directory, which would be a separate decision about
CI caching and is not proposed here.

## A concrete example

For the naming check, which reads 1,369 Rust files:

1. It reads each file's text and hashes it.
2. It looks up the `rust-strip` key for each file's text.
3. It computes the records on a miss and writes them back, then applies its rule to every file.

A warm run finds every key a hit. The first run in a fresh worktree pays the full price plus the
writes, and each later run pays only the hashing, the lookups and the changed files. The rule still
covers every file, so a regression in an untouched file still fails.

## What this saves, honestly

The measured saving of the four gates and of the `--no-cargo` total is in the milestone 980 block
([design/roadmap/0980-lint-stops-paying-per-item-costs.md](../design/roadmap/0980-lint-stops-paying-per-item-costs.md)).
The note's earlier estimate of 30 to 40 seconds for a rerun of the text gates does not hold,
because the prose, comment-block and spelling gates it counted are now vendored helpers that
cannot call a nife cache. Reruns are the common case: the cost note counted 61 full and 39
`--no-cargo` runs for 16 lanes in one evening, and 74 failures. A cold run saves nothing.

Two cheaper changes sit under the index and need no cache. `name_checks.py`'s `load` opens each
file once. `prose_ratchet.py` did not change because the modes lint runs open only three documents.
The per-file tables that `Reach` and `survey` compute in the naming gates are not shared.

## Risks

- A stale record hides a finding. The key holds content and deriver source, which is the whole
  defense. A deriver that reads something else (a config file, another document) must put that in
  its key, or stay out of the cache. A baseline is an input to a verdict and never to a record.
- A deriver edit that the source hash misses, such as a change in a helper it calls. The
  mitigation is that each deriver names every file its deriving code reads and hashes it whole, so
  an edit to any of them changes the id and makes its records misses. Lint runs no sampled
  recompute, because the key names every input.
- The cache grows. `Deriver.commit()` writes only the records the run looked up, so it prunes
  records for text the run did not read.
- Cargo and git state. None of this touches cargo sections or the tree.

## What was built

The build order landed in nifeos/nife#5358:

1. Read each file once in `name_checks.py`'s `load`; its `virtio` check still opens the Rust
   files again. `prose_ratchet.py` did not change. No cache.
2. Added `helpers/lint_index.py` with `Deriver.lookup`, `commit`, `report`, the key rule, atomic
   writes and pruning, and `python3 helpers/lint_index.py --selftest` run by `script/lint`.
3. Instead of one gate, four gates moved onto it: stripped Rust for
   `name_checks.py`, the identifier scan behind `cap` and `unit`, and `line_citations.py`. The
   prose measures and the spelling and imperial-unit counts moved to vendored crate-workflows
   helpers, which cannot call a nife cache.
4. `enclosers` stayed computed; the gates section above gives the reason.

## Answers to the questions raised

- A worktree-local cache under `target/` was acceptable, and the store lives at
  `${NIFE_LINT_INDEX:-<root>/target/lint-index}/<name>.json`.
- CI does not restore the directory, so a cold CI run sees no gain.
- Each gate prints its hit and miss counts on every run.
