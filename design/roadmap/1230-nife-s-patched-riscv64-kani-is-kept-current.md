---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: none
decision_dependencies: 218
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1230. nife's patched riscv64 Kani is kept current

*(The number, title and slug are provisional. The branch that wrote this block is
`milestone/1230-nife-s-patched-riscv64-kani-is-kept-current`.)*

Raised 2026-12-04 (UTC). nife proves its kernel with two Kani builds, and nothing moves the
second one. At nifeos/nife@94fb8c082e:

- `.kani-version` pins stock Kani 0.68.0, which is crates.io's newest stable `kani-verifier`.
  `script/kani-bump` and the `propose-kani` job in `.github/workflows/toolchain-bump.yml` propose
  each newer stock release by pull request, milestone 795 (pin stock Kani to a version, bumped
  deliberately like the nightly).
- The riscv64 `kernel` row runs a patched Kani instead: `script/verify-riscv64` applies
  `patches/kani-0.67.0-riscv64-target.patch` to the release tag and builds it, with the target read
  from `KANI_TARGET`. Milestone 589 (Kani can prove riscv64 from the hosts we already have) built
  it. `script/kani-bump` says it does not touch this row, and nothing else moves it. The patch last
  changed on 2026-10-03, and it is one release behind stock.
- The `prove the kernel on riscv64` job in `.github/workflows/verify.yml` caches that build under a
  key made of the patch's file name and the hash of the patch and of `script/verify-riscv64`.

§218 (Kani for riscv64) now has nife build that Kani from a pinned commit on the `riscv64-target`
branch of nifeos/kani, which carries model-checking/kani#4913, "Add an unstable --target option
and a riscv64 machine model". The upstream pull request stays on calef/kani, and nifeos/kani's
branch follows it. Both branches stand at 9d8eb5997c today, and that commit has the `kani-0.68.0`
tag as an ancestor. #4913 selects the target with `--target <triple> -Z unstable-options` at run
time and `cargo build-dev --lib-target <triple>` at build time, which keeps one sysroot per target
under `targets/<triple>/lib`.

## What it builds

1. **Build the pinned commit.** `script/verify-riscv64` clones nifeos/kani at the commit named in
   one pin file, `.kani-riscv64`, and builds it with `cargo build-dev --lib-target
   riscv64gc-unknown-linux-gnu`. It proves with `--target riscv64gc-unknown-linux-gnu -Z
   unstable-options`, and it keeps its check that the output lands under
   `target/kani/riscv64gc-unknown-linux-gnu`. `KANI_TARGET` goes. The patch file and its entry in
   `patches/README.md` go. The riscv64 job's cache key follows the pin file, so a moved pin
   rebuilds and nothing else does.
2. **A version check that fails loudly.** The pinned commit must contain the stock
   `kani-<.kani-version>` tag as an ancestor. Otherwise the check fails, unless a dated exception in
   the pin file says why, one line of the form `# Behind stock since <YYYY-MM-DD> (UTC): <why>.`
   `script/lint` runs it. A stock bump's pull request goes red on it until the pin reaches a commit
   that holds the new tag, or a person writes the exception. Today's pin passes with no exception.
3. **The scheduled job.** It fast-forwards nifeos/kani's `riscv64-target` to calef/kani's head and
   goes red on a non-fast-forward, so a rewritten upstream branch stops it instead of overwriting
   the mirror. It then writes the new head into the pin file and opens or updates one pin pull
   request in nife, on a fixed branch. That pull request's own `verify` run builds and proves the
   new pin. If that run's riscv64 build or proof fails, the next run marks the pull request a draft
   titled for the breakage, the pattern `toolchain-bump.yml` already uses when the `std` overlay
   does not build. The job's identity needs write access to nifeos/kani.

The end state is no pin at all. When #4913 ships in a Kani release and `.kani-version` reaches it,
nife deletes the pin file, `script/verify-riscv64` builds stock Kani, and the check and the job go
with it.

## Scope

The riscv64 row only. How `script/kani-bump` chooses the stock version, and how `script/kani-install`
installs stock Kani, stay as they are. Nothing here comments on, pushes to or otherwise touches #4913
or calef/kani; the job only reads calef/kani.

`script/kani-bump` and the `propose-kani` comments that say the riscv64 row is not on the pin
change to say how it now moves, as does `notes/kernel-proofs/riscv64-with-a-patched-kani.md`.

Reuse: `toolchain-bump.yml`'s schedule and its draft-on-breakage step, and `script/verify-riscv64`'s
build and cache. No new dependency.

## Done when

- One real pin pull request from the job has merged.
- A falsification, a non-fast-forward on calef/kani's branch or a pin whose build or proof fails,
  makes the job go red and open the breakage draft rather than staying silent.
- The version check fails on a deliberate mismatch with no exception, and passes once a dated
  exception names the mismatch.
- `script/verify-riscv64` invokes Kani with `--target`, so deleting the pin changes nothing about
  how proofs run.

*Name: provisional (milestone 1230: the pin file, named `.kani-riscv64` here; the job's script,
named `script/kani-riscv64-bump` here; the version check, named `helpers/kani-pin-check.sh` here; and
the pin branch). The lane that builds them writes a `# Name: provisional` block in each header,
where `script/names --unratified` finds it.*

## Index row

nife proves the riscv64 kernel with a patched Kani that nothing moves, now a release behind stock.
This milestone builds it from a pinned nifeos/kani commit carrying upstream's #4913, checks that
the pin holds the stock release, and has a scheduled job move the pin by pull request.
