---
status: NOT-STARTED
raised: 2026-12-04
promoted_from: a-third-party-builds-a-program-from-the-sdk-archive
milestone_dependencies: none
decision_dependencies: 235
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1306. A third party builds a program from the SDK archive, with no clone of nife

Raised 2026-12-04 (UTC) by the lane `lane/journey-4-open-findings`, which found that item 4 of
milestone 607 (how a package becomes part of the OS, and where the repository's seams are) had no
block to carry it. The title and slug are provisional.

Reuse: §235's S2 archive design and nife's release workflow; no outside SDK packager fits a target
with its own `std` overlay.

## Why it is owed

§235 (an OS built and updated from packages) ruled the SDK on 2026-09-27 (UTC): S2 now, one
archive per release, and S3, an upstream Rust target, as the destination. Three records wait on
that archive, and none builds it:

- Milestone 756 (`process-tools`, `core-tools` and `disk-tools` are the first code to leave this
  repository), condition 3: the moving repository builds without a clone of nife. The ruling of
  2026-11-01 (UTC) refuses the alternative, a git dependency on `nife` at a commit, so the archive
  is the only way the condition can hold.
- Milestone 1112 (what an outside maintainer would fix in `user_mode_runtime`), decision 2:
  `user_mode_runtime` puts `link.ld` on the link search path for a program built outside nife,
  and this archive is how such a program gets built.
- Milestone 198 (a package manager): an outside author must clone nife to get the toolchain, as
  its BUGS section states.

## What the archive holds

What §235 names, and nothing more until a consumer asks:

- the target specifications and the linker script;
- the `std` overlay and the crates its closure needs, as sources used through `[patch]` or a path;
- C headers generated from the contracts, and the prebuilt runtime library for C.

A crate that has left nife arrives as a git dependency on its release tag (§305 (git dependencies
on `nifeos/*` only)). While it has no release tag, its pin is `rev` to a landed commit. The archive
carries only what still has no repository of its own, so it shrinks as crates leave.

## Done when

- A release workflow builds one archive per release from a pinned nife commit and lists its
  contents.
- `greeting` builds from that archive on a machine with no nife checkout, and its image boots
  under QEMU.
- Milestone 756's condition 3 and milestone 1112's decision 2 can cite it.

## Open

- Which workflow builds and stores the archive: nife's release workflow or basalt's. Nothing here
  decides it.
- The archive's name and layout are provisional.

## Index row

A third party builds a program from the SDK archive with no clone of nife, so the SDK is a usable seam.
