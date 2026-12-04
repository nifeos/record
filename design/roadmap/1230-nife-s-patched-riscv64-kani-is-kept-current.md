---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: none
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1230. nife's patched riscv64 Kani is kept current

*(The number, title and slug are provisional. The branch that wrote this block is
`milestone/1230-nife-s-patched-riscv64-kani-is-kept-current`.)*

Raised 2026-12-04 (UTC). nife proves its kernel with two Kani versions, and nothing moves the
second one. At nifeos/nife@94fb8c082e:

- `.kani-version` pins stock Kani 0.68.0, which is crates.io's newest stable `kani-verifier`.
  `script/kani-bump` and the `propose-kani` job in `.github/workflows/toolchain-bump.yml` propose
  each newer stock release by pull request, milestone 795 (pin stock Kani to a version, bumped
  deliberately like the nightly).
- The riscv64 `kernel` row runs a patched Kani instead: `patches/kani-0.67.0-riscv64-target.patch`,
  which `script/verify-riscv64` applies to the release tag and builds, never a fork. §218 (carry a
  Kani patch so riscv64 is proved) is the ruling and milestone 589 (Kani can prove riscv64 from the
  hosts we already have) the work. The version lives only in the patch's file name. `script/kani-bump` says it does
  not touch this row, and nothing else moves it. The patch last changed on 2026-10-03, and it is one
  release behind stock.
- The patch reads the target from `KANI_TARGET`, at build time and at run time.
- The `prove the kernel on riscv64` job in `.github/workflows/verify.yml` caches the build under a
  key made of the patch's file name and the hash of the patch and of `script/verify-riscv64`, so a
  renamed or rebased patch rebuilds and nothing else does.

Upstream, the same change is model-checking/kani#4913, "Add an unstable --target option and a
riscv64 machine model", open since 2026-09-30 and last updated 2026-12-01. It is mergeable. Its
review status is "changes requested" from 2026-10-05, and every requested change is in. On
2026-11-03 the upstream reviewer said it is not a priority, and that upstream plans no new
Kani release.

## How far the two have drifted

Measured 2026-12-04 against #4913's head, model-checking/kani@9d8eb5997c:

| | nife's patch | #4913 |
|---|---|---|
| Written against | the `kani-0.67.0` tag | Kani's `main`, merged in seven times |
| Size | 2 commits, 5 files, 11 hunks, +61 / -9 | 28 files, 65 hunks, +772 / -62 |
| Of that, code | all of it | 16 files, +488 / -59; the rest is tests, docs, an RFC table and `Cargo.lock` |
| How a run picks the target | `KANI_TARGET` | `--target <triple> -Z unstable-options` |
| How the build picks the target | `KANI_TARGET` at build time, a sysroot for riscv64 only | `cargo build-dev --lib-target <triple>`, one sysroot per target under `targets/<triple>/lib` |
| Applies to `kani-0.68.0` | no: 10 hunks apply, `kani-driver/src/call_cargo.rs` does not | no: in a three-way apply, 22 files apply, 5 conflict in 8 regions, and `rfc/src/rfcs/0015-export-json.md` does not exist at that tag |

Both carry the riscv64 machine model and keep the target's model in the linked goto binary
(the patch's second commit, milestone 635 (riscv64 proofs check against the riscv64 model)).
#4913 adds what the patch lacks. The driver, the compiler and the build check one list of
supported targets. Under another target it refuses `--c-lib`, `verify-std` and `autoharness
--std`. It writes the target into `--export-json`'s metadata, and it makes `char` signed in the
aarch64-apple-darwin model.
The 8 conflict regions are context that moved on `main` after 0.68.0. Four of them are in
`kani-driver/src/frontend/schema_utils.rs`, the `--export-json` metadata that arrived after the
release, so a backport onto 0.68.0 drops that part rather than resolving it.

## What it builds

In this order, so the version check never lands red and the open question below blocks only the
last step.

1. **Rebase the patch onto 0.68.0, as it is.** Fix the one hunk in `call_cargo.rs` and rename the
   file `kani-0.68.0-riscv64-target.patch`. This keeps the shape §218 names, so it needs no ruling.
   The cache key misses once and the riscv64 job rebuilds.
2. **A check that fails loudly when the two versions differ.** It compares `.kani-version` with the
   version in the patch's file name and fails unless a dated exception says why. The exception is
   one line in the patch's entry in `patches/README.md`, where a reader of the patch meets it, of the
   form `Behind stock since <YYYY-MM-DD> (UTC): <why>.` `script/lint` runs the check. After step 1
   it passes with no exception, which is why it lands second.
3. **The scheduled job.** It extends `propose-kani` rather than standing beside it, so one pull
   request moves both versions and the check holds on it. When `script/kani-bump` raises
   `.kani-version`, a new script tries `git am` of the patch on the new release tag. If it applies,
   the script renames the file to the new version on the same branch, and that pull request's own
   `verify` run builds and proves it through the existing cache key. If it does not apply, the job
   goes red and the pull request becomes a draft titled for the breakage, the pattern
   `toolchain-bump.yml` already uses when the `std` overlay does not build. If it applies but that
   `verify` run's riscv64 build or proof fails, the next daily run reads that check on the open
   pull request and does the same. A person then rebases the patch on that branch, or lands the
   stock bump alone with a dated exception. Never silently.
4. **Align the patch with #4913's interface.** Replace the patch with a backport of #4913's diff onto
   the release tag the pin names, so `script/verify-riscv64` builds with `cargo build-dev
   --lib-target` and proves with `--target riscv64gc-unknown-linux-gnu -Z unstable-options`. It is
   still built from the release tag plus one patch file, never from #4913's branch. The day #4913
   ships in a release, nife deletes the patch and the way it invokes proofs does not change.
   This step waits on the ruling below.

The end state is no patch at all. When #4913 lands in a Kani release and `.kani-version` reaches
it, the patch leaves `patches/`, `script/verify-riscv64` builds that release tag unpatched, and the
check and the job's patch step go with it.

## Open question for an architect

Step 4 does not fit §218's words. §218 has the carried patch stay "the minimal tested shape (about
fifty lines over four files), selected by an environment variable", and it names a fork as the
answer once the carried change grows past a few hundred lines. A backport of #4913 is about 550
changed lines of code over 16 files, and about 830 with its tests and docs. Building from the
release tag plus a patch file still holds.

The question: should nife's carried patch become a backport of #4913, about 550 lines of code,
still built from the release tag plus one patch file? §218 names a fifty-line patch and makes a
fork the answer past a few hundred lines. The contenders:

- Carry the full backport as the patch, and amend §218's size line and its revisit condition so a
  patch that mirrors an open upstream pull request does not count as growth toward a fork.
- Carry only #4913's interface: the minimal patch, selected by `--target` and `--lib-target` as
  #4913 spells them instead of `KANI_TARGET`. It stays near §218's size, and §218 already calls
  `KANI_TARGET` provisional and upstream's to name. Deleting the patch leaves the way nife invokes
  proofs unchanged. nife would not carry the refusals and the target list that #4913 adds.

Steps 1 to 3 do not wait on this ruling.

## Scope

The riscv64 row only. How `script/kani-bump` chooses the stock version, and how `script/kani-install`
installs stock Kani, stay as they are. Nothing here comments on, pushes to or otherwise touches #4913.
Carrying a second Kani patch is out.

`script/kani-bump` and the `propose-kani` comments that say the riscv64 row is not on the pin
change to say how it now moves, as does `notes/kernel-proofs/riscv64-with-a-patched-kani.md`.

Reuse: `toolchain-bump.yml`'s `propose-kani` job and its draft-on-breakage step,
`script/verify-riscv64`'s build and cache key, and `script/kani-bump`. No new dependency.

## Done when

- One real bump pull request from the job, moving both versions, has merged. Stock Kani's newest
  release is 0.68.0 today and upstream plans none, so this waits on upstream's next release.
- A falsification, a patch that does not apply to the proposed release, makes the job go red and
  open the breakage draft rather than staying silent.
- The version check fails on a deliberate mismatch with no exception, and passes once a dated
  exception names the mismatch.
- The patch is in the shape the ruling above chose, and `script/verify-riscv64` invokes Kani the way
  that shape does.

*Name: provisional (milestone 1230: the script step 3 adds, named `script/kani-riscv64-bump` here,
and the version check, named `helpers/kani-pin-check.sh` here). The lane that builds them writes a
`# Name: provisional` block in each header, where `script/names --unratified` finds it.*

## Index row

nife proves the riscv64 kernel with a patched Kani that nothing moves, now a release behind stock.
This milestone rebases it and adds a check that fails when the two versions differ. The stock
bump's pull request then carries the patch forward or goes red. Last, it aligns the patch with
upstream's `--target`, so deleting it changes nothing when upstream ships.
