---
status: NOT-STARTED
promoted_from: a-producer-release-moves-each-consumers-pin
raised: 2026-11-01
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1011. A producer's tagged release moves each consumer's pinned revision

*The title and slug are provisional.*

Raised by the lane `lane/unpublished-crates-pin-by-revision-and-version` on 2026-11-01 (UTC),
recording the ruling of that day on how nife consumes a crate it does not publish. Journey 5 states
the form: a git dependency on `https://github.com/nifeos/<crate>` on a release tag whose manifest
carries the version, with the version requirement stated (§305 (git dependencies on `nifeos/*`
only)).

Reuse: the tree's dependency bot (`.github/dependabot.yml`, three `cargo` entries) and the shared
crate template in `partsfoundry/crate-workflows`. It proposes no new dependency.

## The measurement and the answer

Ruled 2026-12-25 (UTC), option C on nifeos/nife#5357. Measured on 2026-12-25 (UTC): Dependabot
updates a git `tag` pin to a producer's newer release tag and leaves a git `rev` pin unchanged; the
run and its control are in the body of nifeos/nife#5357. The form for a crate of ours that is not
yet on crates.io is its release tag, which Dependabot moves.

A crate with no release tag keeps its `rev` pin. A crate on crates.io comes from there by version.
No producer release workflow opens a pull request in a consumer, and no consumer runs a workflow
for it. Every pin of one crate in one repository moves in the same change. Cargo reads a `tag` and
a `rev` as two sources, even at one commit. So when a crate that nife takes pins another of our
crates in its own manifest, that crate moves its pin first.

Three tagged crates have not moved yet, because a release or revision of another crate of ours that
nife takes still pins each by `rev`:

- `ethernet_physical_layer_device`
- `master_boot_record`
- `sha256_digest`

The ruling of 2026-12-26 (UTC) let `memory_address_kinds`, `moho_abi`, `ethernet_link_state`,
`intrusive_queue` and `domain_name_stub_resolver` stay on their `rev` until their moves landed
([ruled 2026-12-26 (UTC)](https://github.com/nifeos/record/pull/901#issuecomment-8080928267)). It
names no listed crate.

`designware_ethernet_quality_of_service` and `e1000e_ethernet` pin `ethernet_physical_layer_device`
by `rev`. `globally_unique_id_partition_table` `v0.1.0-pre.1` pins `master_boot_record` by `rev`,
and its `v0.1.0-pre.2` pins it by tag. The `measured_boot` revision that nife takes pins
`sha256_digest` by `rev`, and the default branch of `measured_boot` pins it by tag.

nife pins the other tagged crates by their release tags. The release tag of
`extensible_host_controller_interface` is `v0.1.0-pre.10`, and nifeos/nife#5459 moved nife's pins
to it. nifeos/nife#5402 holds the move of `master_boot_record`, which takes nife's pins of
`globally_unique_id_partition_table` to `v0.1.0-pre.2`. partsfoundry/sha256_digest#46 holds the move
of nife's `measured_boot` pin. partsfoundry/designware_ethernet_quality_of_service#109 and
partsfoundry/e1000e_ethernet#119 hold the moves of the two drivers' pins.

## Alternatives

- A producer release workflow opens a bump pull request in each consumer, citing
  `nifeos/<crate>@<sha>`. Refused: the tag form lets Dependabot move the pin, and no release
  workflow opens a pull request in a consumer.
- Each consumer runs a scheduled workflow that reads its producers' tags and opens its own bump
  pull request. Refused: no consumer runs a workflow for it.
- A static-file registry: a sparse index that a web server hands out as plain files, which Cargo
  reads through `registry = "<name>"` on the dependency and an index that `.cargo/config.toml`
  names. A version requirement would then resolve without a git pin. Nobody has measured the index,
  its archives, its signing, `deny.toml`'s `allow-registry` and its effect once a crate publishes to
  crates.io.

## BUGS

- A crate with no release tag stays on `rev`, which Dependabot does not move, so a lane edits its
  pin by hand until the crate has a release tag.
- Dependabot moves `tag` and leaves `version` as it was, so a bump can leave the stated version
  behind the tag's manifest. A tag whose version the stated requirement does not admit does not
  resolve.
- Dependabot moves only the pins of the repository it runs in. When another crate that nife takes
  still pins the old tag, `Cargo.lock` holds two copies until that crate moves its pin and nife
  takes the result.
- A crate that several workspaces lock gets one Dependabot pull request for each entry, with only
  that entry's lockfiles, so a lane refreshes the rest by hand (nifeos/nife#5439).

## Index row

Dependabot moves each consumer's release tag pin when a producer tags a release. No release
workflow opens a pull request in a consumer and no consumer runs a workflow for it. §305 rules the
pin form.
