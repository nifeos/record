---
status: PROPOSED
raised: 2026-12-23
milestone_dependencies: none
decision_dependencies: 339
machine_requirements: none
specific_machine: none
needs_person: no
---
# The program-table plan follows decision 339

Raised 2026-12-23 (UTC) by lane `lane/791-documentation-audit`, from finding 6 of
[the 2026-12-23 documentation audit](../../audit-reports/2026-12-23-the-worklists-top-six.md). Name:
provisional.

Reuse: `program_table`'s `Program` declaration as the built-ins' source, and the `Manifest` note
that each program carries. Also the split milestone 1094 (`grant_plan`: what an outside maintainer
would fix before it leaves) made: that table and the planner, with the grant contract now in
`moho_abi::grant`. No new dependency.

## Why

Milestone 1027 (leaving the central program table) plans against the owner's `grant` lines. Its end
state says those lines decide what installed bytes earn beyond the vouch, and its migration step 5
adds a grant line for every owner-granted field.

§339 (a vouched manifest within the spawner's holdings) replaced that model on 2026-12-13. Installing
or vouching grants a manifest within the spawner's holdings. The table writes no grant line, and
`program_table`'s declaration stays the built-ins' source.

Milestone 1094 also moved `Program`, `PROGRAM_COUNT`, `IMAGE_ROW` and `plan_stage` into
`program_table` and made `Endowment` carry its manifest. `capability_manifest_note` left for
`moho_abi`. Some of 1027's twelve migration steps have landed, and others name symbols that moved.
A lane that picks up the block today would build the wrong grant model.

## What changes

1. Rewrite the end state and the migration steps to §339's model: vouching grants the manifest
   within the spawner's holdings, and installed bytes need no grant line.
2. Keep `program_table`'s declaration as the built-ins' source, and record that milestone 1094 moved
   the table and planner apart.
3. Update the appendices that name `grant_plan`'s old symbols and the removed
   `capability_manifest_note` crate, including [every
   consumer](../1027-leaving-the-central-program-table/consumers.md) and its five-needs table. Run
   that page's consumer search again at the new base.
4. Mark which of the twelve migration steps landed before milestone 1094, and which remain.
5. Settle whether the milestone still ends by deleting `Program`. Its decision 3 (2026-11-02) says
   nothing central remains; §339 keeps the declaration as the built-ins' source. If §339's text
   does not answer it, ask the architect before rewriting step 11.

## Done when

- Milestone 1027's block and appendices describe §339's grant model and milestone 1094's split.
- No appendix names the old `grant_plan` symbols or the removed `capability_manifest_note` crate.
