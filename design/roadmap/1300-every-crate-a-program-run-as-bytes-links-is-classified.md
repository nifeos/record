---
status: NOT-STARTED
raised: 2026-12-01
promoted_from: every-crate-a-program-run-as-bytes-links-is-classified
milestone_dependencies: 956
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1300. Every crate a program run as bytes links is classified

Raised 2026-12-01 (UTC) from the handoff of nifeos/nife#4269, which made every program a spawn can
receive as bytes carry an `INTERFACES` note and left the classification of what they link scoped to
the first cut. Name: provisional.

Reuse: `helpers/interface_declarations_check.py` in nifeos/nife, its `OWED` and `NOT_A_FORMAT`
tables, and the `Interface ids` table of [milestone 956 (the linked interfaces carry checkable
versions)](../0956-the-linked-interfaces-carry-checkable-versions.md). No new dependency.

## The problem

The declaration check holds every program run as bytes to the interfaces that already carry an id.
It requires a classification only of the crates the first cut links (`CUT`): each one carries an
`INTERFACE_ID`, or sits in `OWED`, or in `NOT_A_FORMAT` with its reason. A crate that only the
other programs link is in none of the three, and nothing says so. Its docstring names the gap.

If such a crate defines a run-time format exchanged between separately released parts, a program
that links it declares nothing for it, and a host cannot refuse a program built against an older
format. That is the failure milestone 956 exists to prevent, open for every program outside the cut.

## The crates

Read from nifeos/nife at `3cf4f07d23` with the check's own `Graph`, `spawnable_programs` and
`owning_package`: the crates a spawnable program links that are in none of the three places.

| crate | linked by |
|---|---|
| `program_table` | `jig` and twelve fixtures and seeded programs (`alto`, `dialer`, `greeting`, `least_authority_demo`, `seeker`, `seeker_v2`, `servant`, `std_echo`, `std_grep`, `std_reach`, `tenor`, `unreachable_network_witness`) |
| `socket_fixture` | `jig`, `std_reach` |
| `approval_file`, `cryptography_provider`, `http_response`, `installed_programs`, `measured_boot`, `package_archive`, `package_index`, `pinned_tls_client`, `static_elf`, `std_runtime_contract` | `jig` |

The ruling of 2026-11-01 (UTC) on nifeos/nife#3022 is the test for each: a crate is a format when it
defines bytes that separately released parts exchange at run time. `jig` reads archives, indexes and
installed-program tables that basalt and earlier `jig` releases wrote, so several of its crates are
likely formats. `http_response` and `pinned_tls_client` speak protocols nife does not own, the case
`domain_name_system` already sets. That is a first reading, not the classification.

## The work

1. For each crate above, find the parts on either side of what it defines. Then give it an
   `INTERFACE_ID`, a version constant and a row in milestone 956's table. Or put it in `OWED`, or
   in `NOT_A_FORMAT` with a one-line reason, as the existing entries have.
2. Widen the classification in the check from the crates `CUT` links to the crates every spawnable
   program links, and update its docstring's condition 1 to match.
3. Each crate that gains an id is declared by every program that links it, which the check already
   enforces once the id exists. The programs' `carry_interfaces!` lists grow in the same change.
4. A crate whose readers and writers sit on both sides of a release is a judgment call under the
   ruling. Where the lane cannot tell, it holds that crate for an architect and classifies the rest.

## Done when

- The check fails for an unclassified crate linked by any program run as bytes, and its selftest
  holds that with a fixture outside the first cut.
- `OWED` lists every crate still owed an id, so what remains is visible in one place.

## Index row

The interface declaration check classifies only the crates the first cut links; twelve crates that
`jig` and the fixtures link are in none of its three places. Proposed: classify each and widen the
check to every program run as bytes.
