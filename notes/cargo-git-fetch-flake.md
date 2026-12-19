# A cargo git fetch that fails on the network

*Name: provisional, minted 2026-11-28 (UTC) by lane/cargo-git-fetch-flake.*

A CI job can fail before it builds or proves anything, because cargo could not fetch one of the
tree's git dependencies from GitHub: the `partsfoundry/*` and `nifeos/*` crates, §305 (git
dependencies are allowed on `nifeos/*` and `partsfoundry/*` only). This note holds the cases, why a
rerun cures them, what the known-flakes signatures match, and which fetches retry. Every date is
UTC.

## The cases

Merge-group run 46193294277 (nife#4188, 2026-11-28) failed `prove the kernel on aarch64` in
`script/verify --only kernel` four seconds into the step. Kani's `cargo metadata` stopped while
cloning `partsfoundry/jh7110_entropy`, and the error chain ends:

```
failed to clone into: /home/runner/.cargo/git/db/jh7110_entropy-696a49099928163e
revision eac91efd0381cc4cd7556a53e512bcfb2eeaaf17 not found
network failure seems to have happened
if a proxy or similar is necessary `net.git-fetch-with-cli` may help here
SSL error: unknown error; class=Ssl (16)
```

No proof ran. The other failed job was the aggregate `verify (Kani proofs)`, which fails whenever a
proving job does. The pin is sound: the six `prove` shards, the riscv64 kernel job and every
`re-falsify` job of the run fetched the same rev and passed.

The tree's own cargo fails differently, because it fetches through the git CLI. Merge-group runs
45254870564 (2026-11-23) and 45297160443 (2026-11-24) each lost a `ci.yml` job to one line from git:
`fatal: unable to access 'https://github.com/nifeos/address_space_layout/': Failed to connect to
github.com port 443 after 132788 ms`.

Those are the three network failures among the 60 failed merge-group runs from 2026-11-16 to
2026-11-28, of every workflow.

## Why a rerun cures it

Nothing the job writes survives into a later attempt. A merge group saves no rust-cache entry (the
rust-cache step of `nifeos/nife:.github/workflows/verify.yml`), so a rerun fetches the same pinned
rev from scratch. A TLS or connect failure talking to GitHub says nothing about the tree.

## What the signatures match, and what they do not

`nifeos/nife:helpers/known-flakes.tsv` lists two, one per fetch path:

- `cargo-git-fetch-libgit2` is the line `network failure seems to have happened`, alone after the
  log's timestamp. Cargo prints it only in a git source, and only when libgit2's error is
  network-class (Net, Ssl, Ssh, Http, Submodule or FetchHead).
- `cargo-git-fetch-cli` is git's `fatal: unable to access '<url>': <reason>`, where the URL is a
  `partsfoundry/*` or `nifeos/*` repository and the reason names TLS, DNS, a connect, a reset or
  an empty reply. A line from actions/checkout begins `##[error]fatal:`, so it never matches.

Over the 60 runs, the libgit2 line matches 46193294277 alone. The CLI line matches neither 2026-11-23
nor 2026-11-24 run as logged, because no lockfile names `nifeos/address_space_layout` since that
crate moved to partsfoundry; with the URL rewritten, both match. Neither line matches these, and each
was a real failure:

- A real proof failure: run 44676110026 has two `VERIFICATION:- FAILED` harnesses.
- A pin left at a `nifeos/` URL after its crate moved (runs 45521949525, 45522711300 and 45526052286,
  2026-11-25). Git asks for a username, `fatal: could not read Username`.
- A 403 from GitHub (run 44989528400, 2026-11-22).
- A checkout of `nifeos/nife` that could not reach `github.com`. That is a different flake, and
  the `##[error]` before git's `fatal:` keeps it out.

Neither line names a job, because every job that runs cargo fetches the same dependencies and a
rerun cures the failure in any of them.

`nifeos/nife:helpers/arm.sh` matches them against the failed, cancelled or timed-out steps of
every failed job in the group's merge-group runs, whether or not the run itself has ended. The
queue cancels a group when it removes the entry, so the run that holds the failed job is usually
`cancelled`.

## Which fetches retry

Cargo retries only errors it judges spurious, `net.retry` times (default 3; `CARGO_NET_RETRY` sets
it). Two cargos fetch in CI, and they differ.

`cargo kani` runs the cargo of Kani's own nightly (cargo 514c56dd7, 2026-08-19). Through libgit2 it
counts only the Net, Os, Zlib and Http classes as spurious, so it gave up on the Ssl error at once,
and the log has no `spurious network error` warning. Through the git CLI it counts every failed
fetch as spurious. `nifeos/nife:.cargo/config.toml` sets `net.git-fetch-with-cli`, so Kani's cargo
takes the CLI path. Measured against `kernel/` with a fresh `CARGO_HOME` and a `git` that fails every
fetch: four attempts, and none through the CLI without the setting.

The tree's cargo (the 2026-11-26 nightly, cargo ae8f06eb4) uses the git CLI by default when it finds
git. It leaves the retry of a failed `git fetch` to git once git is 2.54 or newer, and git
retries only HTTP 429 (`http.maxRetries`, default 0). The runners carry git 2.56, so no job that runs
this cargo retries a failed fetch. Measured the same way with git 2.54: one attempt.

## BUGS

- A fetch by the tree's own cargo is never retried on a runner, so each such failure costs a
  merge-queue rerun. A retry would have to come from git (no setting covers a TLS or connect error)
  or from a step that runs `cargo fetch` again on failure before a job's first cargo command, in each
  workflow that builds.
- Kani's cargo outside the workspace does not read `.cargo/config.toml`, so a standalone crate check
  still fetches through libgit2 and does not retry a TLS error.
