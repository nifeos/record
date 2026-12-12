---
status: PARTIAL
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

Raised 2026-12-04 (UTC). nife proves its kernel with two Kani builds. `.kani-version` pins stock
Kani for every row but one, and `script/kani-bump` with the `propose-kani` job in
`.github/workflows/toolchain-bump.yml` moves it, milestone 795 (pin stock Kani to a version, bumped
deliberately like the nightly). The riscv64 `kernel` row builds Kani from a commit instead.

§218 (Kani for riscv64) has nife build that Kani from a pinned commit on the `riscv64-target`
branch of nifeos/kani, which carries model-checking/kani#4913, "Add an unstable --target option
and a riscv64 machine model". The upstream pull request stays on calef/kani, and nifeos/kani's
branch follows it. kani#4913 selects the target with `--target <triple> -Z unstable-options` at run
time and `cargo build-dev --lib-target <triple>` at build time, which keeps one sysroot per target
under `targets/<triple>/lib`.

## What is built

Steps 1 and 2 below, and step 3 written but disabled, at `nifeos/nife@af09753ae0`
(nifeos/nife#4549).

- The pin is nifeos/kani@`e7239cc5fe`, the head of both `riscv64-target` branches on 2026-12-05
  (UTC). It has the `kani-0.68.0` tag as an ancestor, so it passes the version check with no
  exception.
- `script/verify-riscv64` builds the pin and proves the `kernel` row for
  riscv64gc-unknown-linux-gnu, locally (14 of 14 harnesses) and in the `prove the kernel on
  riscv64` job on that pull request.
- The version check, `helpers/kani-pin-check.sh` in `script/lint`, fails on the `kani-0.67.0`
  commit as a pin with no exception and passes once a dated exception names it, against the real
  repositories.
- `helpers/harness_change.py` and `script/verify --affected-since` count `.kani-riscv64` and
  `script/verify-riscv64` as prover changes, so a pin pull request's own `verify` run builds and
  proves the new commit.
- Step 3's `script/kani-riscv64-bump` and `.github/workflows/kani-riscv64-bump.yml` are on main
  and disabled: the workflow has no `schedule:`, and its first step fails unless the `automation`
  environment holds `KANI_RISCV64_PUSH_TOKEN`, a token that can push to nifeos/kani.
  `helpers/kani-riscv64-bump-selftest.sh` shows a non-fast-forward goes red, pushes nothing and
  leaves the pin alone.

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
   that holds the new tag, or a person writes the exception.
3. **The scheduled job.** It fast-forwards nifeos/kani's `riscv64-target` to calef/kani's head and
   goes red on a non-fast-forward, so a rewritten upstream branch stops it instead of overwriting
   the mirror. It then writes the new head into the pin file and opens or updates one pin pull
   request in nife, on a fixed branch. That pull request's own `verify` run builds and proves the
   new pin. If that run's riscv64 build or proof fails, the next run marks the pull request a draft
   titled for the breakage, the pattern `toolchain-bump.yml` already uses when the `std` overlay
   does not build. The job's identity needs write access to nifeos/kani.

The end state is no pin at all. When kani#4913 ships in a Kani release and `.kani-version` reaches it,
nife deletes the pin file, `script/verify-riscv64` builds stock Kani, and the check and the job go
with it.

## Scope

The riscv64 row only. How `script/kani-bump` chooses the stock version, and how `script/kani-install`
installs stock Kani, stay as they are. Nothing here comments on, pushes to or otherwise touches kani#4913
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

## Follow-on

- **Done.** Done-when 3 and 4, in `nifeos/nife@af09753ae0` (nifeos/nife#4549): the version check
  went red on the `kani-0.67.0` commit as a pin and green with a dated exception, and
  `script/verify-riscv64` passes `--target` and proved the `kernel` row in that pull request's
  `prove the kernel on riscv64` job.
- **Outstanding.** Done-when 1 and 2. They need the job to run, and its first step refuses to
  until `KANI_RISCV64_PUSH_TOKEN`, a token that can push to nifeos/kani, is in nife's
  `automation` environment (or nifeos/kani installs the automation App); then a `schedule:`
  goes into `.github/workflows/kani-riscv64-bump.yml`. Checked 2026-12-05 (UTC) by reading that
  workflow at `nifeos/nife@af09753ae0`.

*Name: provisional (milestone 1230: the pin file, named `.kani-riscv64` here; the job's script,
named `script/kani-riscv64-bump` here; the version check, named `helpers/kani-pin-check.sh` here; and
the pin branch). The lane that builds them writes a `# Name: provisional` block in each header,
where `script/names --unratified` finds it.*

## Index row

nife proves the riscv64 kernel with Kani built from a pinned nifeos/kani commit carrying upstream's
kani#4913, and `script/lint` checks that the pin holds the stock release. The scheduled job that moves
the pin by pull request exists and waits on write access to nifeos/kani.
