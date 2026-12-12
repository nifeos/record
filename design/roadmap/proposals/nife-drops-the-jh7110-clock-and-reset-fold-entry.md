---
status: PROPOSED
raised: 2026-12-12
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# nife drops the interface check's fold entry for the JH7110 clock and reset wire

Raised 2026-12-12 (UTC) by lane `lane/1017-jh7110-clock-and-reset-folded`, while it recorded step
11 of milestone 1017 (the contract crates leave in this order). Name: provisional.

Reuse: the check's own `stale_rows` warning, which names the entry once it is due; nothing
else is needed.

nifeos/nife#4806 folded `jh7110_clock_and_reset_contract` into `moho_abi` and deleted the crate.
Interface 24 keeps its number, and the table of milestone 956 (the linked interfaces carry checkable
versions) now names `moho_abi::jh7110_clock_and_reset` for it. Until basalt pins a record commit
with that row, nife's `helpers/interface_declarations_check.py` matches the row to the module
through an entry in its `FOLDED` map:
`'moho_abi::jh7110_clock_and_reset': 'jh7110_clock_and_reset_contract'`.

Once basalt's record pin carries the renamed row, the entry has done its work, and the check says
so in a warning ("FOLDED maps moho_abi::jh7110_clock_and_reset to jh7110_clock_and_reset_contract,
which this tree no longer builds, and the table names moho_abi::jh7110_clock_and_reset; remove the
entry").

## Done when

- nife's `FOLDED` map no longer holds the `moho_abi::jh7110_clock_and_reset` entry.
- `script/lint --section interface_declarations` in nife passes and prints no warning about it.
