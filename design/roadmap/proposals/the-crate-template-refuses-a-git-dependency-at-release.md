---
status: PROPOSED
raised: 2026-12-12
milestone_dependencies: 857
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# The crate template refuses a git dependency at release

Raised 2026-12-12 (UTC) by the outside review of `jh7110_pci_express`, recorded as milestone 1323
(`jh7110_pci_express`: what an outside maintainer would fix before its first release), item 1.

Reuse: `standalone.py` in `partsfoundry/crate-workflows`, the template's release check, which
already reads each crate's manifest with `publish = false` removed.

## Why

`jh7110_pci_express` takes `pci_configuration_space` from git, and that crate is not on crates.io.
`standalone.py` passes on it, and only `cargo publish --dry-run` fails, with "no matching package
named `pci_configuration_space`". A crate whose dependency has not published therefore looks ready
to the template's own check. The next crate that takes a sibling from git will look ready the same
way.

## The change

`standalone.py` refuses a dependency that names `git` in a manifest it checks for release, and
names the dependency in its refusal. A crate in that state holds its publish on the dependency's
first publish, as `hold_dependency` in its first-publish appendix already records.

## Done when

A crate template release check on a manifest with a git dependency fails and names it, and a test
in `partsfoundry/crate-workflows-test` shows the refusal.
