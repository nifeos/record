---
status: NOT-STARTED
raised: 2026-12-09
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1252. A package manager that hashes while it streams

*(The number, title and slug are provisional. The branch that writes this block is
`lane/adopt-the-open-proposed-milestones`.)*

Adopted 2026-12-11 (UTC), from the proposal in nifeos/nife#4711. `jig` reads a package into one
run of its own pages and checks it before it sends anything, so the run is a buffer the size of
the largest package (`jig/src/main.rs`, `Staged`). That is why a package has a 4 MiB limit of its
own (`crates/program_table/src/budgets.rs`, `PACKAGE_MANAGER_PACKAGE_PAGES`), below the 64 MiB
image the progenitor now builds.

Reuse: `package_archive`'s container, whose table of contents already carries a SHA-256 for each
member, `measured_boot::Sha256` and the per-page hashing in
`components/src/swish/capabilities.rs`'s `file_digest`, the `package_index` entry digests, and
`spawn_protocol`'s page contract. No outside crate supplies a package format with a digest per
piece; the shape of the trusted digest is this milestone's first choice.

## Why

The image-bound ruling of 2026-12-09 (UTC) took the 4 MiB image bound out of the spawn contract.
The progenitor builds images up to 64 MiB (nifeos/nife#4663), and the caller pays for the pages.
`jig` does not join that move. It reads the whole package into its staging run and checks the
digest against the installed-programs table. Only then does it hand pages to the progenitor. It
sizes the run from `PACKAGE_MANAGER_PACKAGE_PAGES`, 1,024 pages, and `named_std_region_pages` adds
two packages' worth of region for a program that declares an installer. `jig` refuses a larger
package in words before it sends anything.

A package manager that checks each piece as it reads it can hold a fixed buffer instead of the
whole package. OpenBSD's `pkg_add` is the closest prior art. Its signed packing list carries a
SHA-256 for every file, and `pkg_add` checks each file as it extracts the archive, so it never
holds the whole package. FreeBSD's `pkg` checks one SHA-256 for the whole package file before it
opens it, which needs room for the whole file on disk. nife's case is closer to OpenBSD's. The
progenitor already hashes the image page by page from its own copy and checks the digest against
the installed-programs table.

## What the milestone decides and builds

- Where the trusted digest comes from before the first page moves: a signed per-package header, or
  a per-page or per-chunk table, so `jig` can check each piece as it reads it.
- `jig` reads, checks and sends the package in fixed pieces, with a buffer that does not grow with
  the package. What happens to pages already sent when a later piece fails is part of the work;
  the progenitor already destroys its staging when it refuses.
- `PACKAGE_MANAGER_PACKAGE_PAGES` goes, and `named_std_region_pages` no longer adds two packages'
  worth for a package manager.
- A `script/swish-check` line that installs a package above 4 MiB.

## What this is not

Not a change to the spawn contract or the image bound. It does not add compression, and it does
not move the progenitor's own check: the progenitor still hashes the copy it holds.

## Done when

`jig` installs a package larger than 4 MiB on all three architectures, and its buffer stays a fixed
size. A package whose later piece fails leaves the installed set unchanged.

## Index row

`jig` checks a package as it reads it and holds no buffer the size of the package. The 4 MiB limit
that kept the callers' region arithmetic feasible is gone.