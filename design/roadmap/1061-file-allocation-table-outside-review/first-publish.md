---
crate: file_allocation_table
repository: partsfoundry/file_allocation_table
review: met
names: met
combine: met
soak: met
next: None. The crate is on crates.io
---
# First publish

An appendix to [the milestone](../1061-file-allocation-table-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1061-file-allocation-table-outside-review.md) reads BUILT. Every finding stands Done, and P0-3, the first-publish token, moved to the publish step, step 17 of [the runbook](../../../notes/crate-move.md#publication-and-consumption-by-version) (the maintainers' provisional ruling, 2026-11-30 UTC).
2. The names stand ratified: met. Every public name of the crate stands ratified (2026-11-29 UTC), among them `Cluster` and the names that [partsfoundry/file_allocation_table#62](https://github.com/partsfoundry/file_allocation_table/pull/62) and [partsfoundry/file_allocation_table#68](https://github.com/partsfoundry/file_allocation_table/pull/68) minted; the list is under the doors of [1143](../1143-file-allocation-table-release-review.md#one-way-doors).
3. The crate stays standalone, or its combine question has settled: met. Ruled standalone (2026-11-07 UTC), [the release assessment](../0813-a-proven-fat-crate-released-on-its-own/the-release-assessment.md), its opening paragraph.
4. The pre-release tag has soaked: met. Judged before the first publish against `v0.1.0-pre.4`, at `7dd0ffbc`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. The latest run, [46299002405](https://github.com/partsfoundry/file_allocation_table/actions/runs/46299002405), passed.
   - 3, a green dry run: met. Release run [46248040634](https://github.com/partsfoundry/file_allocation_table/actions/runs/46248040634) passed its gate and made no tag.
   - 4, the stranger test dated: met. `docs/stranger-test.md` on `main` reads `Last run: 2026-11-29`; that run, at `v0.1.0-pre.4`, passed, and [partsfoundry/file_allocation_table#71](https://github.com/partsfoundry/file_allocation_table/pull/71) recorded it.
   - 5a, nife pinned at the tag: met. The nifeos/nife manifests pin `v0.1.0-pre.4` at `7dd0ffbc`, [nifeos/nife#4226](https://github.com/nifeos/nife/pull/4226) moved it.
   - 5b, the semver check against the tag: met. `cargo semver-checks` 0.51.0 with `--baseline-rev v0.1.0-pre.4` (the tag, at `7dd0ffbc`) and `--release-type minor`, run at `main` `35e461c9`, passes 202 checks, no semver update required.
   - 5c, no proposed break: met. The open items of [1143](../1143-file-allocation-table-release-review.md), P2-2 and P2-3, add to the interface, and P2-7 reads Will not fix.

## Published

The crate is on crates.io at 0.1.0, from the tag `v0.1.0` of `partsfoundry/file_allocation_table`
at `c50e412`, published by release run [46662561508](https://github.com/partsfoundry/file_allocation_table/actions/runs/46662561508).
`github:partsfoundry:crate-maintainers` is its owner beside calef, and the crate accepts trusted
publishing only. nife consumes it by version: its `components` and `xtask` manifests state
`file_allocation_table = "0.1.0"`, and `Cargo.lock` records the registry checksum
(nifeos/nife@896caecc0). calef bound the trusted publisher to
`partsfoundry/file_allocation_table` (workflow `release.yml`, environment `crates-io`) and deleted
and revoked the first-publish token (runbook step 19).
