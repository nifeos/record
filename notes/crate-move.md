# Moving a crate out of nife: the runbook

*Name: provisional.*

This page takes one crate from `crates/<crate>` to a repository of its own, `partsfoundry/<crate>`, and
back into nife as a pinned dependency, then through its soak to publication. Every step names its
command, its expected result and who takes it. A lane is an agent working a
milestone; calef marks a step only the architect takes (it creates something, holds a
credential, or publishes). [Journey 5](../design/journeys/05-crates-released-on-their-own.md) says
why crates leave and in what order, and
[milestone 857 (crates released on their own)](../design/roadmap/0857-crates-released-on-their-own.md)
holds the rulings. The pilot is `jh7110_entropy` of
[milestone 818 (proven JH7110 TRNG logic, released on its own)](../design/roadmap/0818-the-jh7110-entropy-crate-released-on-its-own.md).
`script/crate-move` does the mechanical part.

The rules every step keeps:

- Bottom-up. A crate leaves only when nothing it depends on is still in this tree; a program
  package, as soon as its own crates have left.
- No record of names travels. The move commit deletes every `Name:` block. Git history in this
  tree, with the ratifying pull requests, is the only provenance record; the crate repository
  carries none.
- The crate never mentions nife, in its source, README, docs, manifest or commit messages. A wire
  literal (bytes already on a wire or in built programs, such as an owner string) may keep the
  word on a line that ends `// wire literal`; the lint lists those lines. Prose never names nife.
- The naming gates run in the crate repository, through the shared template
  `partsfoundry/crate-workflows` pinned at a release commit.
- CI runs on GitHub-hosted runners only; a fork's pull request waits for a maintainer's approval before any workflow runs.
- A pin cites a landed commit. nife depends on `partsfoundry/<crate>` by a release tag (`rev` before
  the first tag), with that tag's version stated beside it.

## The dry run

`script/crate-move --dry-run --into <empty dir> <crate>` builds the crate repository's first tree
locally and creates nothing. It copies the crate's tracked files and adds the template's scaffold,
every caller pinned at the newest template release. It deletes the `Name:` blocks, regenerates
each falsification patch over the stripped source for `-p1`, sets `repository` in the manifest and carries the crate's mutation baseline row into `.github/mutants-exempts` as a comment. Then it builds
and tests the copy at its `rust-version`, runs the template's `clippy` job, and runs the template's
cheap checks from that release.
The checks are every helper the release's `check / standalone` job enforces, at ceiling 0 on the
staged tree. A crate that nife's `helpers/template_report_baseline.txt` counts as baseline therefore
fails the dry run until a lane fixes its findings. The dry run reads the list from the release's `check.yml`; a
helper without a runner here fails as `template coverage`. A clean run means a green first
`check / standalone` apart from the shellcheck step and a missing `typos`.
It ends
with the nife-side follow-up: each consumer manifest's new line and every other file that names
the crate.

A lane fixes a finding against the crate itself, in nife: a README section or sentence over the
prose limits, or a mention of nife in the crate's text.
The template takes a finding against the template (see BUGS). The dry run regenerates each
falsification patch, so its hunk headers carry the stripped file's line numbers, and it refuses to
finish when any patch applies at an offset, with fuzz or not at all under `patch -p1 --dry-run -F0`.
It also moves each `Falsification:` line to the head of its
harness's comment, where the template reads it, so those records pass `falsify.py --check`.

## Before the move, in nife

1. The crate stands alone (lane). `script/crate-standalone <crate>` exits 0 with Kani: every harness
   proves on the copy and every falsification patch turns its harness red.
2. Nothing it depends on is still here (lane). The `manifest` step of
   `script/crate-standalone` passes: no path dependency leaves the crate.
3. The text stands alone (lane). `script/crate-move --dry-run --into "$TMPDIR/<crate>-move"
   <crate>` exits 0. Fix each finding in nife, through an ordinary pull request, so the move commit
   stays mechanical.
4. Write the review packet (lane). `script/crate-review-packet <crate>` writes it;
   [the review packages](crate-reviews.md) hold the current ones
   ([clearing one](crate-reviews.md#clearing-a-package)). The architect reads the crate by hand
   once, at its first publish (step 16; ruled 2026-12-10 UTC).

## Creating the repository

5. Post the one-line confirmation (`skills/writing/SKILL.md` in nifeos/agent_workflow, "Asking for a
   ruling"), and create it after the architect confirms (lane). Creating a repository is an outward
   step, so the confirmation is still needed when a ruling already sent the move there ([ruled on
   nifeos/agent_workflow#758 (comment)](https://github.com/nifeos/agent_workflow/pull/758#issuecomment-8114821987)).

   ```sh
   gh repo create partsfoundry/<crate> --public --description "<one line from the manifest>"
   ```

   Expected: `gh repo view partsfoundry/<crate> --json isEmpty --jq .isEmpty` prints `true`.
6. Check that the `partsfoundry-smelter` app covers it (lane). The organization's installation of
   the app covers every repository. The release workflow's tag job authenticates as the app, and the tag ruleset accepts the app as its bypass
   actor. Expected: `gh api orgs/partsfoundry/installations --jq '.installations[] |
   select(.app_slug == "partsfoundry-smelter") | .repository_selection'` prints `all`.
7. Check that the organization secrets reach it (lane). `SMELTER_APP_ID`,
   `SMELTER_PRIVATE_KEY` and `SETTINGS_TOKEN` are visible to every repository of the
   organization, so a new repository needs no grant. Expected: `gh api
   orgs/partsfoundry/actions/secrets --jq '.secrets[] | "\(.name) \(.visibility)"'` prints `all`
   beside each of the three.

## The move

8. Stage from the merged tree (lane). From `main` at the commit the move will cite:

   ```sh
   script/crate-move --dry-run --into "$TMPDIR/<crate>-move" <crate>
   ```

   Expected: exit 0 and `<crate>: clean`. The staged tree has git initialized and every file added, uncommitted. It builds each fuzz target with `cargo +nightly fuzz build` and runs it
   once over its staged seeds, which needs `cargo-fuzz` and nightly. A target moves if it links only
   the crate and its dependencies. The staged fuzz caller sets `public-crash-inputs: true` only
   for a crate without `unsafe`, the weekly fuzzing opt-in the maintainers ruled; any other crate
   gets `false`, and the run says why.
9. Commit and push (lane). The message names the template release and nothing of nife:

   ```sh
   cd "$TMPDIR/<crate>-move"
   git config core.hooksPath .githooks
   git commit -m "Adopt the shared crate workflows at crate-workflows <release>" \
     -m "Co-Authored-By: <model> <noreply@anthropic.com>"
   git remote add origin git@github.com:partsfoundry/<crate>.git
   git push -u origin main
   ```

   Expected: `git ls-remote origin refs/heads/main` prints the local `HEAD`, and the push starts the
   `check` and `proofs` runs on `main`. The repository starts with one root commit; no history travels.
10. Apply the settings (lane, with repository administration). From a checkout of the template
    at the pinned release:

    ```sh
    script/apply-settings partsfoundry/<crate>
    script/check-settings partsfoundry/<crate>
    ```

    Expected: `apply-settings` reports nothing unset, and `check-settings` exits 0. That
    gives both rulesets, the `crates-io` environment with calef as required reviewer, the labels,
    the `crate-maintainers` team, and the fork approval policy for every outside contributor.
11. The first runs are green (lane). End the turn with
    `WAITING partsfoundry/<crate>:<run id>... on check and proofs`. Expected: `gh run list -R
    partsfoundry/<crate> --branch main --limit 4` shows `check` and `proofs` succeeded. A pull request in the
    crate repository fixes a red job, and the maintainer gates and merges it as in nife.

11a. Run the outside review (a fresh lane the maintainer launches, on the most capable model
    available; never the lane that wrote the crate or took part in its extraction). It runs once the
    repository exists and before its first tag or publish. The pass is read-only on the crate
    repository: no push, no pull request, no issue, no tag. It reads the crate's review package
    for the accepted baseline, so it does not raise a settled decision again. It covers:
    - public API and names, against the naming rules;
    - correctness and soundness;
    - proofs and their falsification patches, tests and mutation results;
    - the README and documentation, read as a stranger would;
    - Cargo metadata for publishing, the template pin and the workflow wiring;
    - the `no_std` posture and performance;
    - prior art on crates.io;
    - which checks need real hardware. The pass never claims one done without it.

    Its output is one draft milestone in the roadmap format. Each item carries a priority: P0 blocks any
    publish, P1 comes before the first release, P2 can follow later. Each item gives the finding,
    the evidence, the change, the door (one-way or two-way) and the effort. The milestone also
    carries a prior-art box and acceptance criteria. The maintainer promotes it into the roadmap,
    and a lane addresses its items. Only the one-way doors go to an architect, one at a time,
    each with a recommendation.

    Three safeguards apply. A lane checks every finding against the code before it acts on one,
    since a pass can be wrong, for example about what a CI run shows. The pass marks a claim it
    could not verify as unverified. It reports a possible vulnerability to the maintainer alone and
    leaves it out of the milestone. It never reads fuzz findings, seeds or crash inputs.
    Expected: the draft milestone exists and its P0 items stand closed. The combine review checks
    both for each crate.

## The stranger test and the tag

12. Run the stranger test (a fresh-context agent the maintainer launches, never the move
    lane). It clones the repository and follows the README alone to a build, the tests and the
    proofs; the protocol is [the stranger test](stranger-test.md)'s. The lane records the run as a
    pull request in the crate repository that sets `Last run: <date>` in `docs/stranger-test.md`
    and adds the run's appendix beside it. Expected: `release / gate` stops refusing, since it
    refuses a record that reads `none`.
13. Tag the version (lane). The tag ruleset refuses a hand-made tag, so the release
    workflow makes it, always a pre-release (`0.1.0-pre.1`, then the next `pre.N`) and never the
    version step 18 publishes. The lane dispatches the run once:

    - `check` and `proofs` are green on `main`;
    - a full `mutation.yml` run is green at the release commit;
    - the outside review of step 11a is done;
    - the stranger-test record of step 12 has merged.

    ```sh
    gh workflow run release.yml -R partsfoundry/<crate> -f version=<pre-release> -f dry-run=false
    ```

    Its `gate` refuses the tag while the first, second or fourth fails; the lane checks the
    outside review itself. With the default `publish=false` the run stops after the tag job.
    Expected: `gh api repos/partsfoundry/<crate>/git/ref/tags/v<pre-release>` resolves.

## The nife side

14. Replace the path dependency (lane, one pull request in nife).

    In each consumer manifest the dry run listed, the line becomes

    ```toml
    <crate> = { version = "0.1.0-pre.1", git = "https://github.com/partsfoundry/<crate>", tag = "v0.1.0-pre.1" }
    ```

    keeping any other key the old line carried. `Cargo.lock` records the tag's commit. Remove
    `crates/<crate>` from the workspace members and delete the directory with
    `git rm -r crates/<crate>`. The same pull request reads every
    other file the dry run listed. For the pilot and the FAT crate those are:

    - the `script/verify` table and the Kani reach list in `.github/workflows/kani-reach.yml`;
    - `helpers/trust_boundary_crates.tsv` and `packages/*.package.toml`;
    - the mutation baseline, the `deny.toml` wrappers and `_typos.toml`;
    - the fuzz targets, which the dry run staged in the crate repository's `fuzz/`
      ([milestone 1043 (a moved crate is fuzzed in its own repository)](../design/roadmap/1043-a-moved-crate-is-fuzzed-in-its-own-repository.md)).
      The dry run's last list names each removal:
      - the `[[bin]]` sections of `fuzz/Cargo.toml`, and the crate's dependency line there when no
        remaining target links it;
      - `fuzz/fuzz_targets/<target>.rs`, and the targets' names and fixtures case in `script/fuzz`;
      - `fuzz/seeds/<target>`, the seed scripts and their paragraphs in `fuzz/seeds/README.md`;
      - the targets' sections of `notes/fuzzing/targets.md`.

      Afterwards `script/fuzz --list` names none of them.
    - citations into `crates/<crate>/src`, which repoint to the repository at the tag, by symbol.
    - nothing, for a crate the `std` farm copies into its platform layer (`COPIED_FILES` in
      `xtask/src/farm/copied.rs`, which the dry run lists because it names the package). The farm
      finds each package's directory through `cargo metadata`, so it reads the moved crate from
      Cargo's checkout of the pin, as long as a workspace member still depends on it; with none,
      `cargo xtask std-src` stops and names the missing package. The stamp then hashes the files as
      `<crate>/src/...` instead of `crates/<crate>/src/...`, so the farm rebuilds once.

    The crate's milestone block states the soak's state. Expected: `cargo tree --locked -i <crate>`
    prints the git source at the release tag, `git grep -n 'crates/<crate>' -- '*.toml'` prints nothing,
    `cargo xtask std-src` exits 0, `script/lint` exits 0, and the merge queue lands it.
15. Bump basalt's pin (lane, a separate pull request in `nifeos/basalt`). It cites the landed
    commit as `nifeos/nife@<sha>` and names the nife pull request it waits for.

Dependabot opens a later bump of the pin; the lane that takes it sets `version` to the new tag's.

## The soak's end conditions

Every crate soaks as its own repository before it publishes (ruled 2026-10-17 UTC; §305 (git
dependencies are allowed on `nifeos/*` only, pinned to a landed commit)). The soak ends, with no
duration, when all four conditions hold (condition 5 ruled 2026-11-26 UTC, nifeos/record#48).
Conditions 1 and 5a ended on 2026-12-26 (UTC): nife no longer has to build against a version of a
crate before that version publishes, for first publishes and updates alike
([nifeos/measured_boot#18 (comment)](https://github.com/nifeos/measured_boot/pull/18#issuecomment-8100363184)).
Condition 5 has two checks, 5b and 5c, and does not read `weekly / semver`, which succeeds
whatever it finds.

| condition | check | who |
|---|---|---|
| 2. the template's weekly run is green | `gh run list -R partsfoundry/<crate> --workflow weekly.yml --limit 1 --json conclusion` prints `success`; `gh workflow run weekly.yml -R partsfoundry/<crate>` starts one early | lane |
| 3. a release dry run is green | `gh workflow run release.yml -R partsfoundry/<crate> -f version=<manifest version> -f dry-run=true`, then that run's `gate` succeeds and it creates no tag | lane |
| 4. the stranger test builds and proves the crate from its README alone | `grep '^Last run:' docs/stranger-test.md` in the crate repository prints a date, with that run's appendix beside it | step 12 |
| 5b. `cargo-semver-checks` finds no break from the pre-release tag under judgment, `v<version>`, to `main` | `cargo semver-checks --baseline-rev v<version> --release-type minor` passes a nonzero count; a pre-release without `--release-type` skips every check | lane |
| 5c. no open issue, milestone or BUGS entry proposes a break | read the crate's open issues, `gh search issues --owner nifeos --owner partsfoundry --state open <crate>`, its `BUGS` and each unbuilt milestone naming it | lane |

## Publication and consumption by version

Each publication waits for its soak and its turn in the ruled order, and a contract crate never
publishes.

16. Read the crate and allow the publication (calef approves; a lane writes the line). The crate joins
    `crates/publish-allowlist.txt` in nife, and a pull request in the crate repository removes
    `publish = false` and `allow-unpublished: true`; badges wait for step 20.
17. The first-publish token (calef). crates.io binds a trusted publisher only to a crate that
    exists, so 0.1.0 publishes with `CRATES_IO_FIRST_PUBLISH_TOKEN` on the repository's
    `crates-io` environment: a token limited to the crate's name, with the `publish-new` and
    `change-owners` scopes, expiring in one day.
18. Publish (lane; calef approves the deployment). The lane checks that the crate is ready:

    - `check`, `proofs` and a full `mutation.yml` run are green at the release commit on `main`,
      and a version or changelog change needs a new mutation run;
    - the manifest no longer says `publish = false`, and the crate is on nife's
      `crates/publish-allowlist.txt` (step 16);
    - for a first publish, `cargo search <crate> --limit 1` lists no crate of that exact name, and
      `gh secret list -R partsfoundry/<crate> --env crates-io` lists
      `CRATES_IO_FIRST_PUBLISH_TOKEN` (step 17);
    - `gh api repos/partsfoundry/<crate>/environments/crates-io` resolves.

    Then it dispatches the run and gives calef its link:

    ```sh
    gh workflow run release.yml -R partsfoundry/<crate> -f version=<version> -f dry-run=false -f publish=true
    ```

    The `publish` job waits for calef to approve the `crates-io` deployment, a gate GitHub enforces.
    With `publish=false` (the default) the run tags without publishing, and that tag cannot be
    re-dispatched. Expected: `cargo search <crate> --limit 1` shows the version.
19. Owners, trusted publisher, token. The first publish adds every owner in the template's
    `helpers/crates-io-owners.txt`. calef then adds a trusted publisher on crates.io for
    `partsfoundry/<crate>`, workflow `release.yml`, environment `crates-io`, and ticks "Require
    trusted publishing for all new versions"; crates.io calls that interface experimental. Once
    `cargo search <crate> --limit 1` shows the version, the lane deletes the token (no workflow
    credential can):
    `gh secret delete CRATES_IO_FIRST_PUBLISH_TOKEN -R partsfoundry/<crate> --env crates-io`.
20. nife consumes the release (lane). A crate pull request runs `readme_badges.py
    --add-published`, and the weekly badges job fails until it merges. Each consumer line becomes
    `<crate> = "<version>"`, and a lint fails any `[patch]` on `main`. Expected: `cargo tree
    --locked -i <crate>` resolves from crates.io and `Cargo.lock` records the checksum. The
    milestone's exit holds.

## What calef does

calef confirms the repository's creation at step 5, approves step 16, sets the token of step 17,
approves the `crates-io` deployment of step 18 and takes step 19. Every other step is a lane's.

## BUGS

- The template's orphan check misreads modules declared in `foo.rs`. A `mod tests;` in
  `src/foo.rs` resolves to `src/foo/tests.rs`, and the check looks for `src/tests.rs`. It reports
  35 false orphans in `file_allocation_table`, so `check / standalone` would fail its first run.
- The template's scaffold mentions nife, in the commit hook, `rustfmt.toml`, `deny.toml` and
  `docs/stranger-test.md`, and its pull request template names the architect. Every crate
  repository inherits those lines.
- The mutation baseline travels as counts only (caught, missed, timeout, unviable), with no
  locations. The dry run copies the crate's row into the staged `.github/mutants-exempts` as a
  comment, and the follow-up list says to delete it. The template's gate wants one
  `<file>:<line> # <reason>` line per surviving mutant, so the lines cannot be
  written mechanically. The first `weekly / mutation` run fails on each survivor and names it; the move
  lane lists them in one pull request.
- The dry run's nife check passes a nife identifier joined by an underscore. Read `helpers/lint_externalized_crates.py`'s count for the crate as well.
