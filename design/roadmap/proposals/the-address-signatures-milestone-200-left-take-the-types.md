---
status: PROPOSED
raised: 2026-12-31
milestone_dependencies: 200
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# The address signatures that milestone 200 left as a `u64` take the types

Raised 2026-12-31 (UTC) by lane `lane/1088-milestone-200-built`. Name: provisional.

Reuse: `memory_address_kinds`, which nife and nifeos/user_mode_runtime already pin; no new crate.

## What changes

Milestone 200 (a virtual address and a physical address stop being the same type) typed the mapping
calls. Some signatures in the files its steps 3 and 4 name still take an address as a `u64`: IOMMU
`attach`, `translate`, the `revoke` functions and the wrappers of nifeos/user_mode_runtime. Each
takes the kind of address it acts on. [nifeos/nife#5565](https://github.com/nifeos/nife/issues/5565)
carries the work and its scope.
